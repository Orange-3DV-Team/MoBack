"""Single-GPU, four-step MoBack-Turbo inference."""

import gc
import json
from pathlib import Path
from types import SimpleNamespace

import torch

from models.loading import (
    load_expert,
    load_query,
    load_vae,
    read_expert_config,
    resolve_turbo_experts,
)
from models.transformer import pixel_frame_to_vae_anchor
from models.vae import encode_vae_reference_images, encode_vae_video
from video_io.inputs import compute_pixel_alignment, load_inputs
from video_io.video import write_video

from .sampler import LightX2VFourStep


def validate(job, *, long_video=False):
    if not isinstance(job["id"], str) or not job["id"] or Path(job["id"]).name != job["id"]:
        raise ValueError("id must be a nonempty filename")
    if job["task"] not in ("A", "B", "C") or not isinstance(job["prompt"], str):
        raise ValueError("Each job needs task A/B/C and a prompt string")
    refs = job.get("reference_images", [])
    anchors = job.get("anchor_frame_indices", [])
    valid_counts = (0,) if job["task"] == "A" else (1, 2, 3)
    if len(refs) != len(anchors) or len(refs) not in valid_counts:
        raise ValueError("Task A takes no references. B and C take 1–3 image/anchor pairs.")
    if job.get("resolution_mode", "original") not in ("original", "max_side", "fixed"):
        raise ValueError("resolution_mode must be original, max_side or fixed")
    frames = job.get("num_frames", 49)
    if long_video:
        from .long_video import validate_long_job

        validate_long_job(job)
    elif frames < 1 or (frames - 1) % 4 or job.get("frame_stride", 1) < 1:
        raise ValueError("num_frames must be 4k+1 and frame_stride must be positive")
    if job.get("resolution_mode") == "max_side" and not job.get("resolution_max_side"):
        raise ValueError("max_side mode requires resolution_max_side")
    if job.get("resolution_mode") == "fixed" and not (job.get("height") and job.get("width")):
        raise ValueError("fixed mode requires height and width")
    for path in (job["source_video"], *refs):
        if not Path(path).is_file():
            raise FileNotFoundError(path)


def _job_options(job):
    return SimpleNamespace(
        source_video=job["source_video"],
        reference_images=job.get("reference_images", []),
        anchor_frame_indices=job.get("anchor_frame_indices", []),
        clip_start_frame=job.get("clip_start_frame", 0),
        num_frames=job.get("num_frames", 49),
        frame_stride=job.get("frame_stride", 1),
        resolution_mode=job.get("resolution_mode", "original"),
        resolution_max_side=job.get("resolution_max_side"),
        resolution_height=job.get("height"),
        resolution_width=job.get("width"),
        preserve_source_resolution=False,
    )


def _prepare_job_media(job, vae, alignment, device):
    options = _job_options(job)
    source, refs, anchors, _, _, fps, size, native_size, padding = load_inputs(options, alignment)
    pixels = source.permute(0, 2, 1, 3, 4)
    state = _encode_media(job, vae, device, pixels, refs, anchors, fps / options.frame_stride)
    state.update(size=size, native=native_size, padding=padding)
    return state


def _encode_media(job, vae, device, pixels, refs, anchors, fps):
    seed = job.get("seed", 42)
    with torch.random.fork_rng(devices=[device]):
        torch.manual_seed(seed)
        clean = encode_vae_video(vae, pixels.to(device), 1).bfloat16()
        reference = encode_vae_reference_images(
            vae, refs.to(device), 1, empty_latent_template=clean
        ).bfloat16()
    mapped = [pixel_frame_to_vae_anchor(i) for i in anchors]
    anchor_tensor = torch.tensor([anchors], dtype=torch.long)
    kinds = torch.full_like(anchor_tensor, 0 if job["task"] == "B" else 1)
    visual = {
        "source_latents": clean.cpu(),
        "reference_latents": reference.cpu(),
        "reference_kind_ids": kinds,
        "anchor_latent_indices": torch.tensor([[i[0] for i in mapped]], dtype=torch.long),
        "anchor_subframe_ids": torch.tensor([[i[1] for i in mapped]], dtype=torch.long),
    }
    noise = torch.randn(
        clean.shape,
        device=device,
        dtype=torch.float32,
        generator=torch.Generator(device=device).manual_seed(seed),
    ).cpu()
    return {
        "job": job,
        "pixels": pixels,
        "refs": refs,
        "anchor_tensor": anchor_tensor,
        "kinds": kinds,
        "visual": visual,
        "latent": noise,
        "fps": fps,
    }


