---
license: apache-2.0
pipeline_tag: video-to-video
base_model:
  - Wan-AI/Wan2.2-T2V-A14B
  - Qwen/Qwen3-VL-8B-Instruct
tags:
  - arxiv:2612.03507
  - video-editing
  - background-replacement
  - image-guided-video-editing
  - text-to-video
  - wan
  - wan2.2
  - comfyui
  - moback
  - video-relighting
  - fp8
  - qwen3-vl
  - pytorch
---

<p align="center">
  <a href="https://orange-3dv-team.github.io/MoBack/"><img src="../../assets/MoBack-horizontal.webp" width="280" alt="MoBack"></a>
</p>

<h3 align="center">MoBack: End-to-End Video Background Replacement with Versatile Guidance</h3>

<p align="center">Official weights · <a href="https://github.com/ShaoDingBao">Dingbao Shao</a> · <a href="https://ymxbj.github.io/">Bojun Xiong</a> · <a href="https://orange-3dv-team.github.io/MoBack/#authors">All authors</a></p>

<p align="center">MoBack-Turbo replaces video backgrounds and relights subjects in <strong>4 diffusion steps</strong> without a mask.<br>
The <a href="https://github.com/Orange-3DV-Team/MoBack">inference code</a> is open source. Download the <a href="https://huggingface.co/ShaoDingBao/MoBack-Turbo/tree/main">pretrained weights</a> here.</p>

<p align="center">
  <strong><a href="https://orange-3dv-team.github.io/MoBack/">Interactive demo</a></strong> ·
  <a href="https://orange-3dv-team.github.io/MoBack/start/?mode=python&amp;hub=hf">Quickstart</a> ·
  <a href="https://github.com/Orange-3DV-Team/MoBack">GitHub</a> ·
  <a href="https://github.com/ShaoDingBao/ComfyUI-MoBack">ComfyUI</a> ·
  <a href="https://arxiv.org/abs/2612.03507">Paper</a> ·
  <a href="https://www.modelscope.cn/models/lalaalla/MoBack-Turbo">ModelScope</a>
</p>

<p align="center">
  <a href="https://orange-3dv-team.github.io/MoBack/"><img src="../../assets/moback-preview.webp" width="100%" alt="Four synchronized comparisons of original footage and MoBack-Turbo edits. Open the interactive demo to move the divider."></a>
</p>

<p align="center">
  Four shots guided by text, a background image or an edited keyframe. <a href="https://github.com/Orange-3DV-Team/MoBack/blob/main/examples/jobs.jsonl">See all three job templates.</a>
</p>

## Choose a download

