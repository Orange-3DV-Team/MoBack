const params = new URLSearchParams(location.search);
const state = {
  lang: params.get("lang") === "zh" ? "zh" : "en",
  mode: params.get("mode") === "python" ? "python" : "comfy",
  hub: params.get("hub") === "ms" ? "ms" : "hf",
  precision: params.get("precision") === "bf16" ? "bf16" : "fp8"
};
const el = id => document.getElementById(id);
const repo = "https://github.com/Orange-3DV-Team/MoBack";
const text = (en, zh) => state.lang === "en" ? en : zh;
let shot;

const TASK_LABELS = {
  A: "A: Text-Guided Replacement",
  B: "B: Background Reference",
  C: "C: Keyframe Propagation"
};

function workflow(take) {
  const graph = JSON.parse(el("template").textContent);
  const node = type => graph.nodes.find(n => n.type === type);
  const edit = node("MoBackVideoEdit");
  const note = node("Note");
  node("LoadVideo").widgets_values = [take.id + ".mp4"];
  edit.widgets_values = [
    TASK_LABELS[take.task], take.prompt, take.seed, "fixed", 49,
    take.start, 1, take.ref ? String(take.start + (take.anchor ?? 0)) : "",
    "fixed", 1280, 1280, 720, "auto", true, "auto", 24
  ];
  node("SaveVideo").widgets_values[0] = "video/MoBack-" + take.id;

  if (take.ref) {
    note.title = take.task === "B"
      ? "MoBack-Turbo — Task B (Background Reference Photo)"
      : "MoBack-Turbo — Task C (Edited Keyframe Propagation)";
    note.widgets_values = [
      "Based on ShaoDingBao/ComfyUI-MoBack (Apache-2.0). Adapted for the MoBack project page.\n" +
      "1. Load the 1920 x 1080 Mixkit source video in LoadVideo.\n" +
      "2. Load " + take.ref + " in LoadImage.\n" +
      "Setup and credits: https://orange-3dv-team.github.io/MoBack/start/"
    ];
    graph.last_node_id = 7;
    graph.last_link_id = 5;
    graph.nodes.push({
      id: 6,
      type: "LoadImage",
      pos: [0, 470],
      size: [340, 260],
      flags: {},
      order: 3,
      mode: 0,
      inputs: [],
      outputs: [
        { name: "IMAGE", type: "IMAGE", links: [4], slot_index: 0 },
        { name: "MASK", type: "MASK", links: null, slot_index: 1 }
      ],
      properties: { "Node name for S&R": "LoadImage" },
      widgets_values: [take.ref, "image"]
    });
    // MoBack checks the reference against the original clip before the 720p edit.
    graph.nodes.push({
      id: 7,
      type: "ImageScale",
      pos: [420, 590],
      size: [315, 140],
      flags: {},
      order: 4,
      mode: 0,
      inputs: [{ name: "image", type: "IMAGE", link: 4 }],
      outputs: [{ name: "IMAGE", type: "IMAGE", links: [5], slot_index: 0 }],
      properties: { "Node name for S&R": "ImageScale" },
      widgets_values: ["lanczos", 1920, 1080, "disabled"]
    });
    edit.order = 5;
    node("SaveVideo").order = 6;
    edit.inputs[3].link = 5;
    graph.links.push([4, 6, 0, 7, 0, "IMAGE"], [5, 7, 0, 3, 3, "IMAGE"]);
  }
  return "data:application/json;charset=utf-8," + encodeURIComponent(JSON.stringify(graph, null, 2));
}

