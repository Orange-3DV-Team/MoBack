# MoBack-Turbo · ComfyUI 单文件权重

**[中文上手指南](https://orange-3dv-team.github.io/MoBack/start/?mode=comfy&hub=ms&lang=zh)** · [官方节点](https://github.com/ShaoDingBao/ComfyUI-MoBack) · [A / B / C 工作流](https://github.com/ShaoDingBao/ComfyUI-MoBack/tree/main/example_workflows) · [魔搭模型卡](https://www.modelscope.cn/models/lalaalla/MoBack-Turbo)

在 ComfyUI-Manager 中搜索 [ComfyUI-MoBack](https://github.com/ShaoDingBao/ComfyUI-MoBack#installation)，选择 **1.0.1 或更高版本**。若卡片显示 1.0.0，点击版本号，选择 **Latest (1.0.1)** 后安装。

选定一种精度后，同时下载高噪声和低噪声两个专家。前者负责第 1、2 步，后者负责第 3、4 步。

| 精度 | 本目录中的文件 | 两个专家合计 |
| --- | --- | ---: |
| 缩放 FP8 | `moback_turbo_high_fp8_e4m3fn_scaled.safetensors`<br>`moback_turbo_low_fp8_e4m3fn_scaled.safetensors` | 33.25 GB |
| BF16 | `moback_turbo_high_bf16.safetensors`<br>`moback_turbo_low_bf16.safetensors` | 61.35 GB |

首次试用建议选 FP8，权重更小。两种精度都已用 FP32 合并对应的 Turbo LoRA，强度为 1.0。缩放 FP8 版本将归一化、嵌入、输入投影、输出头、调制和 VSA 门控压缩层保留为 BF16。文件头保留模型配置、LoRA 合并状态、稀疏度和采样参数。量化指标见本目录的 `export_manifest.json`。

## 放置模型文件

三个示例工作流都使用 **MoBack-Turbo Model Loader**。以 FP8 为例，将两个专家与[模型仓库根目录](https://www.modelscope.cn/models/lalaalla/MoBack-Turbo/files)的两个查询文件放在同一目录，再加入完整的 [Qwen3-VL](https://www.modelscope.cn/models/Qwen/Qwen3-VL-8B-Instruct) 和 [Wan VAE](https://www.modelscope.cn/models/Wan-AI/Wan2.2-T2V-A14B/files)。

```text
ComfyUI/models/
├── moback/MoBack-Turbo/
│   ├── moback_turbo_high_fp8_e4m3fn_scaled.safetensors
│   ├── moback_turbo_low_fp8_e4m3fn_scaled.safetensors
│   ├── query_contract.json
│   └── query_ema.safetensors
├── text_encoders/Qwen3-VL-8B-Instruct/
└── vae/Wan2.1_VAE.pth
```

如果下载时保留了 `comfyui/` 子目录，将里面的两个专家文件移到 `query_contract.json` 旁。已有 `wan_2.1_vae.safetensors` 的用户可直接在节点中选用。

重启 ComfyUI，拖入 [A · 文字引导](https://github.com/ShaoDingBao/ComfyUI-MoBack/blob/main/example_workflows/task_a_text_edit.json)、[B · 背景参考](https://github.com/ShaoDingBao/ComfyUI-MoBack/blob/main/example_workflows/task_b_bg_reference.json) 或 [C · 关键帧传播](https://github.com/ShaoDingBao/ComfyUI-MoBack/blob/main/example_workflows/task_c_keyframe_propagation.json)。选择原片、模型和所需参考图，首次运行可保留 `memory_mode=auto`。

[互动对比](https://orange-3dv-team.github.io/MoBack/?lang=zh) · [GitHub](https://github.com/Orange-3DV-Team/MoBack) · [论文](https://arxiv.org/abs/2612.03507) · [Apache License 2.0](https://www.modelscope.cn/models/lalaalla/MoBack-Turbo/resolve/master/licenses/Apache-2.0.txt)
