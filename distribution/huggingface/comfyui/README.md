# MoBack-Turbo for ComfyUI

Use [ComfyUI-MoBack](https://github.com/ShaoDingBao/ComfyUI-MoBack) to replace a video background and relight the subject in **4 diffusion steps**. One pair of checkpoints covers text prompts, background references and edited keyframes.

[Interactive demo](https://orange-3dv-team.github.io/MoBack/) · [ComfyUI setup](https://orange-3dv-team.github.io/MoBack/start/?mode=comfy&hub=hf) · [Model card](https://huggingface.co/ShaoDingBao/MoBack-Turbo) · [Paper](https://arxiv.org/abs/2612.03507)

## Choose one pair

Download **both files from one row**. Scaled FP8 saves about 28 GB of disk space per pair. BF16 keeps the original expert precision.

| Precision | Steps 1–2 | Steps 3–4 | Pair size |
| :--- | :--- | :--- | ---: |
| Scaled FP8 | [High noise](https://huggingface.co/ShaoDingBao/MoBack-Turbo/blob/main/comfyui/moback_turbo_high_fp8_e4m3fn_scaled.safetensors) | [Low noise](https://huggingface.co/ShaoDingBao/MoBack-Turbo/blob/main/comfyui/moback_turbo_low_fp8_e4m3fn_scaled.safetensors) | 33.25 GB |
| BF16 | [High noise](https://huggingface.co/ShaoDingBao/MoBack-Turbo/blob/main/comfyui/moback_turbo_high_bf16.safetensors) | [Low noise](https://huggingface.co/ShaoDingBao/MoBack-Turbo/blob/main/comfyui/moback_turbo_low_bf16.safetensors) | 61.35 GB |

## Load an example

1. In ComfyUI-Manager, search for [ComfyUI-MoBack](https://github.com/ShaoDingBao/ComfyUI-MoBack#installation) and select **1.0.1 or newer**. If the card shows 1.0.0, click the version number and choose **Latest (1.0.1)** before installing.
2. Place both expert files, [query_ema.safetensors](https://huggingface.co/ShaoDingBao/MoBack-Turbo/blob/main/query_ema.safetensors) and [query_contract.json](https://huggingface.co/ShaoDingBao/MoBack-Turbo/blob/main/query_contract.json) directly in `ComfyUI/models/moback/MoBack-Turbo/`. The example workflows use the folder loader, which looks for all four files at the same level.
3. Put the complete [Qwen3-VL-8B-Instruct](https://huggingface.co/Qwen/Qwen3-VL-8B-Instruct/tree/main) folder in `ComfyUI/models/text_encoders/` and [Wan2.1_VAE.pth](https://huggingface.co/Wan-AI/Wan2.2-T2V-A14B/blob/main/Wan2.1_VAE.pth) in `ComfyUI/models/vae/`.
4. Restart ComfyUI. Drag in an [example workflow](https://github.com/ShaoDingBao/ComfyUI-MoBack#example-workflows), select your source clip and enter a prompt.

## Checkpoint details

Each file includes the matching Turbo LoRA merged in FP32 at strength 1.0. The safetensors header records the model configuration, merged adapter, attention sparsity and sampling settings. Scaled FP8 keeps normalization, embeddings, patch projection, output head, modulation and VSA gate compression in BF16.

[Export verification and quantization metrics](https://huggingface.co/ShaoDingBao/MoBack-Turbo/blob/main/comfyui/export_manifest.json) · [Apache 2.0](https://huggingface.co/ShaoDingBao/MoBack-Turbo/blob/main/licenses/Apache-2.0.txt)