function renderShot(take) {
  shot = take;
  document.querySelectorAll("[data-home]").forEach(a => {
    a.href = "../?scene=" + take.id + "&lang=" + state.lang;
  });
  const name = take[state.lang];
  el("shot").textContent = text("Try " + name, "试做「" + name + "」");
  const modeTag = el("shot-mode");
  modeTag.textContent = text(take.modeEn, take.modeZh);
  modeTag.dataset.task = take.task;

  el("stock").href = take.source;
  el("stock").textContent = text("Download source clip (Mixkit) ↗", "获取 Mixkit 原片 ↗");
  el("workflow").href = workflow(take);
  el("workflow").download = "MoBack-" + take.id + ".json";
  el("workflow").textContent = text("Download workflow ↓", "下载工作流 ↓");

  const refBox = el("shot-ref-preview");
  const refBtn = el("ref-download");
  if (take.ref) {
    const refUrl = "../assets/screening/" + take.ref;
    refBox.hidden = false;
    el("shot-ref-img").src = refUrl;
    el("shot-ref-img").alt = text(take.refEn, take.refZh);
    el("shot-ref-title").textContent = text(take.refEn, take.refZh);
    el("shot-ref-desc").textContent = take.task === "B"
      ? text("Guides the new location, stage lighting, and floor reflections.", "用于指定目标场景、舞台光线与地面倒影。")
      : text("Edited first frame propagated consistently across all 49 frames.", "基于编辑后的首帧，将场景与人像光影延续至全部 49 帧。");
    refBtn.hidden = false;
    refBtn.href = refUrl;
    refBtn.download = take.ref;
    refBtn.textContent = take.task === "B"
      ? text("Download background photo ↓", "下载背景参考图 ↓")
      : text("Download edited keyframe ↓", "下载编辑关键帧 ↓");
  } else {
    refBox.hidden = true;
    refBtn.hidden = true;
  }

  if (state.mode === "comfy") {
    el("instructions").textContent = take.task === "B"
      ? text("Drag the workflow into ComfyUI, load the 1080p Mixkit clip in Load Video, and load the background photo in Load Image. All settings are prefilled.",
             "将工作流拖入 ComfyUI，在 Load Video 中加载 1080p 原片，并在 Load Image 中加载背景参考图即可运行，其余参数均已填好。")
      : take.task === "C"
      ? text("Drag the workflow into ComfyUI, load the 1080p Mixkit clip in Load Video, and load the edited first frame in Load Image. All settings are prefilled.",
             "将工作流拖入 ComfyUI，在 Load Video 中加载 1080p 原片，并在 Load Image 中加载编辑后的首帧关键帧即可运行，其余参数均已填好。")
      : text("Drag the workflow into ComfyUI and load the 1080p Mixkit clip in Load Video. The prompt and timing settings are already filled in.",
             "将工作流拖入 ComfyUI，在 Load Video 中加载 1080p 原片即可运行，提示词与帧范围均已填好。");
  } else {
    const refStepEn = take.ref ? " Also place " + take.ref + " inside tmp/screening/." : "";
    const refStepZh = take.ref ? " 同时将下载的 " + take.ref + " 放入 tmp/screening/ 目录。" : "";
    el("instructions").textContent = text(
      "Save the 1080p Mixkit clip as " + take.id + ".mp4 in the repository root." + refStepEn + " The command below trims the clip and runs on a 24 GB GPU (use a new output folder on reruns).",
      "将 1080p 原片保存为仓库根目录下的 " + take.id + ".mp4。" + refStepZh + " 以下命令会裁剪片段并在 24 GB 显卡上运行（重跑时请更换输出目录）。"
    );
  }

  const id = take.id;
  const manifestLine = take.ref
    ? `cat <<'JSON' > tmp/screening/${id}.jsonl
{"id": "${id}", "task": "${take.task}", "source_video": "tmp/screening/${id}.mp4", "reference_images": ["tmp/screening/${take.ref}"], "anchor_frame_indices": [${take.anchor ?? 0}], "prompt": ${JSON.stringify(take.prompt)}, "num_frames": 49, "seed": ${take.seed}}
JSON`
    : `grep '"id": "${id}"' examples/screening.jsonl > tmp/screening/${id}.jsonl`;

  el("run").textContent = `mkdir -p tmp/screening
ffmpeg -nostdin -n -i ${id}.mp4 -an \\
  -vf "trim=start_frame=${take.start}:end_frame=${take.start + 49},setpts=N/(24*TB),scale=1280:720:flags=lanczos,setsar=1" \\
  -r 24 -frames:v 49 -c:v libx264 -preset fast -crf 10 -pix_fmt yuv420p -threads 6 tmp/screening/${id}.mp4
${manifestLine}
PYTORCH_ALLOC_CONF=expandable_segments:True python infer.py \\
  --model weights/MoBack-Turbo \\
  --lora weights/MoBack-Turbo/adapters \\
  --qwen weights/Qwen3-VL-8B-Instruct \\
  --vae weights/Wan2.1_VAE.pth \\
  --manifest tmp/screening/${id}.jsonl \\
  --output results/${id} --low-vram --offload-vae-cache`;
}

