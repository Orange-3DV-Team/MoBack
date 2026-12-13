# Reproduce the opening shots

The four comparisons on the [project page](https://orange-3dv-team.github.io/MoBack/) demonstrate all three guidance modes in MoBack-Turbo: **Text** (Task A), **Background photo** (Task B), and **Edited keyframe** (Task C).

The source footage comes from Mixkit under the [Stock Video Free License](https://mixkit.co/license/#videoFree) (the code license does not cover these clips). Download the 1920 × 1080 version of each clip from its source page into `tmp/mixkit/` using its numeric ID as the filename (for example, `1156.mp4`). The reference images for Tasks B and C are bundled under [`examples/screening/`](screening/).

| Shot | Mode | Original 1080p footage | Reference image | First frame | Seed |
| --- | --- | --- | --- | ---: | ---: |
| Sundown | Text (A) | [Mixkit 1156](https://mixkit.co/free-stock-video/man-sitting-on-white-horse-1156/) | — | 6 | 43 |
| Thin ice | Text (A) | [Mixkit 43090](https://mixkit.co/free-stock-video/motorcyclist-doing-a-wheelie-in-the-desert-43090/) | — | 11 | 42 |
| Encore | Background (B) | [Mixkit 40163](https://mixkit.co/free-stock-video/portrait-of-a-ballerina-spinning-with-pink-background-40163/) | [`opera-ref.jpg`](screening/opera-ref.jpg) | 13 | 44 |
| Lanterns | Keyframe (C) | [Mixkit 4815](https://mixkit.co/free-stock-video/blonde-girl-smiling-head-on-on-the-street-4815/) | [`lantern-ref.jpg`](screening/lantern-ref.jpg) | 10 | 145 |

The frame numbers are zero-based. Run this from the repository root with FFmpeg installed. It keeps the entire frame, scales to 1280 × 720, and extracts 49 consecutive frames at 24 fps.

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

After [setting up the model](../guides/setup.md#setup--weights), run the [four-shot manifest](screening.jsonl) with a fresh output directory. The original renders used 24 GB GPUs with layer offloading and VAE cache offloading.

```bash
PYTORCH_ALLOC_CONF=expandable_segments:True .venv/bin/python infer.py \
  --model weights/MoBack-Turbo --lora weights/MoBack-Turbo/adapters \
  --qwen weights/Qwen3-VL-8B-Instruct --vae weights/Wan2.1_VAE.pth \
  --manifest examples/screening.jsonl --output results/screening --low-vram --offload-vae-cache
```
