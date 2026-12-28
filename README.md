<p align="center">
  <a href="https://orange-3dv-team.github.io/MoBack/"><img src="assets/MoBack-horizontal.webp" width="240" alt="MoBack"></a>
</p>

<h3 align="center">MoBack: End-to-End Video Background Replacement with Versatile Guidance</h3>

<p align="center">
  <a href="https://orange-3dv-team.github.io/MoBack/"><img src="assets/badges/project.svg" alt="Project Page"></a>
  <a href="https://arxiv.org/abs/2612.03507"><img src="assets/badges/arxiv.svg" alt="arXiv 2612.03507"></a>
  <a href="https://huggingface.co/ShaoDingBao/MoBack-Turbo"><img src="assets/badges/huggingface.svg" alt="Hugging Face Models"></a>
  <a href="https://www.modelscope.cn/models/lalaalla/MoBack-Turbo"><img src="assets/badges/modelscope.svg" alt="ModelScope Models"></a>
  <a href="https://github.com/ShaoDingBao/ComfyUI-MoBack"><img src="assets/badges/comfyui.svg" alt="ComfyUI v1.0.1"></a>
</p>

<p align="center">
  MoBack-Turbo replaces video backgrounds and relights subjects in <strong>4 steps</strong> without masks.
</p>

<p align="center">
  <strong><a href="https://orange-3dv-team.github.io/MoBack/">Interactive Demo</a></strong> ·
  <a href="#get-started">Quickstart</a> ·
  <a href="README.zh-CN.md">中文</a>
</p>

<p align="center">
  <a href="https://orange-3dv-team.github.io/MoBack/"><img src="assets/moback-preview.webp" alt="Four synchronized before-and-after edits with MoBack-Turbo" width="100%"></a>
</p>

## News

