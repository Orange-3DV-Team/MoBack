"""ComfyUI inputs and execution for the standalone MoBack-Turbo pipeline."""

from fractions import Fraction
import json
import logging
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from uuid import uuid4

import av
import folder_paths
import torch
from comfy import model_management as mm
from comfy.utils import ProgressBar
from comfy_api.latest import InputImpl
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
folder_paths.add_model_folder_path("moback", str(Path(folder_paths.models_dir) / "moback"))

MEMORY_FLAGS = {
    "auto": None,
    "low_vram": ("--low-vram",),
    "offload_dit": ("--offload-dit",),
    "resident": (),
}

_MISSING_TURBO_HINT = "<Put MoBack-Turbo folder in ComfyUI/models/moback/>"
_MISSING_QWEN_HINT = "<Put Qwen3-VL-8B-Instruct folder in ComfyUI/models/text_encoders/>"


def _resolve_memory_flags(memory_mode, offload_vae_cache, device):
    if memory_mode != "auto":
        flags = list(MEMORY_FLAGS[memory_mode])
        if offload_vae_cache:
            flags.append("--offload-vae-cache")
        return flags, memory_mode in ("offload_dit", "low_vram")

    vram_gib = torch.cuda.get_device_properties(device).total_memory / (1024**3)
    if vram_gib >= 78.0:
        flags = []
    elif vram_gib >= 46.0:
        flags = ["--offload-dit"]
    elif vram_gib >= 23.0:
        flags = ["--low-vram"]
    else:
        flags = ["--low-vram", "--offload-vae-cache"]
    if offload_vae_cache and "--offload-vae-cache" not in flags:
        flags.append("--offload-vae-cache")
    return flags, vram_gib < 48.0


def model_directories(category, marker):
    choices = {}
    for root in map(Path, folder_paths.get_folder_paths(category)):
        if root.is_dir():
            for directory in sorted(root.iterdir()):
                if (directory / marker).is_file():
                    choices.setdefault(directory.name, directory)
    return choices


class MoBackTurboModelLoader:
    CATEGORY = "MoBack/Turbo"
    FUNCTION = "select"
    RETURN_TYPES = ("MOBACK_TURBO_MODEL",)
    RETURN_NAMES = ("model",)
    DESCRIPTION = "Select the Turbo bundle, Qwen3-VL directory and Wan VAE used for each edit."

    @classmethod
    def INPUT_TYPES(cls):
        turbo_choices = list(model_directories("moback", "query_contract.json")) or [_MISSING_TURBO_HINT]
        qwen_choices = list(model_directories("text_encoders", "video_preprocessor_config.json")) or [
            _MISSING_QWEN_HINT
        ]
        vae_choices = folder_paths.get_filename_list("vae") or ["<Put Wan2.1_VAE.pth in ComfyUI/models/vae/>"]
        return {
            "required": {
                "turbo": (turbo_choices,),
                "qwen": (qwen_choices,),
                "vae": (vae_choices,),
            }
        }

    def select(self, turbo, qwen, vae):
        turbo_map = model_directories("moback", "query_contract.json")
        if turbo not in turbo_map:
            raise FileNotFoundError(
                f"MoBack-Turbo bundle '{turbo}' not found. Place it in ComfyUI/models/moback/MoBack-Turbo/."
            )
        qwen_map = model_directories("text_encoders", "video_preprocessor_config.json")
        if qwen not in qwen_map:
            raise FileNotFoundError(
                f"Qwen3-VL directory '{qwen}' not found. Place Qwen3-VL-8B-Instruct in ComfyUI/models/text_encoders/."
            )
        bundle = turbo_map[turbo]
        encoder = qwen_map[qwen]
        vae_path = folder_paths.get_full_path_or_raise("vae", vae)
        return ((bundle, encoder, vae_path),)


def rgb8(image):
    return image[..., :3].detach().mul(255).round().clamp_(0, 255).to(torch.uint8).cpu().numpy()


