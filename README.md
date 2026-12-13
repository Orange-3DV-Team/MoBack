# MoBack Project Page

Official project homepage for **MoBack: End-to-End Video Background Replacement with Versatile Guidance**.

## Structure

```text
MoBack-Page/
├── index.html          # Main project page
├── styles.css          # Main layout and gallery styling
├── start/              # Bilingual workflow downloads and Python quickstart
├── screening.js        # Frame-synchronous before/after viewer
├── screening.css       # Responsive screening room
├── app.js              # Interactive film chapters, gallery, benchmarks & EN/中文 i18n
├── .nojekyll           # Bypass Jekyll on GitHub Pages
└── assets/
    ├── brand/          # Wordmark, icon and sharing card
    ├── fonts/          # Inter Latin and SIL Open Font License
    ├── figures/        # Vector SVG paper figures (Figures 1–4)
    ├── screening/      # Paired footage, first frames and scene thumbnails
    ├── gallery/        # Cleaned comparison clips & posters (Tasks A/B/C, films, T2V, baselines)
    └── videos/         # Compressed 1080p showcase film & poster
```

## Local Preview

```bash
npx http-server -a 127.0.0.1 -p 8765 -c-1
# Open http://localhost:8765/
```

Use a server that supports byte ranges so the frame scrubber can seek. The viewer expects a 49-frame constant-rate video with the source on the left and the edited result on the right, with no gutter. The two clips must have the same geometry and frame timestamps. Export the poster from the same packed video. Only the thumbnail is cropped for display.

## Quickstart

Open [the guide](https://orange-3dv-team.github.io/MoBack/start/) with a scene, language, workflow and download source. For example, `start/?scene=opera&lang=zh&mode=comfy&hub=ms&precision=bf16` opens the Chinese guide for the dancer with ModelScope and BF16 selected. The other values are `en`, `python`, `hf` and `fp8`.

Both pages use the same scene definitions in `screening.js`. Keep each prompt and seed in sync with [the manifest](https://github.com/Orange-3DV-Team/MoBack/blob/main/examples/screening.jsonl). The downloadable workflow adapts [ComfyUI-MoBack Task A](https://github.com/ShaoDingBao/ComfyUI-MoBack/blob/main/example_workflows/task_a_text_edit.json) under Apache 2.0. It takes a 1080p source clip and selects the frame range in the node. The Python path uses the exact FFmpeg preprocessing used for the comparisons.

## Opening footage

The comparisons use edited excerpts of Mixkit footage under the [Stock Video Free License](https://mixkit.co/license/#videoFree). These sources have their own terms separate from the project code. Each shot contains 49 consecutive frames starting at the listed zero-based frame, resized from 1920 × 1080 to 1280 × 720 and conformed to 24 fps. The prompts and source links are also available in the player.

| Shot | Original 1080p footage | First frame | Seed |
| --- | --- | ---: | ---: |
| Sundown | [Mixkit 1156](https://mixkit.co/free-stock-video/man-sitting-on-white-horse-1156/) | 6 | 43 |
| Thin ice | [Mixkit 43090](https://mixkit.co/free-stock-video/motorcyclist-doing-a-wheelie-in-the-desert-43090/) | 11 | 42 |
| Encore | [Mixkit 40163](https://mixkit.co/free-stock-video/portrait-of-a-ballerina-spinning-with-pink-background-40163/) | 13 | 44 |
| Lanterns | [Mixkit 4815](https://mixkit.co/free-stock-video/blonde-girl-smiling-head-on-on-the-street-4815/) | 10 | 145 |

## Publish to GitHub Pages

This branch (`gh-pages`) deploys to `https://orange-3dv-team.github.io/MoBack/` from the `Orange-3DV-Team/MoBack` repository.

```bash
git push origin HEAD:gh-pages
```

In **Settings → Pages**, set **Source** to **Deploy from a branch** (`gh-pages` / `/ (root)`).

## License

Licensed under the [Apache License 2.0](LICENSE).
