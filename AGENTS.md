# MoBack Agent Setup & Reproduction Guide

This file enables AI coding agents (Claude Code, Codex, Antigravity, Cursor, Gemini CLI, Windsurf, etc.) to deploy, configure, and verify **MoBack** end-to-end from a single user instruction.

---

## 0. Clarify Target Mode (Only If Unspecified)

MoBack supports three user workflows. If the user's request does not specify which one(s) they want, default to **MoBack-Turbo Background Replacement** (or ask once briefly before downloading large weights):

| Mode | Entrypoint | Weights Needed | Disk Space |
| :--- | :--- | :--- | :--- |
| **MoBack-Turbo Background Replacement** (Tasks A / B / C) | `infer.py` | `MoBack-Turbo` (~65 GB, includes `adapters/`), `Qwen3-VL-8B-Instruct` (~18 GB), `Wan2.1_VAE.pth` (~0.5 GB) | ~90 GB |
| **Stage-1 Aligned T2V** (Text-to-Video) | `infer_t2v.py` | `MoBack-Turbo/stage1_t2v/` (~0.85 GB), `Qwen3-VL-8B-Instruct` (~18 GB), `Wan2.2-T2V-A14B` (~60 GB) | ~85 GB |
| **ComfyUI Custom Nodes** | [ComfyUI-MoBack](https://github.com/ShaoDingBao/ComfyUI-MoBack) | Single-file BF16/FP8 (`comfyui/`) or sharded bundle + existing ComfyUI installation | ~50–90 GB |

> **Guardrail:** Always check free disk space first (`python3 scripts/check_env.py --json`) and confirm with the user before downloading `>10 GB` of checkpoints if disk headroom is tight or the target directory is unclear.

---

## 1. Probe Hardware, CUDA, Disk, and Existing Weights

Run the zero-dependency environment probe first:

```bash
python3 scripts/check_env.py --weights weights --check-mirrors --json
```

Read the JSON output to determine:
- `cuda_wheel_tag`: recommended PyTorch CUDA wheel tag (`cu130`, `cu128`, or `cu126`).
- `recommended_memory_flags`: exact VRAM flags for this GPU.
- `recommended_hub`: fastest reachable model hub (`huggingface`, `hf-mirror`, or `modelscope`).
- `packages`: which Python packages are already installed or missing.
- `weights`: which weight folders are already present vs. missing.

**Requirements check:** Linux + NVIDIA CUDA GPU with BF16 support (Ampere SM80+ / Hopper SM90 / Blackwell SM120) + Python `>=3.10`. If no CUDA GPU is available, stop and inform the user.

---

## 2. Create Environment & Install Dependencies

If the current environment does not already satisfy all packages in `scripts/check_env.py`:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip

# Match CUDA wheel tag from check_env.py (e.g., cu130 / cu128 / cu126)
python -m pip install torch torchvision --index-url https://download.pytorch.org/whl/cu130
python -m pip install -r requirements.txt
```

Verify the installation (must exit 0):

```bash
.venv/bin/python scripts/check_env.py --weights weights
.venv/bin/python infer.py --help
.venv/bin/python infer_t2v.py --help
```

---

## 3. Download Model Weights (Pick Fastest Reachable Hub)

Check `recommended_hub` from `scripts/check_env.py --check-mirrors`:
- If `huggingface.co` is reachable and fast, use **Hugging Face** (`hf download`).
- If in mainland China (or `huggingface.co` is slow/unreachable), prefer **ModelScope** (`modelscope download`) or **HF-Mirror** (`HF_ENDPOINT=https://hf-mirror.com` with proxy unset so downloads do not consume VPN quota).

### 3A. MoBack-Turbo Background Replacement Weights

```bash
# Option 1: Hugging Face (or prefix with HF_ENDPOINT=https://hf-mirror.com)
pip install -U huggingface_hub
hf download ShaoDingBao/MoBack-Turbo --local-dir weights/MoBack-Turbo
hf download Qwen/Qwen3-VL-8B-Instruct --local-dir weights/Qwen3-VL-8B-Instruct
hf download Wan-AI/Wan2.2-T2V-A14B Wan2.1_VAE.pth --local-dir weights

# Option 2: ModelScope
pip install -U modelscope
modelscope download --model lalaalla/MoBack-Turbo --local_dir weights/MoBack-Turbo
modelscope download --model Qwen/Qwen3-VL-8B-Instruct --local_dir weights/Qwen3-VL-8B-Instruct
modelscope download --model Wan-AI/Wan2.2-T2V-A14B Wan2.1_VAE.pth --local_dir weights
```

### 3B. Stage-1 Aligned T2V Weights (Lightweight 845 MB Conditioner + Native Wan2.2)

```bash
# Option 1: Hugging Face (only pulls stage1_t2v/ instead of full 65 GB bundle)
hf download ShaoDingBao/MoBack-Turbo --include "stage1_t2v/*" --local-dir weights/MoBack-Turbo
hf download Qwen/Qwen3-VL-8B-Instruct --local-dir weights/Qwen3-VL-8B-Instruct
hf download Wan-AI/Wan2.2-T2V-A14B \
  --include "high_noise_model/*" "low_noise_model/*" "Wan2.1_VAE.pth" \
  --local-dir weights/Wan2.2-T2V-A14B

# Option 2: ModelScope
modelscope download --model lalaalla/MoBack-Turbo --include "stage1_t2v/*" --local_dir weights/MoBack-Turbo
modelscope download --model Qwen/Qwen3-VL-8B-Instruct --local_dir weights/Qwen3-VL-8B-Instruct
modelscope download --model Wan-AI/Wan2.2-T2V-A14B \
  --include "high_noise_model/*" "low_noise_model/*" "Wan2.1_VAE.pth" \
  --local_dir weights/Wan2.2-T2V-A14B
```

After downloading, re-verify completeness:

```bash
.venv/bin/python scripts/check_env.py --weights weights
```

---

## 4. Select Memory Flags Automatically by GPU VRAM

Always pass `PYTORCH_ALLOC_CONF=expandable_segments:True` when VRAM is below 48 GB.

| Single-GPU VRAM | Recommended CLI Flags | Notes |
| :--- | :--- | :--- |
| `>= 80 GB` (e.g., H100/H200/RTX PRO 6000) | *(none — resident)* | Fastest end-to-end execution |
| `48–79 GB` (e.g., A6000/L40S/RTX 6000 Ada) | `--offload-dit` | Double-buffered async block streaming |
| `24–47 GB` (e.g., RTX 4090/5090/3090/A10G) | `--low-vram` | Offloads Qwen decoder layers + DiT blocks |
| `< 24 GB` | `--low-vram --offload-vae-cache` | Minimal peak VRAM; also offloads VAE temporal cache |

---

## 5. Run Verification Smoke Test

### MoBack-Turbo Background Replacement (`infer.py`)

Create a test manifest (e.g., `tmp/smoke_job.jsonl`) pointing to a real input video (use `num_frames: 9` for a quick smoke check, or `49` for standard clips):

```jsonl
{"id": "smoke_a", "task": "A", "source_video": "/abs/path/to/input.mp4", "prompt": "Replace the background with a sunlit garden.", "num_frames": 49, "seed": 42}
```

Run inference (append the VRAM flags from Section 4):

```bash
CUDA_VISIBLE_DEVICES=0 .venv/bin/python infer.py \
  --model weights/MoBack-Turbo \
  --lora weights/MoBack-Turbo/adapters \
  --qwen weights/Qwen3-VL-8B-Instruct \
  --vae weights/Wan2.1_VAE.pth \
  --manifest tmp/smoke_job.jsonl \
  --output results/smoke
```

### Stage-1 Text-to-Video (`infer_t2v.py`)

```bash
CUDA_VISIBLE_DEVICES=0 .venv/bin/python infer_t2v.py \
  --wan weights/Wan2.2-T2V-A14B \
  --conditioner weights/MoBack-Turbo/stage1_t2v \
  --qwen weights/Qwen3-VL-8B-Instruct \
  --prompt "A cute corgi running along a sunlit sandy beach as gentle ocean waves roll onto the shore." \
  --id smoke_t2v --height 512 --width 512 --num-frames 49 --seed 2027 \
  --output results/smoke_t2v
```

### ComfyUI Integration (If Requested)

ComfyUI nodes live in the dedicated standalone repository **[ShaoDingBao/ComfyUI-MoBack](https://github.com/ShaoDingBao/ComfyUI-MoBack)**:

```bash
cd /path/to/ComfyUI/custom_nodes
git clone https://github.com/ShaoDingBao/ComfyUI-MoBack.git
pip install -r ComfyUI-MoBack/requirements.txt
```

See [ComfyUI-MoBack](https://github.com/ShaoDingBao/ComfyUI-MoBack#readme) for single-file BF16/FP8 weight placement and Task A/B/C workflow files.

---

## 6. Common Pitfalls & Rules for Agents

1. **Never overwrite existing outputs:** Both `infer.py` and `infer_t2v.py` refuse to run if `<output>/<id>.mp4` already exists. Use a fresh `--output` directory or unique `id` on reruns.
2. **Frame count & dimensions:** `num_frames` must satisfy `4k + 1` (e.g., `9`, `25`, `49`, `81`). In `infer_t2v.py` (or `resolution_mode="fixed"` in `infer.py`), `height` and `width` must be multiples of `16`.
3. **Task B / C references:** `reference_images` must contain `1–3` images whose dimensions match the source video's native resolution, and each zero-based index in `anchor_frame_indices` must land on a sampled frame.
4. **First-run Triton JIT warmup:** The first inference at a new `(T, H, W)` shape compiles custom Triton kernels once and caches them in `~/.triton/cache`; allow extra warmup time on the first run.
5. **Never commit weights, outputs, or secrets:** Keep `weights/`, `results/`, `tmp/`, `.venv/`, and any `GEMINI_API_KEY` out of Git.
