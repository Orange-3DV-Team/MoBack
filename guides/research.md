# MoBack: End-to-End Video Background Replacement with Versatile Guidance

[Home](../README.md) · [Paper](https://arxiv.org/abs/2612.03507) · [Benchmarks](https://orange-3dv-team.github.io/MoBack/#results) · [News](#news) · [BibTeX](#citation)

## Overview

**MoBack** is an end-to-end video background replacement framework that synthesizes dynamic backgrounds and harmonizes foreground lighting while preserving subject identity and motion, without external matting or masks. This repository provides 4-step **MoBack-Turbo** inference and the **Stage-1 MLLM–DiT T2V pipeline**.

<p align="center">
  <img src="../assets/teaser.webp" alt="Text, image and keyframe examples" width="100%">
  <img src="../assets/moback_method.webp" alt="MoBack Architecture" width="100%">
</p>

- **Stage 1 — MLLM–DiT Alignment:** Aligns `Qwen3-VL-8B-Instruct` to `Wan2.2-T2V-A14B` via rank-64 LoRA, learnable queries, a 2-layer MLP connector, and vision-based distillation from `umT5`.
- **Stage 2 — Unified Editing:** Concatenates reference, target, and source latents along the frame axis with frame-aligned 3D RoPE, reference-type embedding $E_r$, and subframe-anchor embedding $E_s$, trained on **MoBack-100K** (`105,191` pairs).
- **MoBack-Turbo:** Applies 4×4×4 segment-aware VSA and phased distribution-matching distillation across high/low-noise experts in `2 + 2` steps.

---

## News

- **2026-12-10** · Added Windows support, the [ComfyUI plugin](https://github.com/ShaoDingBao/ComfyUI-MoBack) and single-file BF16 and scaled FP8 checkpoints on [Hugging Face](https://huggingface.co/ShaoDingBao/MoBack-Turbo/tree/main/comfyui) and [ModelScope](https://www.modelscope.cn/models/lalaalla/MoBack-Turbo/files).
- **2026-12-02** · Published the [technical report](https://arxiv.org/abs/2612.03507).
- **2026-12-01** · Released the 4-step MoBack-Turbo model, [demos](https://orange-3dv-team.github.io/MoBack/), [Stage-1 T2V conditioner](setup.md#stage1) (845 MB, VBench 82.61), fused Triton kernels, [GPU memory offloading](setup.md#lower-gpu-memory-use) and [agent setup](../AGENTS.md).

---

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

### Acknowledgements & License

- **[Wan](https://github.com/Wan-Video/Wan2.1)** & **[VideoX-Fun](https://github.com/aigc-apps/VideoX-Fun)** — Wan DiT backbone and causal 3D VAE
- **[LightX2V](https://github.com/ModelTC/LightX2V)** — Four-step distillation schedule and LoRA conventions
- **[FastVideo](https://github.com/hao-ai-lab/FastVideo)** — Forward Triton block-sparse attention kernels, adapted from [`10bdf5e`](https://github.com/hao-ai-lab/FastVideo/commit/10bdf5e076b8b2a0152a365bd0f0ebb4c7230a04) · [`LICENSE`](../ops/fastvideo/LICENSE)
- **[FlowPortal](https://github.com/gaowenshuo/FlowPortalRelease)** — Residual-corrected flow framework used in synthetic training pair construction for MoBack-100K
- **[AVE](https://github.com/wangf3014/AVE)** · [arXiv:2610.11037](https://arxiv.org/abs/2610.11037) — Multi-turn in-context keyframe editing paradigm that inspired [`edit_keyframes.py`](../edit_keyframes.py)

Pretrained model weights are subject to their respective licenses. This codebase is released under the **[Apache License 2.0](../LICENSE)**.
