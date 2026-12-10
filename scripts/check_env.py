#!/usr/bin/env python3
"""Zero-dependency environment, GPU/VRAM, mirror, and weight readiness checker for MoBack.

Designed for both humans and AI coding agents (`--json`) to deploy MoBack in one pass.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import platform
import re
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path


REQUIRED_PACKAGES = (
    "torch",
    "torchvision",
    "transformers",
    "diffusers",
    "peft",
    "accelerate",
    "safetensors",
    "numpy",
    "PIL",
    "imageio",
    "einops",
    "requests",
)

OPTIONAL_ACCEL_PACKAGES = ("triton", "av", "decord", "func_timeout")
OPTIONAL_HUB_PACKAGES = ("huggingface_hub", "modelscope")


def detect_gpus() -> tuple[list[dict], str | None]:
    if shutil.which("nvidia-smi") is None:
        return [], None
    cuda_version = None
    try:
        header = subprocess.check_output(["nvidia-smi"], text=True, timeout=5, stderr=subprocess.DEVNULL)
        match = re.search(r"CUDA Version:\s*([0-9]+\.[0-9]+)", header)
        if match:
            cuda_version = match.group(1)
    except Exception:
        pass
    gpus = []
    try:
        out = subprocess.check_output(
            ["nvidia-smi", "--query-gpu=index,name,memory.total", "--format=csv,noheader,nounits"],
            text=True,
            timeout=5,
            stderr=subprocess.DEVNULL,
        )
        for line in out.splitlines():
            parts = [p.strip() for p in line.split(",")]
            if len(parts) == 3 and parts[2].isdigit():
                vram_mib = int(parts[2])
                gpus.append(
                    {
                        "index": int(parts[0]),
                        "name": parts[1],
                        "vram_gib": round(vram_mib / 1024.0, 1),
                    }
                )
    except Exception:
        pass
    return gpus, cuda_version


def recommend_cuda_wheel(cuda_version: str | None) -> str:
    if not cuda_version:
        return "cu128"
    try:
        major, minor = (int(x) for x in cuda_version.split(".")[:2])
    except ValueError:
        return "cu128"
    if (major, minor) >= (13, 0):
        return "cu130"
    if (major, minor) >= (12, 8):
        return "cu128"
    return "cu126"


def recommend_memory_flags(max_vram_gib: float | None) -> list[str]:
    if max_vram_gib is None:
        return ["--low-vram", "--offload-vae-cache"]
    if max_vram_gib >= 78.0:
        return []
    if max_vram_gib >= 46.0:
        return ["--offload-dit"]
    if max_vram_gib >= 23.0:
        return ["--low-vram"]
    return ["--low-vram", "--offload-vae-cache"]


def check_packages() -> dict[str, dict]:
    result = {}
    for mod in (*REQUIRED_PACKAGES, *OPTIONAL_ACCEL_PACKAGES, *OPTIONAL_HUB_PACKAGES):
        spec = importlib.util.find_spec(mod)
        info = {"installed": spec is not None, "required": mod in REQUIRED_PACKAGES}
        if spec is not None and mod in ("torch", "triton", "transformers", "diffusers", "peft", "accelerate"):
            try:
                m = __import__(mod)
                info["version"] = getattr(m, "__version__", None)
                if mod == "torch":
                    info["cuda_build"] = getattr(m.version, "cuda", None)
                    info["cuda_available"] = bool(m.cuda.is_available())
            except Exception as exc:
                info["import_error"] = f"{type(exc).__name__}: {exc}"
        result[mod] = info
    return result


def check_weights(weights_root: Path) -> dict[str, dict]:
    turbo_root = weights_root / "MoBack-Turbo"
    qwen_dir = weights_root / "Qwen3-VL-8B-Instruct"
    wan_dir = weights_root / "Wan2.2-T2V-A14B"
    vae_candidates = [
        weights_root / "Wan2.1_VAE.pth",
        weights_root / "wan_2.1_vae.safetensors",
        wan_dir / "Wan2.1_VAE.pth",
        wan_dir / "wan_2.1_vae.safetensors",
    ]
    vae_path = next((p for p in vae_candidates if p.is_file()), None)

    def missing_paths(items: list[tuple[str, Path, str]]) -> list[str]:
        missing = []
        for label, path, kind in items:
            ok = path.is_dir() if kind == "dir" else path.is_file()
            if not ok:
                missing.append(label)
        return missing

    turbo_missing = missing_paths(
        [
            ("MoBack-Turbo/high_noise_model/config.json", turbo_root / "high_noise_model/config.json", "file"),
            ("MoBack-Turbo/low_noise_model/config.json", turbo_root / "low_noise_model/config.json", "file"),
            ("MoBack-Turbo/query_contract.json", turbo_root / "query_contract.json", "file"),
            ("MoBack-Turbo/query_ema.safetensors", turbo_root / "query_ema.safetensors", "file"),
            ("MoBack-Turbo/adapters/high_noise_model.safetensors", turbo_root / "adapters/high_noise_model.safetensors", "file"),
            ("MoBack-Turbo/adapters/low_noise_model.safetensors", turbo_root / "adapters/low_noise_model.safetensors", "file"),
            ("Qwen3-VL-8B-Instruct/config.json", qwen_dir / "config.json", "file"),
        ]
    )
    if vae_path is None:
        turbo_missing.append("Wan2.1_VAE.pth")

    stage1_missing = missing_paths(
        [
            ("MoBack-Turbo/stage1_t2v/query_contract.json", turbo_root / "stage1_t2v/query_contract.json", "file"),
            ("MoBack-Turbo/stage1_t2v/query_conditioner.safetensors", turbo_root / "stage1_t2v/query_conditioner.safetensors", "file"),
            ("Qwen3-VL-8B-Instruct/config.json", qwen_dir / "config.json", "file"),
            ("Wan2.2-T2V-A14B/high_noise_model/config.json", wan_dir / "high_noise_model/config.json", "file"),
            ("Wan2.2-T2V-A14B/low_noise_model/config.json", wan_dir / "low_noise_model/config.json", "file"),
        ]
    )
    if vae_path is None:
        stage1_missing.append("Wan2.1_VAE.pth")

    return {
        "weights_root": str(weights_root),
        "vae_found": str(vae_path) if vae_path else None,
        "moback_turbo": {"ready": not turbo_missing, "missing": turbo_missing},
        "stage1_t2v": {"ready": not stage1_missing, "missing": stage1_missing},
    }


def probe_mirrors(timeout: float = 3.0) -> dict:
    endpoints = {
        "huggingface": "https://huggingface.co/api/models/ShaoDingBao/MoBack-Turbo",
        "hf-mirror": "https://hf-mirror.com/api/models/ShaoDingBao/MoBack-Turbo",
        "modelscope": "https://www.modelscope.cn/api/v1/models/lalaalla/MoBack-Turbo",
    }
    status = {}
    for name, url in endpoints.items():
        try:
            req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "MoBack-EnvCheck/1.0"})
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                status[name] = {"reachable": resp.status < 400, "http_status": resp.status}
        except Exception as exc:
            status[name] = {"reachable": False, "error": type(exc).__name__}
    recommended = next(
        (k for k in ("huggingface", "modelscope", "hf-mirror") if status[k]["reachable"]),
        "modelscope",
    )
    return {"endpoints": status, "recommended_hub": recommended}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--weights", type=Path, default=Path("weights"), help="Weights directory to inspect")
    parser.add_argument("--check-mirrors", action="store_true", help="Probe HF / HF-Mirror / ModelScope reachability")
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON output")
    args = parser.parse_args()

    gpus, driver_cuda = detect_gpus()
    max_vram = max((g["vram_gib"] for g in gpus), default=None)
    disk_target = args.weights if args.weights.exists() else Path.cwd()
    disk_free_gib = round(shutil.disk_usage(disk_target).free / (1024**3), 1)
    packages = check_packages()
    missing_req = [k for k, v in packages.items() if v["required"] and not v["installed"]]
    if not packages["av"]["installed"] and not packages["decord"]["installed"]:
        missing_req.append("av (or decord)")

    report = {
        "os": platform.system(),
        "python": platform.python_version(),
        "python_ok": sys.version_info >= (3, 10),
        "gpus": gpus,
        "driver_cuda": driver_cuda,
        "cuda_wheel_tag": recommend_cuda_wheel(driver_cuda),
        "recommended_memory_flags": recommend_memory_flags(max_vram),
        "recommended_env": (
            {"PYTORCH_ALLOC_CONF": "expandable_segments:True"}
            if max_vram is not None and max_vram < 48.0
            else {}
        ),
        "disk_free_gib": disk_free_gib,
        "missing_required_packages": missing_req,
        "packages": packages,
        "weights": check_weights(args.weights),
    }
    if args.check_mirrors:
        report["mirrors"] = probe_mirrors()

    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return

    print(f"OS / Python       : {report['os']} / {report['python']} ({'OK' if report['python_ok'] else 'NEED >=3.10'})")
    if gpus:
        gpu_str = ", ".join(f"GPU{g['index']} {g['name']} ({g['vram_gib']} GiB)" for g in gpus)
    else:
        gpu_str = "None detected via nvidia-smi"
    print(f"GPUs / Driver CUDA: {gpu_str} | CUDA {driver_cuda or 'unknown'} -> wheel {report['cuda_wheel_tag']}")
    flags = " ".join(report["recommended_memory_flags"]) or "(none - resident)"
    print(f"Recommended Flags : {flags}")
    print(f"Free Disk Space   : {disk_free_gib} GiB (at {disk_target})")
    print(f"Missing Packages  : {', '.join(missing_req) if missing_req else 'None (all required installed)'}")
    print(
        f"MoBack-Turbo Ready: {report['weights']['moback_turbo']['ready']}"
        + (
            ""
            if report["weights"]["moback_turbo"]["ready"]
            else f" (missing: {', '.join(report['weights']['moback_turbo']['missing'])})"
        )
    )
    print(
        f"Stage-1 T2V Ready : {report['weights']['stage1_t2v']['ready']}"
        + (
            ""
            if report["weights"]["stage1_t2v"]["ready"]
            else f" (missing: {', '.join(report['weights']['stage1_t2v']['missing'])})"
        )
    )
    if "mirrors" in report:
        m = report["mirrors"]
        summary = ", ".join(f"{k}={'OK' if v['reachable'] else 'NO'}" for k, v in m["endpoints"].items())
        print(f"Hub Reachability  : {summary} -> recommended: {m['recommended_hub']}")


if __name__ == "__main__":
    main()
