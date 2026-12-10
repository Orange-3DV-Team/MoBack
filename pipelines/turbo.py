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


def validate(job):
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
    if frames < 1 or (frames - 1) % 4 or job.get("frame_stride", 1) < 1:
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
    fps = fps / options.frame_stride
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
    visual = dict(
        source_latents=clean.cpu(),
        reference_latents=reference.cpu(),
        reference_kind_ids=kinds,
        anchor_latent_indices=torch.tensor([[i[0] for i in mapped]], dtype=torch.long),
        anchor_subframe_ids=torch.tensor([[i[1] for i in mapped]], dtype=torch.long),
    )
    noise = torch.randn(
        clean.shape,
        device=device,
        dtype=torch.float32,
        generator=torch.Generator(device=device).manual_seed(seed),
    ).cpu()
    return dict(
        job=job,
        pixels=pixels,
        refs=refs,
        anchor_tensor=anchor_tensor,
        kinds=kinds,
        visual=visual,
        latent=noise,
        fps=fps,
        size=size,
        native=native_size,
        padding=padding,
    )


def encode(job, args, device):
    vae = load_vae(args, device)
    high_path, low_path, _, _ = resolve_turbo_experts(args.model, getattr(args, "lora", None))
    config = read_expert_config(low_path)
    alignment = compute_pixel_alignment(vae.config.spatial_compression_ratio, config["patch_size"])
    state = _prepare_job_media(job, vae, alignment, device)
    del vae
    query = load_query(args, device)
    context = query(
        [job["prompt"]],
        task="video",
        source_videos=state["pixels"],
        video_fps=[state["fps"]],
        reference_images=state["refs"],
        anchor_pixel_indices=state["anchor_tensor"],
        reference_kind_ids=state["kinds"],
        drop_reference_images=False,
    )[0].bfloat16()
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
            job = state["job"]
            state["context"] = (
                query(
                    [job["prompt"]],
                    task="video",
                    source_videos=state["pixels"],
                    video_fps=[state["fps"]],
                    reference_images=state["refs"],
                    anchor_pixel_indices=state["anchor_tensor"],
                    reference_kind_ids=state["kinds"],
                    drop_reference_images=False,
                )[0]
                .bfloat16()
                .cpu()
            )
            # Pixel inputs are no longer needed after VAE + Qwen encoding.
            del state["pixels"], state["refs"], state["anchor_tensor"], state["kinds"]
        del query
        gc.collect()
        torch.cuda.empty_cache()

        # Phase 3 & 4: High-noise and low-noise DiT experts (loaded once per phase)
        schedulers = [LightX2VFourStep(device, shift=5) for _ in states]
        expert_specs = (
            ("high", (0, 1), high_path, high_lora),
            ("low", (2, 3), low_path, low_lora),
        )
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
                latent = state["latent"].to(device)
                context = state["context"].to(device)
                visual = {k: v.to(device) for k, v in state["visual"].items()}
                for index in steps:
                    t = scheduler.timesteps[index]
                    velocity = model(latent.bfloat16(), t.expand(1), [context], **visual).float()
                    latent = scheduler.step(velocity, t, latent)[0]
                    if not torch.isfinite(latent).all():
                        raise FloatingPointError(f"Nonfinite latents at step {index + 1}")
                state["latent"] = latent.cpu()
                del latent, context, visual, velocity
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
            latent = state["latent"].to(device)
            video = vae.decode(latent.bfloat16()).sample[0].permute(1, 0, 2, 3).float()
            del latent
            if (
                video.shape != (job.get("num_frames", 49), 3, *state["size"])
                or not torch.isfinite(video).all()
            ):
                raise RuntimeError("Invalid decoded video")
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
