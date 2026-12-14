# MoBack-Turbo 使用指南

[首页](../README.zh-CN.md) · [English](setup.md) · [ComfyUI](#comfyui) · [Python](#python) · [运行示例](#demo) · [显存指南](setup.md#lower-gpu-memory-use) · [文生视频](setup.md#stage1)

## 选择工作流

准备一段视频和一条编辑指令。如果已经选好场景或调好关键帧，可以加入参考图。

| 引导方式 | 如何准备素材 | ComfyUI 工作流 |
| --- | --- | --- |
| **A · 文字** | 描述新场景、光源方向和人物身上的光影。 | [文字引导](https://github.com/ShaoDingBao/ComfyUI-MoBack/blob/main/example_workflows/task_a_text_edit.json) |
| **B · 背景图** | 加入 1–3 张目标场景的图片。 | [背景参考](https://github.com/ShaoDingBao/ComfyUI-MoBack/blob/main/example_workflows/task_b_bg_reference.json) |
| **C · 关键帧** | 编辑 1–3 帧包含人物的完整画面，让修改延续到整段镜头。 | [关键帧传播](https://github.com/ShaoDingBao/ComfyUI-MoBack/blob/main/example_workflows/task_c_keyframe_propagation.json) |

B、C 两种模式的参考图宽高要与原片一致。为每张图指定不同的**原片帧号**，从 0 开始计数，且该帧必须落在采样序列中。

<a id="comfyui"></a>

## 使用 ComfyUI

在 ComfyUI-Manager 中搜索 `comfyui-moback`，点击卡片上的版本号，选择 **1.0.1 或更高版本**。如果卡片仍显示 1.0.0，请在菜单中选择 **Latest (1.0.1)**。点击菜单内的 **Install**，安装完成后重启 ComfyUI。

如需手动安装，使用 ComfyUI 的 Python 环境，在 ComfyUI 根目录安装 [ComfyUI-MoBack](https://github.com/ShaoDingBao/ComfyUI-MoBack#installation)。

```bash
git clone https://github.com/ShaoDingBao/ComfyUI-MoBack.git custom_nodes/ComfyUI-MoBack
python -m pip install -r custom_nodes/ComfyUI-MoBack/requirements.txt
```

1. 从 [ModelScope](https://www.modelscope.cn/models/lalaalla/MoBack-Turbo/files) 的 `comfyui/` 目录下载同一精度（Scaled FP8 或 BF16）的**高噪声和低噪声两个模型**。使用上表工作流时，将两个模型直接放在 `ComfyUI/models/moback/MoBack-Turbo/` 下，与 `query_ema.safetensors` 和 `query_contract.json` 同级。
2. 按[权重说明](https://github.com/ShaoDingBao/ComfyUI-MoBack#model-weights)放置 Qwen3-VL 和 Wan VAE。
3. 重启 ComfyUI，拖入上表的工作流 JSON，选择原片和需要的参考图。初次使用可选工作流 **A**，只需原片和一条文字指令。

<a id="python"></a>

## 使用 Python 复现示例

以下示例使用 **24 GB 显卡**，将部分权重卸载到系统内存。其他显存配置见[显存指南](setup.md#lower-gpu-memory-use)。

<details>
<summary>交给 AI 编程助手安装</summary>

将下面的提示词发给编程助手。它会根据 [AGENTS.md](../AGENTS.md) 和[环境检查脚本](../scripts/check_env.py)完成配置。

```text
克隆 https://github.com/Orange-3DV-Team/MoBack 或使用当前仓库，按照 AGENTS.md 配置 MoBack-Turbo 视频换景。检查显卡、可用磁盘空间和下载源，安装匹配的依赖，只下载换景所需的权重，并用推荐的显存参数运行 examples/demo.jsonl。
```

</details>

### 安装环境

使用 Linux 或 Windows、支持 BF16 的 NVIDIA 显卡和 Python 3.10 及以上版本。以下 Bash 命令以 CUDA 12.8 为例，请按驱动选择对应的 PyTorch 版本。在 Windows 的 PowerShell 中可用 `.venv\Scripts\Activate.ps1` 激活环境。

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

### 只下载换背景所需的权重

如果只运行[文生视频](setup.md#stage1)，请跳过以下下载，使用 [Stage-1 下载命令](../AGENTS.md#3b-stage-1-aligned-t2v-weights-lightweight-845-mb-conditioner--native-wan22)，为条件器、Qwen3-VL、两个原生 Wan2.2 专家和 VAE 预留约 **140 GB** 磁盘空间。

视频换景请预留约 90 GB 磁盘空间。以下命令使用 ModelScope，跳过 ComfyUI 单文件和 Stage-1 文生视频权重。也可以选择 [Hugging Face](setup.md#model-weights)。

```bash
python -m pip install "modelscope>=1.40.3"
modelscope download lalaalla/MoBack-Turbo --include "high_noise_model/*" "low_noise_model/*" "adapters/*" "query_contract.json" "query_ema.safetensors" --local-dir weights/MoBack-Turbo
modelscope download Qwen/Qwen3-VL-8B-Instruct --local-dir weights/Qwen3-VL-8B-Instruct
modelscope download Wan-AI/Wan2.2-T2V-A14B Wan2.1_VAE.pth --local-dir weights
```

下载后再次运行 `python scripts/check_env.py --weights weights`，确认显示 `MoBack-Turbo Ready: True`。

<a id="demo"></a>

### 运行第一段视频

试着把[舞者身后的绿幕](../examples/media/silk.mp4)换成海上日食。在仓库根目录运行这段 [49 帧的示例](../examples/demo.jsonl)。

```bash
PYTORCH_ALLOC_CONF=expandable_segments:True python infer.py \
  --model weights/MoBack-Turbo --lora weights/MoBack-Turbo/adapters \
  --qwen weights/Qwen3-VL-8B-Instruct --vae weights/Wan2.1_VAE.pth \
  --manifest examples/demo.jsonl --output results/demo --low-vram
```

打开 **`results/demo/eclipse.mp4`** 查看结果。首次运行时，Triton 编译可能需要额外时间。

- 想一次生成[三组内置示例](../examples/showcase.jsonl)，请把最后一行换成 `--manifest examples/showcase.jsonl --output results/showcase --low-vram`。每次重跑请更换输出目录。
- 想换用自己的素材，请从 [A、B、C 三种任务模板](../examples/jobs.jsonl)中复制一行到新的 JSONL 文件，修改路径和提示词，再用 `--manifest` 指定该文件。片段帧数需满足 `4k + 1`，例如 9、25、49、81。固定分辨率下，宽和高都应为 16 的倍数。
