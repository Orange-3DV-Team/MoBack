"""Run MoBack-Turbo background replacement on a JSONL manifest."""

import argparse
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--model", required=True, type=Path, help="MoBack-Turbo model directory"
    )
    parser.add_argument(
        "--lora",
        default=None,
        type=Path,
        help="Directory of the paired Turbo LoRAs (optional when using pre-merged single-file experts)",
    )
    parser.add_argument(
        "--qwen", required=True, type=Path, help="Local Qwen3-VL-8B-Instruct directory"
    )
    parser.add_argument(
        "--vae", required=True, type=Path, help="Wan2.1_VAE.pth from Wan2.2-T2V-A14B"
    )
    parser.add_argument("--manifest", required=True, type=Path, help="JSONL editing jobs")
    parser.add_argument("--output", required=True, type=Path, help="Destination directory")
    parser.add_argument(
        "--offload-dit",
        action="store_true",
        help="Keep expert weights in CPU RAM and load one Transformer block at a time.",
    )
    parser.add_argument(
        "--low-vram", action="store_true",
        help="Stream both the Qwen decoder and DiT blocks from CPU RAM.",
    )
    parser.add_argument(
        "--offload-vae-cache", action="store_true",
        help="Keep VAE frame history in CPU RAM between chunks. Can be combined with --low-vram.",
    )
    parser.add_argument(
        "--long-video", action="store_true",
        help="Edit a continuous shot in overlapping 49-frame windows (experimental). "
        "Omit num_frames to edit through the end of the source.",
    )
    parser.add_argument(
        "--window-cache", type=Path,
        help="Save and reuse denoised windows in this directory when resuming a long video.",
    )
    args = parser.parse_args()
    if args.window_cache and not args.long_video:
        parser.error("--window-cache requires --long-video")
    from pipelines.turbo import run, validate
    if args.long_video:
        from pipelines.long_video import check_long_media
        from video_io.streaming import check_output_directory

    jobs = [json.loads(line) for line in args.manifest.read_text().splitlines() if line.strip()]
    if not jobs:
        parser.error("the manifest is empty")
    ids = set()
    for job in jobs:
        try:
            validate(job, long_video=args.long_video)
            if args.long_video:
                check_long_media(job)
        except (ValueError, TypeError, KeyError, OSError) as exc:
            parser.error(f"job {len(ids) + 1}: {exc}")
        name = job["id"]
        if name in ids or (args.output / (name + ".mp4")).exists():
            parser.error(f"duplicate job or existing output for {name}")
        ids.add(name)
    if args.long_video:
        check_output_directory(args.output)
    else:
        args.output.mkdir(parents=True, exist_ok=True)
    run(args, jobs)


if __name__ == "__main__":
    main()
