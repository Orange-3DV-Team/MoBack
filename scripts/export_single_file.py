#!/usr/bin/env python3
"""Export MoBack-Turbo experts as pre-merged single-file BF16 / FP8 .safetensors checkpoints.

Designed for direct drop-in use with:
  - ComfyUI-MoBack & MoBack CLI (single-file BF16 / FP8 / scaled FP8)
  - Kijai's ComfyUI-WanVideoWrapper (native keys + scaled FP8 convention)
  - Comfy-Org/ComfyUI core (`--key-format comfyui` or native)

Example:
  python scripts/export_single_file.py \
    --model weights/MoBack-Turbo \
    --output exports/MoBack-Turbo-SingleFile \
    --dtypes bf16,fp8_e4m3fn_scaled \
    --include-conditioner \
    --verify
"""

from __future__ import annotations

import argparse
import gc
import json
import math
import shutil
import time
from pathlib import Path

import torch
from safetensors import safe_open
from safetensors.torch import load_file, save_file

VALID_DTYPES = ("bf16", "fp8_e4m3fn", "fp8_e4m3fn_scaled")
VALID_BRANCHES = ("high", "low")
VALID_KEY_FORMATS = ("native", "comfyui")

# Quantize only large 2D Transformer block linear matrices (self_attn/cross_attn/ffn).
# Sensitive tensors (norms, biases, embeddings, patch_embedding, head, modulation,
# time/text embeddings, segment/ref/anchor embeddings, and VSA gate_compress) stay BF16.
_QUANTIZABLE_BLOCK_SUFFIXES = (
    ".self_attn.q.weight",
    ".self_attn.k.weight",
    ".self_attn.v.weight",
    ".self_attn.o.weight",
    ".cross_attn.q.weight",
    ".cross_attn.k.weight",
    ".cross_attn.v.weight",
    ".cross_attn.o.weight",
    ".ffn.0.weight",
    ".ffn.2.weight",
)


def should_quantize_fp8(key: str, tensor: torch.Tensor) -> bool:
    if tensor.ndim != 2 or not key.startswith("blocks."):
        return False
    return key.endswith(_QUANTIZABLE_BLOCK_SUFFIXES)


def load_sharded_state_dict(expert_dir: Path) -> tuple[dict[str, torch.Tensor], dict]:
    config_path = expert_dir / "config.json"
    if not config_path.is_file():
        raise FileNotFoundError(f"Missing config.json in {expert_dir}")
    config = json.loads(config_path.read_text())

    index_path = expert_dir / "diffusion_pytorch_model.safetensors.index.json"
    if index_path.is_file():
        shard_files = sorted(set(json.loads(index_path.read_text())["weight_map"].values()))
    else:
        shard_files = ["diffusion_pytorch_model.safetensors"]

    state: dict[str, torch.Tensor] = {}
    for filename in shard_files:
        shard = load_file(str(expert_dir / filename), device="cpu")
        for key, value in shard.items():
            clean_key = key.removeprefix("model.diffusion_model.").removeprefix("diffusion_model.")
            state[clean_key] = value
        del shard
    return state, config


def load_lora_pairs(lora_path: Path) -> list[tuple[str, torch.Tensor, torch.Tensor, float]]:
    weights = load_file(str(lora_path), device="cpu")
    pairs = []
    used = set()
    for key, down in weights.items():
        if not key.endswith(".lora_down.weight"):
            continue
        base = key.removesuffix(".lora_down.weight")
        up_key = base + ".lora_up.weight"
        up = weights[up_key]
        param_name = base.removeprefix("diffusion_model.") + ".weight"
        alpha_key = base + ".alpha"
        scale = float(weights[alpha_key]) / down.shape[0] if alpha_key in weights else 1.0
        pairs.append((param_name, down, up, scale))
        used.update((key, up_key))
        if alpha_key in weights:
            used.add(alpha_key)
    if not pairs or used != set(weights):
        raise ValueError(f"Unconsumed LoRA keys in {lora_path}: {sorted(set(weights) - used)[:5]}")
    return pairs