def encode(job, args, device):
    vae = load_vae(args, device)
    _, low_path, _, _ = resolve_turbo_experts(args.model, getattr(args, "lora", None))
    config = read_expert_config(low_path)
    alignment = compute_pixel_alignment(vae.config.spatial_compression_ratio, config["patch_size"])
    state = _prepare_job_media(job, vae, alignment, device)
    del vae
    query = load_query(args, device)
    context = _condition(query, state)
    visual = {k: v.to(device) for k, v in state["visual"].items()}
    return (
        state["latent"].to(device),
        visual,
        context,
        state["fps"],
        state["size"],
        state["native"],
        state["padding"],
    )


def _condition(query, state, *, forecast=False):
    """Read current motion without the still keyframes, or encode full Task C context."""
    job = state["job"]
    refs, anchors, kinds = state["refs"], state["anchor_tensor"], state["kinds"]
    if forecast:
        refs, anchors, kinds = refs[:, :0], anchors[:, :0], kinds[:, :0]
    return query(
        [job["forecast"] if forecast else job["prompt"]],
        task="video",
        source_videos=state["pixels"],
        video_fps=[state["fps"]],
        reference_images=refs,
        anchor_pixel_indices=anchors,
        reference_kind_ids=kinds,
        drop_reference_images=False,
    )[0].bfloat16()


def _sample(model, state, scheduler, steps, device):
    latent = state["latent"].to(device)
    context = state["context"].to(device)
    visual = {k: v.to(device) for k, v in state["visual"].items()}
    shared = state.get("shared")
    for index in steps:
        t = scheduler.timesteps[index]
        if shared is not None:
            # Follow the same noising path through both experts. Only complete
            # shared groups are constrained, leaving the new motion free.
            sigma = scheduler.sigmas[index].item()
            latent = latent.clone()
            clean, noise = shared
            latent[:, :, 1 : 1 + clean.size(2)] = (1 - sigma) * clean + sigma * noise
        # Only the text/video context switches. The DiT keeps the visual
        # references and aligned source latents at every noise level.
        conditioning = state.get("motion_context", context) if index < 2 else context
        velocity = model(latent.bfloat16(), t.expand(1), [conditioning], **visual).float()
        if "motion" in state and index < 3:
            from .background import guide_motion
            from .long_video import OVERLAP

            velocity = guide_motion(
                latent,
                velocity,
                scheduler.sigmas[index].item(),
                state["motion"],
                OVERLAP,
            )
        latent = scheduler.step(velocity, t, latent)[0]
        if not torch.isfinite(latent).all():
            raise FloatingPointError(f"Nonfinite latents at step {index + 1}")
    return latent


def _decode(vae, latent, frames, size, device):
    latent = latent.to(device)
    video = vae.decode(latent.bfloat16()).sample[0].permute(1, 0, 2, 3).float()
    del latent
    if video.shape != (frames, 3, *size) or not torch.isfinite(video).all():
        raise RuntimeError("Invalid decoded video")
    return video


