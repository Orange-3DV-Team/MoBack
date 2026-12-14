# MoBack on GitHub and the model hubs

Use **MoBack** for the research project, **MoBack-Turbo** for the four-step model, and **ComfyUI-MoBack** for the nodes. Link the paper by its full title, [MoBack: End-to-End Video Background Replacement with Versatile Guidance](https://arxiv.org/abs/2612.03507).

## Visual identity

- Keep the [original horizontal logo](../assets/MoBack-horizontal.webp) intact. Use one logo at the top of each README, 240 px wide on GitHub and 280 px on the model hubs.
- Use white for footage and figures. Website colors are ink `#161E34`, action blue `#155ECE` and accent orange `#E6560B`. Use Inter for Latin text and the system font for Chinese.
- Show [the synchronized comparison](../assets/moback-preview.webp) before installation. Keep the native framing and use the original prompts and seeds in [the shot guide](../examples/screening.md). The Mixkit source footage has separate terms.

## GitHub repository settings

**About**
MoBack-Turbo replaces video backgrounds and relights subjects in 4 steps without masks. Guide it with text, images or keyframes. Python and ComfyUI.

**Website**
[MoBack project page](https://orange-3dv-team.github.io/MoBack/)

**Topics**
`background-replacement` `comfyui` `diffusion-models` `fp8` `moback` `pytorch` `qwen3-vl` `vfx` `video-editing` `video-relighting` `video-to-video` `wan2-2`

**Social previews**

Use the [main repository cover](https://orange-3dv-team.github.io/MoBack/assets/brand/MoBack-GitHub.jpg) and the [ComfyUI cover](https://orange-3dv-team.github.io/MoBack/assets/brand/ComfyUI-MoBack-GitHub.jpg) in each repository’s Settings → General → Social preview. Both use the original MoBack wordmark and a synchronized before-and-after frame at 1280 × 640.

## Release and attribution

Link [all nine authors and contributions](https://orange-3dv-team.github.io/MoBack/#authors) in paper order. Dingbao Shao and Bojun Xiong contributed equally. The inference code, pretrained weights and ComfyUI workflows are public. The training and benchmark data have a separate review process.

The [plugin README](https://github.com/ShaoDingBao/ComfyUI-MoBack#installation) documents the tested Manager installation and manual alternative. Keep the minimum version in sync across the two guides, both model hubs and the project quickstart.

## Model card bundles

From the checkout, run `python3 distribution/bundle.py`. The two ZIPs in `results/brand/` contain only the root model card, the ComfyUI guide, the logo and the motion preview. The script remaps image paths to each model repository. It uses no network or credentials.

Publish the [project page](https://orange-3dv-team.github.io/MoBack/) and [quickstart](https://orange-3dv-team.github.io/MoBack/start/) together from the Pages branch. Publish the main README, assets and examples before the dependent cards. Merge each archive into the matching model repository without replacing the weights or configuration.

| Source | Destination |
| --- | --- |
| [English card](huggingface/README.md) | [ShaoDingBao/MoBack-Turbo](https://huggingface.co/ShaoDingBao/MoBack-Turbo) |
| [中文模型卡](modelscope/README.md) | [lalaalla/MoBack-Turbo](https://www.modelscope.cn/models/lalaalla/MoBack-Turbo) |
