<p align="center">
  <a href="https://orange-3dv-team.github.io/MoBack/?lang=zh"><img src="assets/MoBack-horizontal.webp" width="240" alt="MoBack"></a>
</p>

<h3 align="center">MoBack: End-to-End Video Background Replacement with Versatile Guidance</h3>

<p align="center">
  <a href="https://orange-3dv-team.github.io/MoBack/?lang=zh"><img src="assets/badges/project.svg" alt="项目主页"></a>
  <a href="https://arxiv.org/abs/2612.03507"><img src="assets/badges/arxiv.svg" alt="arXiv 2612.03507"></a>
  <a href="https://huggingface.co/ShaoDingBao/MoBack-Turbo"><img src="assets/badges/huggingface.svg" alt="Hugging Face Models"></a>
  <a href="https://www.modelscope.cn/models/lalaalla/MoBack-Turbo"><img src="assets/badges/modelscope.svg" alt="ModelScope Models"></a>
  <a href="https://github.com/ShaoDingBao/ComfyUI-MoBack"><img src="assets/badges/comfyui.svg" alt="ComfyUI v1.0.1"></a>
</p>

<p align="center">
  MoBack-Turbo 无需手绘蒙版，只需 <strong>4 步</strong>即可完成视频换景与主体重打光。
</p>

<p align="center">
  <strong><a href="https://orange-3dv-team.github.io/MoBack/?lang=zh">互动对比</a></strong> ·
  <a href="#quickstart">快速上手</a> ·
  <a href="README.md">English</a>
</p>

<p align="center">
  <a href="https://orange-3dv-team.github.io/MoBack/?lang=zh"><img src="assets/moback-preview.webp" alt="四组 MoBack-Turbo 原片与换景结果同步对照，点击进入项目页逐帧查看" width="100%"></a>
</p>

## 最新动态