@torch.no_grad()
def merge_lora_in_fp32(
    state: dict[str, torch.Tensor],
    lora_path: Path,
    *,
    strength: float = 1.0,
    merge_device: str = "cpu",
) -> int:
    """Merge paired LightX2V Turbo LoRA into state dict in FP32, storing merged FP32 or BF16."""
    pairs = load_lora_pairs(lora_path)
    dev = torch.device(merge_device)
    for name, down, up, scale in pairs:
        if name not in state:
            raise KeyError(f"LoRA target parameter not found in expert state dict: {name}")
        base = state[name]
        if tuple(base.shape) != (up.shape[0], down.shape[1]):
            raise ValueError(
                f"Shape mismatch for {name}: base={tuple(base.shape)}, "
                f"lora=({up.shape[0]}, {down.shape[1]})"
            )
        w = base.to(device=dev, dtype=torch.float32)
        delta = up.to(device=dev, dtype=torch.float32) @ down.to(device=dev, dtype=torch.float32)
        factor = scale * strength
        if factor != 1.0:
            delta.mul_(factor)
        w.add_(delta)
        # Keep merged weight in FP32 on CPU if we are going to quantize to FP8 next;
        # callers cast to BF16/FP8 per export format without double-rounding.
        state[name] = w.cpu()
        del w, delta
    return len(pairs)


def quantize_fp8_e4m3fn(
    tensor: torch.Tensor,
    *,
    scaled: bool,
    device: str = "cpu",
) -> tuple[torch.Tensor, torch.Tensor | None, float, float]:
    """Quantize a weight tensor to float8_e4m3fn (optionally with per-tensor FP32 scale_weight).

    Runs on `device` (CUDA when available) for 100x+ faster FP8 conversion than CPU emulation,
    then returns CPU tensors ready for safetensors serialization.
    """
    fp8_dtype = torch.float8_e4m3fn
    fp8_max = float(torch.finfo(fp8_dtype).max)  # 448.0
    dev = torch.device(device)
    w = tensor.to(device=dev, dtype=torch.float32)

    if scaled:
        amax = float(w.abs().amax().item())
        scale_val = max(amax / fp8_max, 1e-12)
        scale = torch.tensor(scale_val, dtype=torch.float32)
        q = (w / scale_val).clamp(-fp8_max, fp8_max).to(fp8_dtype)
        recon = q.float() * scale_val
    else:
        scale = None
        q = w.clamp(-fp8_max, fp8_max).to(fp8_dtype)
        recon = q.float()

    err = w - recon
    max_err = float(err.abs().amax().item())
    sig_power = float(w.pow(2).mean().item())
    err_power = float(err.pow(2).mean().item())
    sqnr_db = 10.0 * math.log10(max(sig_power, 1e-20) / max(err_power, 1e-20))
    return q.cpu(), scale, sqnr_db, max_err


def format_output_key(key: str, key_format: str) -> str:
    if key_format == "comfyui":
        return f"model.diffusion_model.{key}"
    return key


def build_export_state_dict(
    merged_state: dict[str, torch.Tensor],
    dtype_mode: str,
    key_format: str,
    *,
    quant_device: str = "cpu",
) -> tuple[dict[str, torch.Tensor], dict]:
    out: dict[str, torch.Tensor] = {}
    quantized_count = 0
    bf16_count = 0
    sqnrs: list[float] = []
    max_errs: list[float] = []

    for key, tensor in merged_state.items():
        out_key = format_output_key(key, key_format)
        if dtype_mode == "bf16" or not should_quantize_fp8(key, tensor):
            out[out_key] = tensor.to(dtype=torch.bfloat16).contiguous()
            bf16_count += 1
        else:
            scaled = dtype_mode == "fp8_e4m3fn_scaled"
            q, scale, sqnr_db, max_err = quantize_fp8_e4m3fn(
                tensor, scaled=scaled, device=quant_device
            )
            out[out_key] = q.contiguous()
            if scaled and scale is not None:
                scale_key = out_key[: -len(".weight")] + ".scale_weight"
                out[scale_key] = scale
            quantized_count += 1
            sqnrs.append(sqnr_db)
            max_errs.append(max_err)

    if dtype_mode == "fp8_e4m3fn_scaled":
        # Standard ComfyUI / Kijai WanVideoWrapper marker tensor for scaled FP8 detection.
        out["scaled_fp8"] = torch.empty(0, dtype=torch.float8_e4m3fn)

    stats = {
        "dtype_mode": dtype_mode,
        "quantized_tensors": quantized_count,
        "bf16_tensors": bf16_count,
        "total_tensors": len(out),
        "mean_sqnr_db": round(sum(sqnrs) / len(sqnrs), 2) if sqnrs else None,
        "min_sqnr_db": round(min(sqnrs), 2) if sqnrs else None,
        "max_abs_err": round(max(max_errs), 6) if max_errs else None,
    }
    return out, stats