def stage_video(video, work, start, frames, stride, anchors):
    if isinstance(video, InputImpl.VideoFromFile) and video.get_active_trim_window() == (0, 0):
        source = video.get_stream_source()
        if isinstance(source, (str, os.PathLike)):
            path = Path(source).resolve()
        else:
            path = work / "source.video"
            with path.open("wb") as target:
                shutil.copyfileobj(source, target)
        return dict(
            source_video=str(path), clip_start_frame=start, frame_stride=stride, anchor_frame_indices=anchors
        )

    # A slice or an image batch has its own timeline. Hand just the sampled
    # frames to Decord. FFV1 in AVI preserves RGB bytes and the rational rate.
    components = video.get_components()
    last = start + (frames - 1) * stride
    if last >= len(components.images):
        raise ValueError(
            f"Requested frame {last}, but the input VIDEO contains {len(components.images)} frames."
        )
    path = work / "source.avi"
    rate = Fraction(components.frame_rate).limit_denominator(1000000) / stride
    with av.open(str(path), "w") as output:
        stream = output.add_stream("ffv1", rate=rate)
        stream.height, stream.width = components.images.shape[1:3]
        stream.pix_fmt = "bgr0"
        for index in range(start, last + 1, stride):
            mm.throw_exception_if_processing_interrupted()
            frame = av.VideoFrame.from_ndarray(rgb8(components.images[index]), format="rgb24")
            output.mux(stream.encode(frame))
        output.mux(stream.encode())
    return dict(
        source_video=str(path),
        clip_start_frame=0,
        frame_stride=1,
        anchor_frame_indices=[(index - start) // stride for index in anchors],
    )


def stage_references(task, images, anchor_text, start, frames, stride, work):
    try:
        anchors = [int(item.strip()) for item in anchor_text.split(",")] if anchor_text.strip() else []
    except ValueError as exc:
        raise ValueError("Enter anchor frames as comma-separated integers, e.g. 0,24,48.") from exc
    count = 0 if images is None else len(images)
    if count != len(anchors) or count not in ((0,) if task == "A" else (1, 2, 3)):
        raise ValueError(
            "Task A takes no references or anchors. B/C need 1–3 images and one anchor per image."
        )
    if len(set(anchors)) != count or any(
        i not in range(start, start + frames * stride, stride) for i in anchors
    ):
        raise ValueError("Anchors must be distinct frame indices on the sampled clip.")
    paths = []
    for index in range(count):
        path = work / f"reference-{index}.png"
        Image.fromarray(rgb8(images[index])).save(path)
        paths.append(str(path))
    return paths, anchors


def turbo_python():
    configured = os.environ.get("MOBACK_TURBO_PYTHON")
    if configured:
        python = Path(configured).expanduser()
        if not python.is_absolute() or not python.is_file():
            raise ValueError("MOBACK_TURBO_PYTHON must point to an executable Python using an absolute path.")
        return str(python)
    candidates = (
        ROOT / ".venv" / "Scripts" / "python.exe",
        ROOT / ".venv" / "bin" / "python",
    )
    for local in candidates:
        if local.is_file():
            return str(local)
    return sys.executable


def run_worker(command, work, device, *, expandable_segments=False):
    env = os.environ.copy()
    index = device.index if device.index is not None else torch.cuda.current_device()
    visible = env.get("CUDA_VISIBLE_DEVICES")
    env["CUDA_VISIBLE_DEVICES"] = visible.split(",")[index].strip() if visible else str(index)
    if expandable_segments and "PYTORCH_ALLOC_CONF" not in env:
        env["PYTORCH_ALLOC_CONF"] = "expandable_segments:True"
    mm.throw_exception_if_processing_interrupted()
    mm.free_memory(float("inf"), device)
    mm.soft_empty_cache()
    progress = ProgressBar(3)
    stages = {"Sampling with the high-noise expert": 1, "Sampling with the low-noise expert": 2}
    log_path = work / "inference.log"
    with log_path.open("wb") as log, log_path.open("r", errors="replace") as reader:
        process = subprocess.Popen(command, cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT)
        try:
            while process.poll() is None:
                mm.throw_exception_if_processing_interrupted()
                for line in reader:
                    message = line.rstrip()
                    if message in stages:
                        progress.update_absolute(stages[message])
                    logging.info("[MoBack-Turbo] %s", message)
                try:
                    process.wait(timeout=0.5)
                except subprocess.TimeoutExpired:
                    pass
            if process.returncode:
                tail = log_path.read_text(errors="replace").splitlines()[-15:]
                raise RuntimeError(f"MoBack-Turbo exited with code {process.returncode}.\n" + "\n".join(tail))
            progress.update_absolute(3)
        finally:
            if process.poll() is None:
                process.terminate()
                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()


class MoBackTurboEdit:
    CATEGORY = "MoBack/Turbo"
    FUNCTION = "edit"
    RETURN_TYPES = ("VIDEO",)
    RETURN_NAMES = ("video",)
    DESCRIPTION = (
        "Run a four-step text edit (A), background reference edit (B), or edited-keyframe propagation (C)."
    )

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "model": ("MOBACK_TURBO_MODEL",),
                "video": ("VIDEO",),
                "task": (["A", "B", "C"],),
                "prompt": (
                    "STRING",
                    {"multiline": True, "default": "Replace the background with a sunlit garden."},
                ),
                "seed": (
                    "INT",
                    {"default": 42, "min": 0, "max": 0xFFFFFFFFFFFFFFFF, "control_after_generate": True},
                ),
                "num_frames": ("INT", {"default": 49, "min": 1, "step": 4}),
                "clip_start_frame": ("INT", {"default": 0, "min": 0}),
                "frame_stride": ("INT", {"default": 1, "min": 1}),
                "anchor_frames": (
                    "STRING",
                    {
                        "default": "",
                        "tooltip": "B/C: source frame indices in reference batch order, e.g. 0,24,48.",
                    },
                ),
                "resolution_mode": (["original", "max_side", "fixed"],),
                "max_side": ("INT", {"default": 720, "min": 16}),
                "width": ("INT", {"default": 832, "min": 16, "step": 16}),
                "height": ("INT", {"default": 480, "min": 16, "step": 16}),
                "memory_mode": (list(MEMORY_FLAGS),),
                "offload_vae_cache": ("BOOLEAN", {"default": False}),
            },
            "optional": {"reference_images": ("IMAGE",)},
        }

    def edit(
        self,
        model,
        video,
        task,
        prompt,
        seed,
        num_frames,
        clip_start_frame,
        frame_stride,
        anchor_frames,
        resolution_mode,
        max_side,
        width,
        height,
        memory_mode,
        offload_vae_cache,
        reference_images=None,
    ):
        device = mm.get_torch_device()
        if device.type != "cuda":
            raise RuntimeError("MoBack-Turbo requires a CUDA GPU with BF16 support.")
        if (num_frames - 1) % 4:
            raise ValueError("num_frames must be 4k+1, e.g. 9, 25 or 49.")
        if resolution_mode == "fixed" and (width % 16 or height % 16):
            raise ValueError("Fixed width and height must be divisible by 16.")
        bundle, qwen, vae = model
        temp = Path(folder_paths.get_temp_directory())
        temp.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(prefix="moback-job-", dir=temp) as scratch:
            work = Path(scratch)
            paths, anchors = stage_references(
                task, reference_images, anchor_frames, clip_start_frame, num_frames, frame_stride, work
            )
            source = stage_video(video, work, clip_start_frame, num_frames, frame_stride, anchors)
            job = dict(
                id="edit",
                task=task,
                prompt=prompt,
                seed=seed,
                num_frames=num_frames,
                **source,
                reference_images=paths,
                resolution_mode=resolution_mode,
                resolution_max_side=max_side,
                width=width,
                height=height,
            )
            manifest = work / "job.jsonl"
            manifest.write_text(json.dumps(job) + "\n")
            mem_flags, use_expandable = _resolve_memory_flags(memory_mode, offload_vae_cache, device)
            command = [
                turbo_python(),
                "-E",
                "-u",
                str(ROOT / "infer.py"),
                "--model",
                str(bundle),
                "--qwen",
                str(qwen),
                "--vae",
                str(vae),
                "--manifest",
                str(manifest),
                "--output",
                str(work),
                *mem_flags,
            ]
            adapters_dir = bundle / "adapters"
            if adapters_dir.is_dir():
                command.extend(["--lora", str(adapters_dir)])
            run_worker(command, work, device, expandable_segments=use_expandable)
            # VIDEO is lazy. Downstream nodes must be able to read it after the job exits.
            result = temp / f"moback-{uuid4().hex}.mp4"
            (work / "edit.mp4").rename(result)
        return (InputImpl.VideoFromFile(str(result)),)


NODE_CLASS_MAPPINGS = {"MoBackTurboModelLoader": MoBackTurboModelLoader, "MoBackTurboEdit": MoBackTurboEdit}
NODE_DISPLAY_NAME_MAPPINGS = {
    "MoBackTurboModelLoader": "MoBack-Turbo Model Loader",
    "MoBackTurboEdit": "MoBack-Turbo Video Edit",
}
