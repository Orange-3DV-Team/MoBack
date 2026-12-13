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

function workflow(take) {
  // Adapt the official Task A graph. Keep both experts on the folder loader.
  const graph = JSON.parse(el("template").textContent);
  const node = type => graph.nodes.find(n => n.type === type);
  node("LoadVideo").widgets_values = [take.id + ".mp4"];
  node("MoBackVideoEdit").widgets_values = [
    "A: Text-Guided Replacement", take.prompt, take.seed, "fixed", 49,
    take.start, 1, "", "fixed", 1280, 1280, 720, "auto", true, "auto", 24
  ];
  node("SaveVideo").widgets_values[0] = "video/MoBack-" + take.id;
  return "data:application/json;charset=utf-8," + encodeURIComponent(JSON.stringify(graph, null, 2));
}

function renderShot(take) {
  shot = take;
  document.querySelectorAll("[data-home]").forEach(a => {
    a.href = "../?scene=" + take.id + "&lang=" + state.lang;
  });
  const name = take[state.lang];
  el("shot").textContent = text("Try " + name, "试做「" + name + "」");
  el("stock").href = take.source;
  el("stock").textContent = text("Source on Mixkit ↗", "Mixkit 原片 ↗");
  el("workflow").href = workflow(take);
  el("workflow").download = "MoBack-" + take.id + ".json";
  el("workflow").textContent = text("Download workflow ↓", "下载工作流 ↓");
  el("instructions").textContent = state.mode === "comfy"
    ? text("Drag the workflow into ComfyUI. In Load Video, choose the 1080p Mixkit clip. The prompt, frame range and seed are set for you.",
           "将工作流拖入 ComfyUI，在 Load Video 中加载 Mixkit 的 1080p 原片。提示词、帧范围和种子已填好。")
    : text("Save the 1080p Mixkit clip as " + take.id + ".mp4 in the repository root. Run with FFmpeg and a 24 GB GPU. Use a fresh output folder for each run.",
           "把 Mixkit 的 1080p 原片保存到仓库根目录，命名为 " + take.id + ".mp4。以下命令使用 FFmpeg 和 24 GB 显卡。重复运行时请更换输出目录。");
  const id = take.id;
  el("run").textContent = `mkdir -p tmp/screening
ffmpeg -nostdin -n -i ${id}.mp4 -an \\
  -vf "trim=start_frame=${take.start}:end_frame=${take.start + 49},setpts=N/(24*TB),scale=1280:720:flags=lanczos,setsar=1" \\
  -r 24 -frames:v 49 -c:v libx264 -preset fast -crf 10 -pix_fmt yuv420p -threads 6 tmp/screening/${id}.mp4
grep '"id": "${id}"' examples/screening.jsonl > tmp/screening/${id}.jsonl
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
  el("install").textContent = comfy ? text("Install the nodes", "安装节点") : text("Set up Python", "准备 Python 环境");
  el("prereq").textContent = comfy
    ? text("Use a CUDA GPU with BF16 support. Install ComfyUI-MoBack through ComfyUI-Manager or the Comfy CLI.",
           "需要支持 BF16 的 CUDA 显卡。用 ComfyUI-Manager 搜索并安装 ComfyUI-MoBack，或使用 Comfy CLI。")
    : text("Use Bash, Python 3.10+ and a CUDA GPU with BF16 support. Match the PyTorch build to your driver.",
           "需要 Bash、Python 3.10+ 和支持 BF16 的 CUDA 显卡。请按驱动版本选择 PyTorch 构建。");
  el("manual").href = comfy ? "https://github.com/ShaoDingBao/ComfyUI-MoBack#installation" : repo + "/blob/main/guides/" + text("setup.md#installation", "setup.zh-CN.md#python");
  el("manual").textContent = text("Installation guide ↗", "安装说明 ↗");
  el("setup").textContent = comfy ? "comfy node install comfyui-moback" :
    `git clone --depth 1 ${repo}.git && cd MoBack
python3 -m venv .venv && source .venv/bin/activate
python -m pip install torch torchvision --index-url https://download.pytorch.org/whl/cu128
python -m pip install -r requirements.txt "${ms ? "modelscope>=1.40.3" : "huggingface_hub>=0.34"}"`;
  el("size").textContent = "≈ " + (comfy ? fp8 ? "52.1" : "80.2" : "82.7") + " GB";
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