def build_metadata(
    config: dict,
    branch: str,
    dtype_mode: str,
    key_format: str,
    merged_lora: bool,
    lora_strength: float,
) -> dict[str, str]:
    return {
        "architecture": "MoBackTransformer",
        "base_model": "Wan-AI/Wan2.2-T2V-A14B",
        "conditioner": "Qwen/Qwen3-VL-8B-Instruct",
        "moback_branch": branch,
        "merged_lora": "true" if merged_lora else "false",
        "lora_strength": str(lora_strength) if merged_lora else "0.0",
        "dtype_mode": dtype_mode,
        "fp8_format": "scaled_per_tensor_e4m3fn" if dtype_mode == "fp8_e4m3fn_scaled" else dtype_mode,
        "key_format": key_format,
        "vsa_sparsity": str(config.get("vsa_sparsity", 0.9)),
        "sampling_protocol": "LightX2VFourStep(2+2,shift=5,cfg=1.0)",
        "license": "Apache-2.0",
        "repo": "https://github.com/Orange-3DV-Team/MoBack",
        "moback_config": json.dumps(config, separators=(",", ":")),
    }


def verify_exported_file(path: Path, expected_tensors: int, *, device: str = "cpu") -> dict:
    nan_keys = []
    inf_keys = []
    count = 0
    dev = torch.device(device)
    with safe_open(str(path), framework="pt", device="cpu") as handle:
        meta = dict(handle.metadata() or {})
        for key in handle.keys():
            count += 1
            t = handle.get_tensor(key)
            if t.numel() == 0:
                continue
            tf = t.to(device=dev, dtype=torch.float32) if t.dtype == torch.float8_e4m3fn else t.float()
            if torch.isnan(tf).any().item():
                nan_keys.append(key)
            if torch.isinf(tf).any().item():
                inf_keys.append(key)
    if count != expected_tensors:
        raise RuntimeError(f"{path.name}: expected {expected_tensors} tensors, found {count}")
    if nan_keys or inf_keys:
        raise RuntimeError(f"{path.name}: non-finite values found (nan={nan_keys[:3]}, inf={inf_keys[:3]})")
    return {
        "file": path.name,
        "size_gib": round(path.stat().st_size / (1024**3), 3),
        "tensors": count,
        "metadata_keys": len(meta),
        "ok": True,
    }


