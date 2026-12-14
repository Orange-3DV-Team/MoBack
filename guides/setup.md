# MoBack-Turbo setup

[Home](../README.md) · [中文](setup.zh-CN.md) · [ComfyUI](#comfyui) · [Python](#setup--weights) · [Run an example](#inference) · [GPU memory](#lower-gpu-memory-use) · [Stage-1 T2V](#stage1)

## Choose a workflow

Start with a video and a text instruction. Add a reference if you already have the setting or lighting in mind.

| Guidance | What to provide | ComfyUI workflow |
| :--- | :--- | :--- |
| **A · Text** | Describe the new scene and how its light falls on the subject. | [Text prompt](https://github.com/ShaoDingBao/ComfyUI-MoBack/blob/main/example_workflows/task_a_text_edit.json) |
| **B · Background** | Add 1–3 images of the setting you want to use. | [Background image](https://github.com/ShaoDingBao/ComfyUI-MoBack/blob/main/example_workflows/task_b_bg_reference.json) |
| **C · Keyframes** | Edit 1–3 full frames, including the subject, to guide the rest of the shot. | [Edited keyframes](https://github.com/ShaoDingBao/ComfyUI-MoBack/blob/main/example_workflows/task_c_keyframe_propagation.json) |

For B and C, match the source resolution and assign each image a distinct, zero-based **source frame number**. Each frame must be in the sampled clip.

## ComfyUI

In ComfyUI-Manager, search for `comfyui-moback`. Click the version number on the card and select **1.0.1 or newer**. If the card still shows 1.0.0, choose **Latest (1.0.1)** in the menu. Click **Install** in that menu and restart ComfyUI.

To install [ComfyUI-MoBack](https://github.com/ShaoDingBao/ComfyUI-MoBack#installation) manually, run the following commands in the ComfyUI directory with ComfyUI’s Python environment active.

```bash
git clone https://github.com/ShaoDingBao/ComfyUI-MoBack.git custom_nodes/ComfyUI-MoBack
python -m pip install -r custom_nodes/ComfyUI-MoBack/requirements.txt
```

1. Download the [single-file checkpoints](https://huggingface.co/ShaoDingBao/MoBack-Turbo/tree/main/comfyui) for **both** high- and low-noise experts in one precision (scaled FP8 or BF16). For the workflows above, put both files directly in `ComfyUI/models/moback/MoBack-Turbo/` alongside `query_ema.safetensors` and `query_contract.json`.
2. Place Qwen3-VL and the Wan VAE as shown in the [model placement guide](https://github.com/ShaoDingBao/ComfyUI-MoBack#model-weights).
3. Restart ComfyUI, drag in a workflow JSON from the table above, and select your video and any references. Start with **A** to try a text prompt.

---

## Setup & Weights

The Python walkthrough uses a **24 GB GPU** with CPU offloading. For a different setup, see the [GPU memory guide](#lower-gpu-memory-use).

<a id="one-sentence-ai-agent-setup"></a>

<details>
<summary>Set up with an AI coding agent</summary>

Give your coding agent this prompt to run the bundled example with [AGENTS.md](../AGENTS.md) and the [environment checker](../scripts/check_env.py).

```text
Clone https://github.com/Orange-3DV-Team/MoBack or use this checkout. Follow AGENTS.md for MoBack-Turbo background replacement. Check the GPU, disk and download mirrors, install the matching dependencies, download only the required weights, and run examples/demo.jsonl with the recommended memory flags.
```

</details>

<a id="installation"></a>

### Manual Installation

Use **Python 3.10+** and a BF16-capable NVIDIA GPU on Linux or Windows. The Bash example uses CUDA 12.8. Choose the PyTorch build that matches your driver. On Windows, activate the environment with `.venv\Scripts\Activate.ps1` in PowerShell.

```bash
git clone --depth 1 https://github.com/Orange-3DV-Team/MoBack.git
cd MoBack
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install torch torchvision --index-url https://download.pytorch.org/whl/cu128
python -m pip install -r requirements.txt
python infer.py --help
python scripts/check_env.py --weights weights
```

### Model Weights

For **[text-to-video](#stage1)** only, skip the downloads below and use the [Stage-1 commands](../AGENTS.md#3b-stage-1-aligned-t2v-weights-lightweight-845-mb-conditioner--native-wan22). Allow about **140 GB** for the conditioner, Qwen3-VL and both native Wan2.2 experts including the VAE.

For **background replacement**, choose one provider below. Allow about **90 GB** for the sharded MoBack-Turbo model (~65 GB), Qwen3-VL and the VAE. The filters skip the additional ComfyUI checkpoints and the Stage-1 model.

```bash
# Option 1: Hugging Face (for HF-Mirror, first run export HF_ENDPOINT=https://hf-mirror.com)
python -m pip install "huggingface_hub>=0.34"
python - <<'PYTHON'
from huggingface_hub import snapshot_download, hf_hub_download
snapshot_download("ShaoDingBao/MoBack-Turbo", local_dir="weights/MoBack-Turbo",
    allow_patterns=["high_noise_model/*", "low_noise_model/*", "adapters/*",
                    "query_contract.json", "query_ema.safetensors"])
snapshot_download("Qwen/Qwen3-VL-8B-Instruct", local_dir="weights/Qwen3-VL-8B-Instruct")
hf_hub_download("Wan-AI/Wan2.2-T2V-A14B", "Wan2.1_VAE.pth", local_dir="weights")
PYTHON
```

<details>
<summary>Download from ModelScope instead</summary>

```bash
python -m pip install "modelscope>=1.40.3"
modelscope download lalaalla/MoBack-Turbo --include "high_noise_model/*" "low_noise_model/*" "adapters/*" "query_contract.json" "query_ema.safetensors" --local-dir weights/MoBack-Turbo
modelscope download Qwen/Qwen3-VL-8B-Instruct --local-dir weights/Qwen3-VL-8B-Instruct
modelscope download Wan-AI/Wan2.2-T2V-A14B Wan2.1_VAE.pth --local-dir weights
```

</details>

After downloading, run `python scripts/check_env.py --weights weights` and look for `MoBack-Turbo Ready: True` for background replacement or `Stage-1 T2V Ready : True` for text-to-video.

<details>
<summary>All weight files and download links</summary>

| CLI&nbsp;Flag | Component | Hugging&nbsp;Face | ModelScope | Contents |
| :--- | :--- | :---: | :---: | :--- |
| `--model` | **MoBack-Turbo bundle** | [Download](https://huggingface.co/ShaoDingBao/MoBack-Turbo) | [Download](https://www.modelscope.cn/models/lalaalla/MoBack-Turbo) | `high_noise_model/`, `low_noise_model/`, `query_contract.json`, `query_ema.safetensors` |
| `Single-File` | **Pre-merged BF16 / Scaled-FP8** | [Download](https://huggingface.co/ShaoDingBao/MoBack-Turbo/tree/main/comfyui) | [Download](https://www.modelscope.cn/models/lalaalla/MoBack-Turbo/files) | `comfyui/moback_turbo_{high,low}_{fp8_e4m3fn_scaled,bf16}.safetensors` |
| `--lora` | **Paired Turbo LoRAs** | [Download](https://huggingface.co/ShaoDingBao/MoBack-Turbo/tree/main/adapters) | [Download](https://www.modelscope.cn/models/lalaalla/MoBack-Turbo/files) | `adapters/high_noise_model.safetensors`, `adapters/low_noise_model.safetensors` |
| `--conditioner` | **Stage-1 KD T2V conditioner** | [Download](https://huggingface.co/ShaoDingBao/MoBack-Turbo/tree/main/stage1_t2v) | [Download](https://www.modelscope.cn/models/lalaalla/MoBack-Turbo/files) | `stage1_t2v/query_conditioner.safetensors` (845 MB) and `stage1_t2v/query_contract.json` |
| `--qwen` | **Qwen3-VL-8B-Instruct** | [Download](https://huggingface.co/Qwen/Qwen3-VL-8B-Instruct) | [Download](https://www.modelscope.cn/models/Qwen/Qwen3-VL-8B-Instruct) | Full local checkpoint directory |
| `--vae`&nbsp;/&nbsp;`--wan` | **Wan2.2-T2V-A14B & VAE** | [Download](https://huggingface.co/Wan-AI/Wan2.2-T2V-A14B) | [Download](https://www.modelscope.cn/models/Wan-AI/Wan2.2-T2V-A14B) | `Wan2.1_VAE.pth`, plus `high_noise_model/` & `low_noise_model/` for T2V |

</details>

<details>
<summary><b>Expected directory layout &amp; precision protocol</b></summary>

```text
weights/
├── MoBack-Turbo/                 # --model (adapters/ -> --lora, stage1_t2v/ -> --conditioner)
├── Qwen3-VL-8B-Instruct/         # --qwen
├── Wan2.2-T2V-A14B/              # --wan (for infer_t2v.py)
└── Wan2.1_VAE.pth                # --vae
```

- Paired DiT LoRAs merge in **FP32** (`strength = 1.0`). Experts run in **BF16** while initial noise and flow updates stay in **FP32**.
- MoBack-Turbo samples deterministically in **4 steps** (`LightX2VFourStep`, `shift = 5`, `guidance = 1`, `2 + 2` high/low-noise steps).

</details>

---

## Inference

### 1. Background Replacement — `infer.py`

Turn the green screen behind [the dancer](../examples/media/silk.mp4) into a solar eclipse. Run this [49-frame example](../examples/demo.jsonl) from the repository root.

```bash
PYTORCH_ALLOC_CONF=expandable_segments:True python infer.py \
  --model weights/MoBack-Turbo --lora weights/MoBack-Turbo/adapters \
  --qwen weights/Qwen3-VL-8B-Instruct --vae weights/Wan2.1_VAE.pth \
  --manifest examples/demo.jsonl --output results/demo --low-vram
```

Open **`results/demo/eclipse.mp4`** to see the result. The first run may take longer while Triton compiles kernels.

- To render all [three bundled edits](../examples/showcase.jsonl), change the last line to `--manifest examples/showcase.jsonl --output results/showcase --low-vram`. Use a fresh output directory each time.
- To use your own footage, copy one of the [A/B/C templates](../examples/jobs.jsonl) into a new JSONL file, update the paths and prompt, and pass the file to `--manifest`.

<details>
<summary>Task A, B and C examples</summary>

```jsonl
{"id": "task_a", "task": "A", "source_video": "/path/to/source.mp4", "prompt": "Replace the background with a sunlit garden.", "num_frames": 49}
{"id": "task_b", "task": "B", "source_video": "/path/to/source.mp4", "prompt": "Replace the background using Picture 1. Preserve the subject and motion.", "reference_images": ["/path/to/background.png"], "anchor_frame_indices": [0], "num_frames": 49}
{"id": "task_c", "task": "C", "source_video": "/path/to/source.mp4", "prompt": "Propagate the edit from Picture 1 at frame 24, preserving motion.", "reference_images": ["/path/to/edited_frame.png"], "anchor_frame_indices": [24], "num_frames": 49}
```

</details>

<details>
<summary><b>Manifest schema &amp; Task C multi-turn keyframe helper (<code>edit_keyframes.py</code>)</b></summary>

- **Manifest fields:** `id`, `task` (`"A"`/`"B"`/`"C"`), `source_video`, `prompt`, `reference_images` (`1–3` images matching source dimensions for B/C), `anchor_frame_indices` (`1–3` distinct, zero-based source frame numbers in the sampled clip), `clip_start_frame` (`0`), `num_frames` (`49`, must be `4k + 1`), `frame_stride` (`1`), `seed` (`42`), `resolution_mode` (`"original"`, `"max_side"` + `resolution_max_side`, or `"fixed"` + `height`/`width` divisible by `16`). Existing `<output>/<id>.mp4` files are never overwritten.
- **Task C Keyframe Editing:** Inspired by [AVE](https://github.com/wangf3014/AVE), [`edit_keyframes.py`](../edit_keyframes.py) edits anchor keyframes sequentially inside a shot-local Gemini-compatible conversation (`x-goog-api-key`) for cross-frame consistency and writes `task_c.jsonl`. Set the video path in [the example configuration](../examples/keyframes.json) before running the helper.

```bash
export GEMINI_BASE_URL='https://YOUR-API-HOST/v1beta' GEMINI_MODEL='YOUR-IMAGE-EDITING-MODEL'
read -rsp 'Gemini API key: ' GEMINI_API_KEY && export GEMINI_API_KEY
python edit_keyframes.py --config examples/keyframes.json --output results/keyframes
```

</details>

<a id="stage1"></a>

### 2. Stage-1 Text-to-Video — `infer_t2v.py`

Use the [Stage-1 downloads](../AGENTS.md#3b-stage-1-aligned-t2v-weights-lightweight-845-mb-conditioner--native-wan22) for text-to-video generation with the **Stage-1 KD conditioner** (VBench **82.61**) and native `Wan2.2-T2V-A14B`. The conditioner replaces `umT5`.

```bash
PYTORCH_ALLOC_CONF=expandable_segments:True python infer_t2v.py \
  --wan weights/Wan2.2-T2V-A14B --conditioner weights/MoBack-Turbo/stage1_t2v \
  --qwen weights/Qwen3-VL-8B-Instruct \
  --prompt "A cute corgi running along a sunlit sandy beach as gentle ocean waves roll onto the shore." \
  --id corgi --height 512 --width 512 --num-frames 49 --seed 2027 \
  --output results/t2v --low-vram
```

The VBench defaults are `--sampler unipc --steps 20 --shift 12.0 --guidance-scale 5.0 --boundary 0.875`. You can also use `--manifest examples/t2v.jsonl`, `--sampler euler`, or a 4-step Wan2.2-Lightning `--lora`.

<a id="lower-gpu-memory-use"></a>

### 3. Memory Optimization

For both `infer.py` and `infer_t2v.py`, choose a row based on the memory of one GPU. Below 48 GB, also set `PYTORCH_ALLOC_CONF=expandable_segments:True` as in the [example](#inference).

| CLI Flags | Active GPU Footprint | Recommended GPU |
| :--- | :--- | :--- |
| Default | Resident `Qwen3-VL`, then one resident DiT expert | `>= 80 GB` — H100 / H200 / RTX PRO 6000 |
| `--offload-dit` | Resident `Qwen3-VL`, then double-buffered **1 DiT block** at a time | `48–79 GB` — A6000 / L40S |
| `--low-vram` | **1 Qwen decoder layer** + **1 DiT block** at a time | `24–47 GB` — RTX 4090 / 5090 / 3090 |
| `--low-vram --offload-vae-cache` | Above + CPU VAE temporal cache offload | `< 24 GB` |
