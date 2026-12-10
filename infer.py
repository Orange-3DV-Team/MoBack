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
    args = parser.parse_args()
    from pipelines.turbo import run, validate

    jobs = [json.loads(line) for line in args.manifest.read_text().splitlines() if line.strip()]
    if not jobs:
        parser.error("the manifest is empty")
    ids = set()
    for job in jobs:
        validate(job)
        name = job["id"]
        if name in ids or (args.output / (name + ".mp4")).exists():
            parser.error(f"duplicate job or existing output for {name}")
        ids.add(name)
    args.output.mkdir(parents=True, exist_ok=True)
    run(args, jobs)


if __name__ == "__main__":
    main()