@torch.inference_mode()
def run(args, jobs):
    lora_dir = getattr(args, "lora", None)
    high_path, low_path, high_lora, low_lora = resolve_turbo_experts(args.model, lora_dir)

    # Older weight directories carry additional version markers.
    marker_checks = [(args.model, "complete.json", "step", 4000)]
    if lora_dir is not None:
        marker_checks.append((lora_dir, "export.json", "label", "low-200"))
    for root, metadata, field, expected in marker_checks:
        path = Path(root) / metadata
        if path.exists() and json.loads(path.read_text()).get(field) != expected:
            raise ValueError(f"Weights in {root} do not match MoBack-Turbo")

    required_paths = [
        args.qwen,
        args.vae,
        args.model / "query_ema.safetensors",
        high_path,
        low_path,
    ]
    if high_lora is not None:
        required_paths.append(high_lora)
    if low_lora is not None:
        required_paths.append(low_lora)
    for path in required_paths:
        if not Path(path).exists():
            raise FileNotFoundError(path)

    device = torch.device("cuda", 0)
    config = read_expert_config(low_path)
    offload_dit = getattr(args, "offload_dit", False) or getattr(args, "low_vram", False)

    expert_specs = (
        ("high", (0, 1), high_path, high_lora),
        ("low", (2, 3), low_path, low_lora),
    )
    if getattr(args, "long_video", False):
        return _run_long(args, jobs, device, config, expert_specs, offload_dit)

    # Stage-grouped execution loads each heavy component (VAE, Qwen3-VL, High/Low 14B DiT)
    # once across the entire manifest and retains the small VAE (~250 MB) in CPU RAM
    # between encode and decode instead of reading it from disk twice per job.
    with torch.autocast("cuda", dtype=torch.bfloat16):
        # Phase 1: VAE encode all jobs
        vae = load_vae(args, device)
        alignment = compute_pixel_alignment(
            vae.config.spatial_compression_ratio, config["patch_size"]
        )
        states = []
        for job in jobs:
            print(f"Encoding {job['id']}", flush=True)
            states.append(_prepare_job_media(job, vae, alignment, device))
        vae.to("cpu")
        gc.collect()
        torch.cuda.empty_cache()

        # Phase 2: Qwen3-VL query conditioning for all jobs
        query = load_query(args, device)
        for state in states:
            state["context"] = _condition(query, state).cpu()
            # Pixel inputs are no longer needed after VAE + Qwen encoding.
            del state["pixels"], state["refs"], state["anchor_tensor"], state["kinds"]
        del query
        gc.collect()
        torch.cuda.empty_cache()

        # Phase 3 & 4: High-noise and low-noise DiT experts (loaded once per phase)
        schedulers = [LightX2VFourStep(device, shift=5) for _ in states]
        for branch, steps, expert_path, expert_lora in expert_specs:
            print(f"Sampling with the {branch}-noise expert", flush=True)
            gc.collect()
            torch.cuda.empty_cache()
            model = load_expert(
                expert_path,
                expert_lora,
                device,
                offload=offload_dit,
            )
            for state, scheduler in zip(states, schedulers):
                state["latent"] = _sample(model, state, scheduler, steps, device).cpu()
            del model
        for state in states:
            del state["visual"], state["context"]
        gc.collect()
        torch.cuda.empty_cache()

        # Phase 5: Reuse VAE from CPU RAM to decode and write all jobs
        vae.to(device)
        if device.type == "cuda":
            vae.model.enable_channels_last_3d()
        for state in states:
            job = state["job"]
            video = _decode(vae, state["latent"], job.get("num_frames", 49), state["size"], device)
            if state["padding"]:
                left, _, top, _ = state["padding"]
                native = state["native"]
                video = video[..., top : top + native[0], left : left + native[1]]
            output = args.output / (job["id"] + ".mp4")
            write_video(output, video, state["fps"])
            print(f"Saved {output}", flush=True)
            del video
            state["latent"] = None
        del vae
        gc.collect()
        torch.cuda.empty_cache()


def _run_long(args, jobs, device, config, expert_specs, offload_dit):
    from .long_video import WindowCache, edit_shot

    cache = None
    if getattr(args, "window_cache", None):
        cache = WindowCache(
            args.window_cache, [args.model, getattr(args, "lora", None), args.qwen, args.vae]
        )
    # Each window depends on the previous decode. Keep both experts available across
    # windows, using the same CPU block streaming as short jobs when requested.
    with torch.autocast("cuda", dtype=torch.bfloat16):
        vae = load_vae(args, device)
        alignment = compute_pixel_alignment(
            vae.config.spatial_compression_ratio, config["patch_size"]
        )
        query = load_query(args, device)
        experts = [
            (load_expert(path, lora, device, offload=offload_dit), steps)
            for _, steps, path, lora in expert_specs
        ]

        def decode(latent, size):
            count = 1 + 4 * (latent.shape[2] - 1)
            return _decode(vae, latent, count, size, device).clamp_(-1, 1).cpu()

        def render(job, frames, refs, anchors, fps, *, motion=None, shared=None, return_latent=False):
            size = tuple(frames.shape[-2:])

            def denoise():
                state = _encode_media(job, vae, device, frames[None], refs[None], anchors, fps)
                if shared is not None:
                    noise = state["latent"][:, :, 1 : 1 + shared.size(2)]
                    state["shared"] = (shared.to(device), noise.to(device))
                if motion is not None:
                    state["motion_context"] = _condition(query, state, forecast=True).to(device)
                    state["motion"] = motion.to(device)
                state["context"] = _condition(query, state)
                scheduler = LightX2VFourStep(device, shift=5)
                for model, steps in experts:
                    state["latent"] = _sample(model, state, scheduler, steps, device)
                return state["latent"]

            if cache is None:
                latent = denoise()
            else:
                latent = cache.get_or_compute(
                    job, frames, refs, anchors, fps, denoise, motion=motion, shared=shared
                )
            video = decode(latent, size)
            return (video, latent.cpu()) if return_latent else video

        for job in jobs:
            torch.cuda.reset_peak_memory_stats(device)
            output = args.output / (job["id"] + ".mp4")
            edit_shot(
                job, _job_options(job), output,
                alignment, render, decode=decode, device=device,
            )
            print(f"Saved {output}", flush=True)
            print(f"Peak VRAM: {torch.cuda.max_memory_allocated() / 2**30:.2f} GiB", flush=True)