- **2026-12-28** — Python 命令行新增[长镜头换景（实验性）](#long-video)。
- **2026-12-10** — 新增 Windows 支持并发布 [ComfyUI-MoBack](https://github.com/ShaoDingBao/ComfyUI-MoBack) 插件，同步上线开箱即用的工作流与 [ModelScope](https://www.modelscope.cn/models/lalaalla/MoBack-Turbo) / [Hugging Face](https://huggingface.co/ShaoDingBao/MoBack-Turbo) 权重。
- **2026-12-02** — 发布技术报告：[MoBack: End-to-End Video Background Replacement with Versatile Guidance](https://arxiv.org/abs/2612.03507)。
- **2026-12-01** — 开源 4 步模型 **MoBack-Turbo**、[互动项目页](https://orange-3dv-team.github.io/MoBack/?lang=zh)、[Stage-1 文生视频条件器](guides/setup.md#stage1)与 [AI 编程助手自动配置](AGENTS.md)。

## 三种方式，控制同一镜头

无论是绿幕素材还是实拍镜头，直接输入即可。MoBack 在生成新场景的同时自然重塑主体光影，保留人物特征、画面细节与运动轨迹，全程无需手绘蒙版。

| 引导方式 | 提供内容 | 适用场景 |
| :--- | :--- | :--- |
| **文字描述** | 用几句话描述新场景、氛围与光线方向。 | 快速探索创意与重打光效果（[查看示例](https://orange-3dv-team.github.io/MoBack/?lang=zh#gallery)） |
| **背景参考图** | 提供 1–3 张目标场景照片，将主体自然融入其中。 | 精准还原实景场地或指定背景 |
| **编辑关键帧** | 编辑镜头中的 1–3 帧画面，让整段视频延续同一风格。 | 精细美术把控与跨帧视觉一致 |

## 工作原理

MoBack 将视觉语言模型与视频扩散主干统一到同一框架中，让单一模型即可理解文字指令、背景参考图与编辑关键帧，并在一次生成中同步完成新场景合成与前景重打光。在此基础上，**MoBack-Turbo** 将推理蒸馏至 4 步，大幅提升本地生成速度。

<p align="center">
  <a href="https://orange-3dv-team.github.io/MoBack/?lang=zh#method"><img src="assets/moback_method.webp" alt="MoBack 整体架构图" width="100%"></a>
</p>

<a id="quickstart"></a>

## 开始使用

推理代码已开源，预训练权重可在 ModelScope 和 Hugging Face 下载。

支持 Linux 和 Windows，需要一张支持 BF16 的 NVIDIA 显卡。[查看显存配置](guides/setup.md#lower-gpu-memory-use)

### ComfyUI

在 ComfyUI-Manager 中搜索 [ComfyUI-MoBack](https://github.com/ShaoDingBao/ComfyUI-MoBack#installation)，选择 **1.0.1 或更高版本**。若卡片显示 1.0.0，点击版本号，选择 **Latest (1.0.1)** 后安装。

<details>
<summary>从 GitHub 手动安装</summary>

使用 ComfyUI 的 Python 环境，在 ComfyUI 根目录执行以下命令。已通过 Manager 安装的用户可以跳过。

```bash
git clone https://github.com/ShaoDingBao/ComfyUI-MoBack.git custom_nodes/ComfyUI-MoBack
python -m pip install -r custom_nodes/ComfyUI-MoBack/requirements.txt
```

</details>

权重放置见 [ComfyUI 指南](guides/setup.zh-CN.md#comfyui)。重启 ComfyUI 后加载工作流（[文字引导](https://github.com/ShaoDingBao/ComfyUI-MoBack/blob/main/example_workflows/task_a_text_edit.json) · [背景参考](https://github.com/ShaoDingBao/ComfyUI-MoBack/blob/main/example_workflows/task_b_bg_reference.json) · [关键帧传播](https://github.com/ShaoDingBao/ComfyUI-MoBack/blob/main/example_workflows/task_c_keyframe_propagation.json)）。

<a id="python"></a>
<a id="demo"></a>

### Python 与 AI 编程助手

- **分步部署指南** — 查看 [Python 安装指南](guides/setup.zh-CN.md#python)，配置环境并下载权重。
- **运行示例** — 环境和权重准备好后，[用内置舞者视频试做一次换景](guides/setup.zh-CN.md#demo)。
- **演示案例** — [复现开头动图中的四个镜头](examples/screening.md)。
- **AI 编程助手自动配置** — 将 [`AGENTS.md`](AGENTS.md) 交给编程助手，自动检测硬件与下载源、下载所需权重并跑通示例。

<a id="long-video"></a>

### 长镜头换景（实验性）

在 `infer.py` 命令中加上 `--long-video`，即可使用现有 MoBack-Turbo 权重处理连续长镜头。首段可用文字、背景图或编辑关键帧引导，后续由 Task C 自动续接。每段 49 帧，相邻两段重叠 9 帧。

将下面一行保存为 `shot.jsonl`，把 `shot.mp4` 换成原片路径。省略 `num_frames` 会处理到片尾，也可以用它指定整段视频的采样总帧数。

```jsonl
{"id":"garden","task":"A","source_video":"shot.mp4","prompt":"Replace the background with a sunlit garden. Preserve the person's movements.","resolution_mode":"max_side","resolution_max_side":640}
```

```bash
PYTORCH_ALLOC_CONF=expandable_segments:True python infer.py --long-video \
  --model weights/MoBack-Turbo --lora weights/MoBack-Turbo/adapters \
  --qwen weights/Qwen3-VL-8B-Instruct --vae weights/Wan2.1_VAE.pth \
  --manifest shot.jsonl --output results/long --low-vram --offload-vae-cache
```

**目前的局限**

- 每条任务请使用恒定帧率的单镜头素材，有切镜时请分开处理。Task B/C 的参考图锚点须落在前 49 个采样帧内。
- 长镜头会同时加载高噪声和低噪声模型，可能需要更多系统内存。输出为无声 MP4，请选择支持硬链接的输出目录。
- 快速动作、大幅运镜或动态背景可能出现拖影、轮廓变软、运动折返或明显接缝，建议通看成片后再使用。

## 论文引用

如果 MoBack 对你的研究或项目有所帮助，欢迎引用我们的论文：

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

## 致谢与许可

MoBack 的实现得益于以下优秀开源项目的支持与启发：

- **[Wan](https://github.com/Wan-Video/Wan2.1)** & **[VideoX-Fun](https://github.com/aigc-apps/VideoX-Fun)** — 视频生成主干模型与 VAE
- **[LightX2V](https://github.com/ModelTC/LightX2V)** — 四步蒸馏框架
- **[FastVideo](https://github.com/hao-ai-lab/FastVideo)** — 块稀疏注意力算子，改编自 [`10bdf5e`](https://github.com/hao-ai-lab/FastVideo/commit/10bdf5e076b8b2a0152a365bd0f0ebb4c7230a04) · [`LICENSE`](ops/fastvideo/LICENSE)
- **[FlowPortal](https://github.com/gaowenshuo/FlowPortalRelease)** — MoBack-100K 合成训练数据对构建
- **[AVE](https://github.com/wangf3014/AVE)**（[arXiv:2610.11037](https://arxiv.org/abs/2610.11037)）— 启发 [`edit_keyframes.py`](edit_keyframes.py) 的多轮关键帧编辑思路

预训练模型权重遵循各自对应的开源协议。本仓库代码基于 **[Apache License 2.0](LICENSE)** 开源。