- **2026-12-28** — Added [experimental long-shot background replacement](#long-video) to the Python CLI.
- **2026-12-10** — Added Windows support and the [ComfyUI-MoBack](https://github.com/ShaoDingBao/ComfyUI-MoBack) plugin, with ready-to-use workflows and checkpoints on [Hugging Face](https://huggingface.co/ShaoDingBao/MoBack-Turbo) & [ModelScope](https://www.modelscope.cn/models/lalaalla/MoBack-Turbo).
- **2026-12-02** — Published the technical report: [MoBack: End-to-End Video Background Replacement with Versatile Guidance](https://arxiv.org/abs/2612.03507).
- **2026-12-01** — Open-sourced 4-step **MoBack-Turbo**, [interactive demos](https://orange-3dv-team.github.io/MoBack/), the [Stage-1 text-to-video conditioner](guides/setup.md#stage1), and [AI coding agent setup](AGENTS.md).

## Direct a scene, your way

Drop in any video — green screen or real-world footage. MoBack synthesizes the new environment and relights the subject together, keeping identity, fine detail, and motion intact without manual masking.

| Guidance | What you provide | Best for |
| :--- | :--- | :--- |
| **Text** | A short description of the new scene, mood, and light. | Fast creative exploration and relighting ([examples](https://orange-3dv-team.github.io/MoBack/#gallery)) |
| **Background photo** | 1–3 photos of the location you want to place the subject in. | Matching a real venue or custom backdrop |
| **Edited keyframes** | 1–3 edited frames from your clip to steer the rest of the shot. | Frame-accurate art direction and continuity |

<a id="overview"></a>

## How MoBack works

MoBack pairs a vision-language model with a video diffusion backbone so one unified model understands text instructions, background photos, and edited keyframes — generating the new background and harmonizing foreground lighting in a single pass. **MoBack-Turbo** distills the pipeline into 4 steps for fast local inference.

<p align="center">
  <a href="https://orange-3dv-team.github.io/MoBack/#method"><img src="assets/moback_method.webp" alt="MoBack architecture overview" width="100%"></a>
</p>

<a id="setup--weights"></a>
<a id="installation"></a>
<a id="inference"></a>

## Get started

The inference code is open source, and the pretrained weights are available on Hugging Face and ModelScope.

Runs locally on Linux and Windows with one BF16-capable NVIDIA GPU. [GPU memory settings](guides/setup.md#lower-gpu-memory-use)

### ComfyUI

In ComfyUI-Manager, search for [ComfyUI-MoBack](https://github.com/ShaoDingBao/ComfyUI-MoBack#installation) and select **1.0.1 or newer**. If the card shows 1.0.0, click the version number and choose **Latest (1.0.1)** before installing.

<details>
<summary>Manual installation from GitHub</summary>

Skip this step if you used Manager. Run these commands from the ComfyUI directory with its Python environment active.

```bash
git clone https://github.com/ShaoDingBao/ComfyUI-MoBack.git custom_nodes/ComfyUI-MoBack
python -m pip install -r custom_nodes/ComfyUI-MoBack/requirements.txt
```

</details>

Follow the [model placement guide](guides/setup.md#comfyui). Restart ComfyUI and load a workflow ([Text](https://github.com/ShaoDingBao/ComfyUI-MoBack/blob/main/example_workflows/task_a_text_edit.json) · [Background](https://github.com/ShaoDingBao/ComfyUI-MoBack/blob/main/example_workflows/task_b_bg_reference.json) · [Keyframes](https://github.com/ShaoDingBao/ComfyUI-MoBack/blob/main/example_workflows/task_c_keyframe_propagation.json)).

### Python & AI Agent

- **Step-by-Step Guide** — Follow the [Python setup guide](guides/setup.md#setup--weights) for installation and weight downloads.
- **First example** — [Run the bundled dancer clip](guides/setup.md#inference) after installing the model.
- **Demo shots** — [Reproduce the four shots shown above](examples/screening.md).
- **AI Coding Agent** — Point your coding agent to [`AGENTS.md`](AGENTS.md) to inspect your environment, download weights, and render the sample clip automatically.

<a id="long-video"></a>

### Long-shot background replacement (experimental)

Add `--long-video` to `infer.py` to edit a continuous shot with the existing MoBack-Turbo weights. Start with text, a background photo or edited keyframes. MoBack uses Task C to carry the edit across 49-frame windows with 9 frames of overlap.

Save this line as `shot.jsonl` and replace `shot.mp4` with your video path. Omit `num_frames` to process the whole shot or set it to the total number of sampled frames you want.

```jsonl
{"id":"garden","task":"A","source_video":"shot.mp4","prompt":"Replace the background with a sunlit garden. Preserve the person's movements.","resolution_mode":"max_side","resolution_max_side":640}
```

```bash
PYTORCH_ALLOC_CONF=expandable_segments:True python infer.py --long-video \
  --model weights/MoBack-Turbo --lora weights/MoBack-Turbo/adapters \
  --qwen weights/Qwen3-VL-8B-Instruct --vae weights/Wan2.1_VAE.pth \
  --manifest shot.jsonl --output results/long --low-vram --offload-vae-cache
```

**Current limitations**

- Use one constant-frame-rate shot per job. Split at cuts. For Tasks B/C, anchor all references within the first 49 sampled frames.
- Long shots keep both diffusion experts loaded and may need more system RAM. The output is a silent MP4. Choose a directory that supports hard links.
- Fast motion, camera moves and changing backgrounds can cause ghosting, soft edges, motion reversals or visible joins. Review the full shot before use.

## Citation

If you find MoBack useful in your work, please cite:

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

## Acknowledgements & License

MoBack builds upon and takes inspiration from the following open-source projects:

- **[Wan](https://github.com/Wan-Video/Wan2.1)** & **[VideoX-Fun](https://github.com/aigc-apps/VideoX-Fun)** — Video generation backbone and VAE
- **[LightX2V](https://github.com/ModelTC/LightX2V)** — Four-step distillation framework
- **[FastVideo](https://github.com/hao-ai-lab/FastVideo)** — Block-sparse attention kernels, adapted from [`10bdf5e`](https://github.com/hao-ai-lab/FastVideo/commit/10bdf5e076b8b2a0152a365bd0f0ebb4c7230a04) · [`LICENSE`](ops/fastvideo/LICENSE)
- **[FlowPortal](https://github.com/gaowenshuo/FlowPortalRelease)** — Synthetic training pair construction for MoBack-100K
- **[AVE](https://github.com/wangf3014/AVE)** ([arXiv:2610.11037](https://arxiv.org/abs/2610.11037)) — Multi-turn keyframe editing workflow that inspired [`edit_keyframes.py`](edit_keyframes.py)

Pretrained model weights are subject to their respective licenses. This codebase is released under the **[Apache License 2.0](LICENSE)**.
