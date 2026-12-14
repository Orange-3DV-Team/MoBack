---
base_model:
- Wan-AI/Wan2.2-T2V-A14B
frameworks:
- Pytorch
license: Apache License 2.0
tags:
- video-editing
- background-replacement
- image-guided-video-editing
- text-to-video
- wan2.2
- comfyui
- moback
- video-relighting
- fp8
- qwen3-vl
- video-to-video
tasks:
- text-to-video-synthesis
---

<p align="center">
  <a href="https://orange-3dv-team.github.io/MoBack/?lang=zh"><img src="../../assets/MoBack-horizontal.webp" width="280" alt="MoBack"></a>
</p>

<h3 align="center">MoBack: End-to-End Video Background Replacement with Versatile Guidance</h3>

<p align="center">官方权重 · <a href="https://github.com/ShaoDingBao">Dingbao Shao</a> · <a href="https://ymxbj.github.io/">Bojun Xiong</a> · <a href="https://orange-3dv-team.github.io/MoBack/?lang=zh#authors">全部作者</a></p>

<p align="center">MoBack-Turbo 只需 <strong>4 步扩散</strong>就能替换视频背景，让人物光影随场景变化，无需绘制蒙版。<br>
<a href="https://github.com/Orange-3DV-Team/MoBack">推理代码</a>已开源，<a href="https://www.modelscope.cn/models/lalaalla/MoBack-Turbo/files">预训练权重</a>可直接下载。</p>

<p align="center">
  <strong><a href="https://orange-3dv-team.github.io/MoBack/?lang=zh">互动对比</a></strong> ·
  <a href="https://orange-3dv-team.github.io/MoBack/start/?mode=python&amp;hub=ms&amp;lang=zh">快速上手</a> ·
  <a href="https://github.com/Orange-3DV-Team/MoBack">GitHub</a> ·
  <a href="https://github.com/ShaoDingBao/ComfyUI-MoBack">ComfyUI</a> ·
  <a href="https://arxiv.org/abs/2612.03507">论文</a> ·
  <a href="https://huggingface.co/ShaoDingBao/MoBack-Turbo">Hugging&nbsp;Face</a>
</p>

<p align="center">
  <a href="https://orange-3dv-team.github.io/MoBack/?lang=zh"><img src="../../assets/moback-preview.webp" alt="四组 MoBack-Turbo 原片与换景结果同步对照，点击进入项目页逐帧查看" width="100%"></a>
</p>

<p align="center">
  四个镜头展示文字、背景图和编辑过的关键帧三种引导方式。<a href="https://github.com/Orange-3DV-Team/MoBack/blob/main/examples/jobs.jsonl">查看三种任务模板</a>
</p>

## 按用途选一组权重