def export_branch(
    *,
    model_dir: Path,
    lora_dir: Path | None,
    output_dir: Path,
    branch: str,
    dtypes: list[str],
    key_format: str,
    lora_strength: float,
    merge_device: str,
    verify: bool,
) -> list[dict]:
    expert_dir = model_dir / f"{branch}_noise_model"
    t0 = time.time()
    print(f"\n[{branch}] Loading sharded weights from {expert_dir} ...")
    state, config = load_sharded_state_dict(expert_dir)
    print(f"[{branch}] Loaded {len(state)} tensors in {time.time() - t0:.1f}s")

    merged_lora = False
    if lora_dir is not None:
        lora_file = lora_dir / f"{branch}_noise_model.safetensors"
        if not lora_file.is_file():
            raise FileNotFoundError(f"Missing paired Turbo LoRA: {lora_file}")
        t1 = time.time()
        n_merged = merge_lora_in_fp32(
            state, lora_file, strength=lora_strength, merge_device=merge_device
        )
        merged_lora = True
        print(
            f"[{branch}] Merged {n_merged} LoRA pairs in FP32 "
            f"(strength={lora_strength}, device={merge_device}) in {time.time() - t1:.1f}s"
        )

    reports = []
    suffix_tag = "_comfy" if key_format == "comfyui" else ""
    for dtype_mode in dtypes:
        t2 = time.time()
        export_sd, stats = build_export_state_dict(
            state, dtype_mode, key_format, quant_device=merge_device
        )
        meta = build_metadata(config, branch, dtype_mode, key_format, merged_lora, lora_strength)
        out_name = f"moback_turbo_{branch}_{dtype_mode}{suffix_tag}.safetensors"
        out_path = output_dir / out_name
        save_file(export_sd, str(out_path), metadata=meta)
        size_gib = out_path.stat().st_size / (1024**3)
        print(
            f"[{branch}] Wrote {out_path} ({size_gib:.2f} GiB, "
            f"{stats['quantized_tensors']} FP8 + {stats['bf16_tensors']} BF16) "
            f"in {time.time() - t2:.1f}s"
        )
        if stats["mean_sqnr_db"] is not None:
            print(
                f"[{branch}] Quantization quality ({dtype_mode}): "
                f"mean SQNR = {stats['mean_sqnr_db']:.2f} dB, "
                f"min SQNR = {stats['min_sqnr_db']:.2f} dB, "
                f"max |err| = {stats['max_abs_err']:.6f}"
            )
        entry = {"branch": branch, "path": str(out_path), **stats}
        if verify:
            entry["verification"] = verify_exported_file(out_path, len(export_sd), device=merge_device)
            print(f"[{branch}] Verified {out_path.name}: OK")
        reports.append(entry)
        del export_sd
        gc.collect()

    del state
    gc.collect()
    return reports


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--model",
        required=True,
        type=Path,
        help="Path to sharded MoBack-Turbo bundle directory (containing high_noise_model/ & low_noise_model/)",
    )
    parser.add_argument(
        "--lora",
        default=None,
        type=Path,
        help="Path to paired Turbo adapters directory (defaults to <model>/adapters)",
    )
    parser.add_argument(
        "--no-merge-lora",
        action="store_true",
        help="Export base expert weights without merging the paired Turbo LoRAs",
    )
    parser.add_argument(
        "--lora-strength",
        type=float,
        default=1.0,
        help="LoRA merge strength (default: 1.0)",
    )
    parser.add_argument(
        "--output",
        required=True,
        type=Path,
        help="Destination directory for exported single-file checkpoints",
    )
    parser.add_argument(
        "--branches",
        default="high,low",
        help="Comma-separated branches to export: high,low (default: high,low)",
    )
    parser.add_argument(
        "--dtypes",
        default="bf16,fp8_e4m3fn_scaled",
        help=f"Comma-separated dtypes to export from {VALID_DTYPES} (default: bf16,fp8_e4m3fn_scaled)",
    )
    parser.add_argument(
        "--key-format",
        choices=VALID_KEY_FORMATS,
        default="native",
        help="Checkpoint key naming: 'native' (MoBack/WanVideoWrapper) or 'comfyui' (model.diffusion_model.*)",
    )
    parser.add_argument(
        "--device",
        default="cuda" if torch.cuda.is_available() else "cpu",
        help="Device used for FP32 LoRA matmul merging (default: cuda if available else cpu)",
    )
    parser.add_argument(
        "--include-conditioner",
        action="store_true",
        help="Copy query_ema.safetensors and query_contract.json into --output so it forms a complete bundle",
    )
    parser.add_argument(
        "--verify",
        action="store_true",
        help="Re-open each exported .safetensors file to verify finite values and tensor counts",
    )
    args = parser.parse_args()

    branches = [b.strip() for b in args.branches.split(",") if b.strip()]
    for b in branches:
        if b not in VALID_BRANCHES:
            parser.error(f"Invalid branch {b!r}; expected subset of {VALID_BRANCHES}")

    dtypes = [d.strip() for d in args.dtypes.split(",") if d.strip()]
    for d in dtypes:
        if d not in VALID_DTYPES:
            parser.error(f"Invalid dtype {d!r}; expected subset of {VALID_DTYPES}")

    lora_dir = None if args.no_merge_lora else (args.lora or (args.model / "adapters"))
    args.output.mkdir(parents=True, exist_ok=True)

    all_reports = []
    for branch in branches:
        all_reports.extend(
            export_branch(
                model_dir=args.model,
                lora_dir=lora_dir,
                output_dir=args.output,
                branch=branch,
                dtypes=dtypes,
                key_format=args.key_format,
                lora_strength=args.lora_strength,
                merge_device=args.device,
                verify=args.verify,
            )
        )

    if args.include_conditioner:
        for fname in ("query_ema.safetensors", "query_contract.json"):
            src = args.model / fname
            if src.is_file():
                dst = args.output / fname
                shutil.copy2(src, dst)
                print(f"[bundle] Copied {fname} -> {dst}")

    summary_path = args.output / "export_manifest.json"
    summary_path.write_text(json.dumps(all_reports, indent=2) + "\n")
    print(f"\nDone. Export summary written to {summary_path}")


if __name__ == "__main__":
    main()