Pick **one row**. The last column includes [Qwen3-VL](https://huggingface.co/Qwen/Qwen3-VL-8B-Instruct) and the required [Wan files](https://huggingface.co/Wan-AI/Wan2.2-T2V-A14B). Sizes are approximate downloads in decimal units.

| Workflow | From this repo | Total |
| :--- | ---: | ---: |
| [ComfyUI](#comfyui) · Scaled FP8 | 34.09 GB | 52.15 GB |
| [ComfyUI](#comfyui) · BF16 | 62.19 GB | 80.25 GB |
| [Python](#python) · Sharded BF16 | 64.65 GB | 82.70 GB |
| [Stage-1](#stage-1) · Text to video | 845 MB | 133.21 GB |

## ComfyUI

In ComfyUI-Manager, search for [ComfyUI-MoBack](https://github.com/ShaoDingBao/ComfyUI-MoBack#installation) and select **1.0.1 or newer**. If the card shows 1.0.0, click the version number and choose **Latest (1.0.1)** before installing.

Choose one precision in the [checkpoint folder](https://huggingface.co/ShaoDingBao/MoBack-Turbo/tree/main/comfyui). Scaled FP8 is the smaller download. Both formats already include the Turbo adapters.

For the example workflows, place these files under `ComfyUI/models/`.

1. Put the high and low experts side by side with [query_ema.safetensors](https://huggingface.co/ShaoDingBao/MoBack-Turbo/blob/main/query_ema.safetensors) and [query_contract.json](https://huggingface.co/ShaoDingBao/MoBack-Turbo/blob/main/query_contract.json) directly in `moback/MoBack-Turbo/`.
2. Put the complete [Qwen3-VL-8B-Instruct](https://huggingface.co/Qwen/Qwen3-VL-8B-Instruct/tree/main) folder in `text_encoders/`.
3. Put [Wan2.1_VAE.pth](https://huggingface.co/Wan-AI/Wan2.2-T2V-A14B/blob/main/Wan2.1_VAE.pth) in `vae/`.

Restart ComfyUI and drag in a workflow. Each takes a source clip and a prompt.

- [A · Text](https://github.com/ShaoDingBao/ComfyUI-MoBack/blob/main/example_workflows/task_a_text_edit.json) — Describe the setting and how the light falls on the subject.
- [B · Background](https://github.com/ShaoDingBao/ComfyUI-MoBack/blob/main/example_workflows/task_b_bg_reference.json) — Add 1–3 images of the location you want.
- [C · Keyframes](https://github.com/ShaoDingBao/ComfyUI-MoBack/blob/main/example_workflows/task_c_keyframe_propagation.json) — Edit 1–3 full frames and carry the changes through the shot.

For B and C, match the source resolution and assign each image a distinct sampled frame. Count frames from zero in the original video.

## Python

Follow the [installation guide](https://github.com/Orange-3DV-Team/MoBack/blob/main/guides/setup.md#installation) for Python 3.10+ and a BF16-capable CUDA GPU. From the MoBack checkout, run these Bash commands to get both sharded experts, their paired adapters, the query files and the upstream dependencies.

```bash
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

Render the bundled 49-frame dancer clip against a solar eclipse. This example uses [layer offloading](https://github.com/Orange-3DV-Team/MoBack/blob/main/guides/setup.md#lower-gpu-memory-use) for a 24 GB GPU.

```bash
PYTORCH_ALLOC_CONF=expandable_segments:True python infer.py \
  --model weights/MoBack-Turbo --lora weights/MoBack-Turbo/adapters \
  --qwen weights/Qwen3-VL-8B-Instruct --vae weights/Wan2.1_VAE.pth \
  --manifest examples/demo.jsonl --output results/demo --low-vram
```

Open `results/demo/eclipse.mp4`. To try your own clip, edit an [A/B/C job template](https://github.com/Orange-3DV-Team/MoBack/blob/main/examples/jobs.jsonl) and choose a fresh output directory.

MoBack-Turbo runs two high-noise steps followed by two low-noise steps on one GPU, with guidance set to 1.

## Stage-1

For **text-to-video generation**, use the [Stage-1 conditioner](https://huggingface.co/ShaoDingBao/MoBack-Turbo/tree/main/stage1_t2v) with the original Wan2.2-T2V-A14B experts. The 845 MB download contains a rank-64 Qwen3-VL LoRA, learned queries and a two-layer connector. The [Stage-1 evaluation](https://github.com/Orange-3DV-Team/MoBack/blob/main/guides/setup.md#stage1) reports a VBench total of **82.61**.

After [installing MoBack](https://github.com/Orange-3DV-Team/MoBack/blob/main/guides/setup.md#installation), run the following from the checkout.

```bash
python -m pip install "huggingface_hub>=0.34"
python - <<'PYTHON'
from huggingface_hub import snapshot_download
snapshot_download("ShaoDingBao/MoBack-Turbo", local_dir="weights/MoBack-Turbo",
    allow_patterns=["stage1_t2v/*"])
snapshot_download("Qwen/Qwen3-VL-8B-Instruct", local_dir="weights/Qwen3-VL-8B-Instruct")
snapshot_download("Wan-AI/Wan2.2-T2V-A14B", local_dir="weights/Wan2.2-T2V-A14B",
    allow_patterns=["high_noise_model/*", "low_noise_model/*", "Wan2.1_VAE.pth"])
PYTHON
PYTORCH_ALLOC_CONF=expandable_segments:True python infer_t2v.py \
  --wan weights/Wan2.2-T2V-A14B --conditioner weights/MoBack-Turbo/stage1_t2v \
  --qwen weights/Qwen3-VL-8B-Instruct --manifest examples/t2v.jsonl \
  --output results/t2v --low-vram
```

## Citation

```bibtex
@article{shao2026moback,
  title         = {MoBack: End-to-End Video Background Replacement with Versatile Guidance},
  author        = {Dingbao Shao and Bojun Xiong and Shuai Huang and Jiawei Lu and Jun Liang and Ying Tai and Yunlong Feng and Zili Yi and Jing Li},
  journal       = {arXiv preprint arXiv:2612.03507},
  year          = {2026},
  eprint        = {2612.03507},
  archivePrefix = {arXiv},
  primaryClass  = {cs.CV},
  url           = {https://arxiv.org/abs/2612.03507}
}
```

## License

MoBack-Turbo is released under [Apache 2.0](https://huggingface.co/ShaoDingBao/MoBack-Turbo/blob/main/licenses/Apache-2.0.txt). It builds on Wan and Qwen3-VL, with Turbo adapters initialized from [Wan2.2-Lightning](https://huggingface.co/lightx2v/Wan2.2-Lightning) Seko V2.0. The [demo footage](https://github.com/Orange-3DV-Team/MoBack/blob/main/examples/screening.md) has separate licensing terms.
