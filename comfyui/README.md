# MoBack-Turbo for ComfyUI

> **Tip:** For the lightweight, in-process native ComfyUI plugin (with automatic RAM caching, Windows & Linux pure-PyTorch fallback, single-file BF16/FP8 loader, VHS `IMAGE` + `VIDEO` support, and `MoBack Extract Anchor Frames` for Task C), see the dedicated **[ComfyUI-MoBack](https://github.com/ShaoDingBao/ComfyUI-MoBack)** repository.

Connect **Load Video → MoBack-Turbo Video Edit → Save Video**, then connect **MoBack-Turbo Model Loader** to the edit node. Both video ports use ComfyUI's native `VIDEO` type. The node runs the same four-step BF16/FP8 pipeline as the CLI.

## Install

Use a Linux ComfyUI installation with a CUDA/BF16 GPU and the built-in Load Video and Save Video nodes (tested with ComfyUI 0.23.0).

**Option A — Clone directly into `custom_nodes/` (or install via ComfyUI-Manager):**

```bash
cd /path/to/ComfyUI/custom_nodes
git clone https://github.com/Orange-3DV-Team/MoBack.git
pip install -r MoBack/requirements.txt
```

**Option B — Separate Turbo virtual environment (keeps ComfyUI's Python untouched):**

Install the [Turbo inference environment](../README.md#installation) in a separate environment, link the `comfyui/` folder (or the repository root) into `ComfyUI/custom_nodes/`, and start ComfyUI with `MOBACK_TURBO_PYTHON` pointing to the Turbo Python:

```bash
ln -s /path/to/MoBack/comfyui /path/to/ComfyUI/custom_nodes/MoBack-Turbo
cd /path/to/ComfyUI
MOBACK_TURBO_PYTHON=/path/to/turbo-env/bin/python python main.py
```

The `python` before `main.py` is ComfyUI's Python. If `MOBACK_TURBO_PYTHON` is unset, the node looks for `.venv/bin/python` in the MoBack checkout, then falls back to ComfyUI's Python. Each edit starts a worker on ComfyUI's selected CUDA GPU and loads the weights for that run. ComfyUI can release its managed GPU models before sampling and interrupt an active worker.

Put the following weights in the ComfyUI model directories, or link their existing local paths there. Keep the Turbo adapters inside the bundle.

```text
ComfyUI/models/
├── moback/MoBack-Turbo/
│   ├── high_noise_model/
│   ├── low_noise_model/
│   ├── adapters/{high_noise_model,low_noise_model}.safetensors
│   ├── query_contract.json
│   └── query_ema.safetensors
├── text_encoders/Qwen3-VL-8B-Instruct/
└── vae/Wan2.1_VAE.pth
```

The loader also searches the `moback`, `text_encoders`, and `vae` categories configured through ComfyUI's `extra_model_paths.yaml`. Each Turbo or Qwen model directory must be a direct child of its category folder. Qwen needs the full Transformers model and processor.

## Run a workflow

- **A · Text edit.** Open the [text-edit workflow](example_workflows/text_edit.json), choose the weights and a source video, enter an instruction, and queue it.
- **B · Background reference.** Open the [keyframe workflow](example_workflows/keyframe_edit.json), switch the task to `B`, and load a background reference. Set `anchor_frames` to its zero-based frame index.
- **C · Keyframe propagation.** Use the [keyframe workflow](example_workflows/keyframe_edit.json) with an edited full frame and its source frame index. For multiple references in B or C, connect a batch of up to three images and enter one comma-separated index per image in batch order, e.g. `0,24,48`.

Reference dimensions must match the input video. Frame indices are relative to the connected video, including any upstream trim. Each anchor must land on a sampled frame. Set `num_frames` to 4k+1 and make sure the clip fits. The default uses 49 frames, native resolution and seed 42. For a nine-frame source, use 9. The result is a silent video at the input frame rate divided by `frame_stride`.

Use `memory_mode` to choose `resident`, `offload_dit`, or `low_vram`. The independent `offload_vae_cache` switch can be combined with any mode. Keep Save Video's format and codec on `auto` to reuse the worker's encoded stream. [Memory modes](../README.md#lower-gpu-memory-use)

The model selector and typed connection to the edit node follow the loader/sampler design in Kijai's WanVideoWrapper. The MoBack nodes run independently of that plugin. [Upstream model loader](https://github.com/kijai/ComfyUI-WanVideoWrapper/blob/a7439db30bed0c5b5fa437d77ae8a7bb220dfd00/nodes_model_loading.py#L1070) · [Upstream sampler](https://github.com/kijai/ComfyUI-WanVideoWrapper/blob/a7439db30bed0c5b5fa437d77ae8a7bb220dfd00/nodes_sampler.py#L2703)
