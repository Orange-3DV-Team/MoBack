# Reproduce the opening shots

The four comparisons on the [project page](https://orange-3dv-team.github.io/MoBack/) use MoBack-Turbo with text instructions only. The footage comes from Mixkit under the [Stock Video Free License](https://mixkit.co/license/#videoFree). The license for the code does not cover these clips. Download the 1920 × 1080 version of each clip from its source page into `tmp/mixkit/` using its numeric ID as the filename (for example, `1156.mp4`).

| Shot | Original 1080p footage | First frame | Seed |
| --- | --- | ---: | ---: |
| Sundown | [Mixkit 1156](https://mixkit.co/free-stock-video/man-sitting-on-white-horse-1156/) | 6 | 43 |
| Thin ice | [Mixkit 43090](https://mixkit.co/free-stock-video/motorcyclist-doing-a-wheelie-in-the-desert-43090/) | 11 | 42 |
| Encore | [Mixkit 40163](https://mixkit.co/free-stock-video/portrait-of-a-ballerina-spinning-with-pink-background-40163/) | 13 | 44 |
| Lanterns | [Mixkit 4815](https://mixkit.co/free-stock-video/blonde-girl-smiling-head-on-on-the-street-4815/) | 10 | 145 |

The frame numbers are zero-based. Run this from the repository root with FFmpeg installed. It keeps the entire frame, scales to 1280 × 720, and plays 49 consecutive frames at 24 fps.

```bash
mkdir -p tmp/screening
while read -r id start name; do
  ffmpeg -nostdin -n -i "tmp/mixkit/$id.mp4" -an \
    -vf "trim=start_frame=$start:end_frame=$((start+49)),setpts=N/(24*TB),scale=1280:720:flags=lanczos,setsar=1" \
    -r 24 -frames:v 49 -c:v libx264 -preset fast -crf 10 -pix_fmt yuv420p -threads 6 "tmp/screening/$name.mp4"
done <<'SHOTS'
1156 6 mesa
43090 11 trail
40163 13 opera
4815 10 lantern
SHOTS
```

After [setting up the model](../guides/setup.md#setup--weights), use the [four prompts and seeds](screening.jsonl) with a fresh output directory.

For the closest match, use the original render environment with PyTorch 2.6.0+cu124, Transformers 4.57.6, PEFT 0.18.0 and a 24 GB RTX 4090. The command below offloads model layers and the VAE cache. Changing the Transformers version can change the rendered frames even with the same seed.

```bash
PYTORCH_ALLOC_CONF=expandable_segments:True .venv/bin/python infer.py \
  --model weights/MoBack-Turbo --lora weights/MoBack-Turbo/adapters \
  --qwen weights/Qwen3-VL-8B-Instruct --vae weights/Wan2.1_VAE.pth \
  --manifest examples/screening.jsonl --output results/screening --low-vram --offload-vae-cache
```