function renderGuide() {
  const comfy = state.mode === "comfy";
  const ms = state.hub === "ms";
  const fp8 = state.precision === "fp8";
  const model = (ms ? "lalaalla" : "ShaoDingBao") + "/MoBack-Turbo";
  const hub = ms ? "https://www.modelscope.cn/models/" : "https://huggingface.co/";
  const files = ms ? "/files" : "/tree/main";
  el("all-authors").href = text("../#authors", "../?lang=zh#authors");
  document.documentElement.lang = text("en", "zh-CN");
  document.body.dataset.mode = state.mode;
  el("langToggle").textContent = text("中文", "EN");
  document.querySelectorAll("[data-zh]").forEach(e => {
    e.dataset.en ??= e.textContent;
    e.textContent = text(e.dataset.en, e.dataset.zh);
  });
  document.querySelectorAll("[data-group] button").forEach(button => {
    button.setAttribute("aria-pressed", state[button.parentNode.dataset.group] === button.value);
  });
  el("install").textContent = comfy ? text("Install the plugin", "安装插件") : text("Set up Python", "配置 Python 环境");
  el("prereq").textContent = comfy
    ? text("Use an NVIDIA GPU with BF16 support. In ComfyUI-Manager, search for ComfyUI-MoBack and click the version number. Choose 1.0.1 or newer and click Install. If the card shows 1.0.0, select Latest (1.0.1) in the menu.",
           "需要支持 BF16 的 NVIDIA 显卡。在 ComfyUI-Manager 中搜索 ComfyUI-MoBack，点击版本号，选择 1.0.1 或更高版本后安装。若卡片显示 1.0.0，请在菜单里选 Latest (1.0.1)。")
    : text("Requires Python 3.10+ and an NVIDIA GPU (RTX 30-series or newer). Adjust the PyTorch CUDA wheel to match your driver.",
           "需要 Python 3.10+ 与 NVIDIA 显卡（RTX 30 系列及以上），请按本机驱动选择对应的 PyTorch CUDA 版本。");
  el("manual").href = comfy ? "https://github.com/ShaoDingBao/ComfyUI-MoBack#installation" : repo + "/blob/main/guides/" + text("setup.md#installation", "setup.zh-CN.md#python");
  el("manual").textContent = text("Full installation guide ↗", "完整安装指南 ↗");
  el("setup").textContent = `git clone --depth 1 ${repo}.git && cd MoBack
python3 -m venv .venv && source .venv/bin/activate
python -m pip install torch torchvision --index-url https://download.pytorch.org/whl/cu128
python -m pip install -r requirements.txt "${ms ? "modelscope>=1.40.3" : "huggingface_hub>=0.34"}"`;
  el("size").textContent = "≈ " + (comfy ? fp8 ? "52.15" : "80.25" : "82.70") + " GB";
  el("experts").href = hub + model + (ms ? files : files + "/comfyui");
  el("experts").textContent = "moback_turbo_{high,low}_" + (fp8 ? "fp8_e4m3fn_scaled" : "bf16") + ".safetensors ↗";
  el("query").href = hub + model + files;
  el("qwen").href = hub + "Qwen/Qwen3-VL-8B-Instruct" + files;
  el("wan").href = hub + "Wan-AI/Wan2.2-T2V-A14B" + (ms ? files : "/blob/main/Wan2.1_VAE.pth");
  el("download").textContent = ms ? `modelscope download ${model} \\
  --include "high_noise_model/*" "low_noise_model/*" "adapters/*" "query_contract.json" "query_ema.safetensors" \\
  --local-dir weights/MoBack-Turbo
modelscope download Qwen/Qwen3-VL-8B-Instruct --local-dir weights/Qwen3-VL-8B-Instruct
modelscope download Wan-AI/Wan2.2-T2V-A14B Wan2.1_VAE.pth --local-dir weights` : `python - <<'PYTHON'
from huggingface_hub import snapshot_download, hf_hub_download
snapshot_download("ShaoDingBao/MoBack-Turbo", local_dir="weights/MoBack-Turbo",
    allow_patterns=["high_noise_model/*", "low_noise_model/*", "adapters/*",
                    "query_contract.json", "query_ema.safetensors"])
snapshot_download("Qwen/Qwen3-VL-8B-Instruct", local_dir="weights/Qwen3-VL-8B-Instruct")
hf_hub_download("Wan-AI/Wan2.2-T2V-A14B", "Wan2.1_VAE.pth", local_dir="weights")
PYTHON`;
  document.querySelector(".before").textContent = text("Original", "原片");
  document.querySelector(".video-error").textContent = text("Unable to load this clip.", "视频加载失败。");
  document.dispatchEvent(new Event("moback-language"));
  renderShot(shot);
}

function update(key, value) {
  state[key] = value;
  if (location.protocol.startsWith("http")) {
    const url = new URL(location.href);
    url.searchParams.set(key, value);
    history.replaceState(null, "", url);
  }
  renderGuide();
}
document.addEventListener("moback-scene", e => renderShot(e.detail));
setupScreening();
setupCopyButtons();
el("langToggle").onclick = () => update("lang", text("zh", "en"));
document.querySelectorAll("[data-group] button").forEach(b => {
  b.onclick = () => update(b.parentNode.dataset.group, b.value);
});
renderGuide();