以下为估算下载量。总量包含完整的 [Qwen3-VL-8B-Instruct](https://www.modelscope.cn/models/Qwen/Qwen3-VL-8B-Instruct) 和所需的 [Wan2.2-T2V-A14B](https://www.modelscope.cn/models/Wan-AI/Wan2.2-T2V-A14B) 文件。换背景只需从 Wan 下载 `Wan2.1_VAE.pth`，文生视频还需两个原生专家。

| 使用方式 | 本仓库 | 总下载量 |
| --- | ---: | ---: |
| [ComfyUI · 缩放 FP8](https://orange-3dv-team.github.io/MoBack/start/?mode=comfy&hub=ms&lang=zh) | 34.09 GB | 52.15 GB |
| [ComfyUI · BF16](https://orange-3dv-team.github.io/MoBack/start/?mode=comfy&hub=ms&lang=zh&precision=bf16) | 62.19 GB | 80.25 GB |
| [Python · 分片 BF16](https://orange-3dv-team.github.io/MoBack/start/?mode=python&hub=ms&lang=zh) | 64.65 GB | 82.70 GB |
| [Stage-1 · 文生视频](https://github.com/Orange-3DV-Team/MoBack/blob/main/guides/setup.md#stage1) | 845 MB | 133.21 GB |

## ComfyUI 工作流

1. 在 ComfyUI-Manager 中搜索 [ComfyUI-MoBack](https://github.com/ShaoDingBao/ComfyUI-MoBack#installation)，选择 **1.0.1 或更高版本**。若卡片显示 1.0.0，点击版本号，选择 **Latest (1.0.1)** 后安装。首次使用建议选 FP8，下载量更小。
2. 在[模型文件](https://www.modelscope.cn/models/lalaalla/MoBack-Turbo/files)中打开 `comfyui/`，下载同一精度的 `high` 和 `low` 两个文件，以及仓库根目录的 `query_contract.json` 和 `query_ema.safetensors`。将四个文件直接放到 `ComfyUI/models/moback/MoBack-Turbo/`。这对专家已合并 Turbo LoRA。
3. 将 Qwen 完整目录放在 `ComfyUI/models/text_encoders/`，把 VAE 放在 `ComfyUI/models/vae/`。重启 ComfyUI，拖入下方任一工作流，选择原片和模型。

| 工作流 | 如何指定新背景 |
| --- | --- |
| [A · 文字引导](https://github.com/ShaoDingBao/ComfyUI-MoBack/blob/main/example_workflows/task_a_text_edit.json) | 用一句话描述场景、时间和光线。 |
| [B · 背景参考](https://github.com/ShaoDingBao/ComfyUI-MoBack/blob/main/example_workflows/task_b_bg_reference.json) | 在指令之外，提供 1–3 张目标场景照片和对应帧号。 |
| [C · 关键帧传播](https://github.com/ShaoDingBao/ComfyUI-MoBack/blob/main/example_workflows/task_c_keyframe_propagation.json) | 提供 1–3 张已编辑的完整画面和对应帧号，让修改延续到其余帧。 |

## 用 Python 跑通第一个镜头

下面的例子把舞者身后的绿幕换成海上日食。仓库自带原片和 [49 帧任务清单](https://github.com/Orange-3DV-Team/MoBack/blob/main/examples/demo.jsonl)。请准备支持 BF16 的 NVIDIA 显卡、Python 3.10 或更高版本，并为权重预留约 90 GB。

### 安装环境

以下命令使用 Bash，PyTorch 以 CUDA 12.8 为例。根据驱动选择对应版本。

```bash
git clone --depth 1 https://github.com/Orange-3DV-Team/MoBack.git
cd MoBack
python3 -m venv .venv
source .venv/bin/activate
python -m pip install torch torchvision --index-url https://download.pytorch.org/whl/cu128
python -m pip install -r requirements.txt
python -m pip install 'modelscope>=1.40.3'
```

### 按需下载

下面的命令只取视频换背景所需的文件，跳过 ComfyUI 和文生视频权重。

```bash
modelscope download lalaalla/MoBack-Turbo \
  --include "high_noise_model/*" "low_noise_model/*" "adapters/*" \
            "query_contract.json" "query_ema.safetensors" \
  --local-dir weights/MoBack-Turbo
modelscope download Qwen/Qwen3-VL-8B-Instruct --local-dir weights/Qwen3-VL-8B-Instruct
modelscope download Wan-AI/Wan2.2-T2V-A14B Wan2.1_VAE.pth --local-dir weights
```

### 生成视频

以 24 GB 显存为例，其他配置见[显存指南](https://github.com/Orange-3DV-Team/MoBack/blob/main/guides/setup.md#lower-gpu-memory-use)。

```bash
PYTORCH_ALLOC_CONF=expandable_segments:True python infer.py \
  --model weights/MoBack-Turbo --lora weights/MoBack-Turbo/adapters \
  --qwen weights/Qwen3-VL-8B-Instruct --vae weights/Wan2.1_VAE.pth \
  --manifest examples/demo.jsonl --output results/demo --low-vram
```

生成结果保存在 `results/demo/eclipse.mp4`。换用自己的素材时，参考 [A、B、C 任务模板](https://github.com/Orange-3DV-Team/MoBack/blob/main/examples/jobs.jsonl)，修改 `--manifest` 和输出目录。B、C 的参考图尺寸须与原片一致。为每张图指定不同的原片帧号，从 0 开始计数，且该帧必须落在采样序列中。

## Stage-1 文生视频

只用文字生成新视频时，下载视觉蒸馏条件器、完整 Qwen3-VL 和原生 Wan2.2 的两个专家及 VAE，共约 133 GB。完成上面的环境安装后，单独运行这组下载命令。

```bash
modelscope download lalaalla/MoBack-Turbo --include "stage1_t2v/*" --local-dir weights/MoBack-Turbo
modelscope download Qwen/Qwen3-VL-8B-Instruct --local-dir weights/Qwen3-VL-8B-Instruct
modelscope download Wan-AI/Wan2.2-T2V-A14B \
  --include "high_noise_model/*" "low_noise_model/*" "Wan2.1_VAE.pth" \
  --local-dir weights/Wan2.2-T2V-A14B
```

运行仓库自带的两个文生视频示例。[Stage-1 评测](https://github.com/Orange-3DV-Team/MoBack/blob/main/guides/setup.md#stage1)的 VBench 总分为 **82.61**。

```bash
PYTORCH_ALLOC_CONF=expandable_segments:True python infer_t2v.py \
  --wan weights/Wan2.2-T2V-A14B --conditioner weights/MoBack-Turbo/stage1_t2v \
  --qwen weights/Qwen3-VL-8B-Instruct --manifest examples/t2v.jsonl \
  --output results/t2v --low-vram
```

## 模型与许可

MoBack-Turbo 的高、低噪声专家各执行两步。分片版以 FP32 合并适配器，以 BF16 运行专家。四步适配器从 [Wan2.2-Lightning](https://www.modelscope.cn/models/lightx2v/Wan2.2-Lightning) 的 Seko V2.0 初始化。[Apache License 2.0](https://www.modelscope.cn/models/lalaalla/MoBack-Turbo/resolve/master/licenses/Apache-2.0.txt)

## 引用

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
