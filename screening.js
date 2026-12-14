// Each file packs source | result into one video. Both halves always come
// from the same decoded frame, including while seeking or dropping frames.
const takes = [
  {
    "id": "mesa", "task": "A", "seed": 43, "start": 6,
    "en": "Sundown",
    "zh": "日落峡谷",
    "modeEn": "Text",
    "modeZh": "文字",
    "split": 0.524,
    "source": "https://mixkit.co/free-stock-video/man-sitting-on-white-horse-1156/",
    "prompt": "Replace the background with the towering red sandstone buttes of Monument Valley glowing orange at sunset, with luminous dust in the distance. A huge setting sun shines through thin clouds to the right of the white horse. Dramatic amber rim light traces its mane and the cowboy hat. Preserve the rider, the white horse, the framing and the original motion. Photorealistic western film."
  },
  {
    "id": "trail", "task": "A", "seed": 42, "start": 11,
    "en": "Thin ice",
    "zh": "冰湖飞驰",
    "modeEn": "Text",
    "modeZh": "文字",
    "split": 0.43,
    "source": "https://mixkit.co/free-stock-video/motorcyclist-doing-a-wheelie-in-the-desert-43090/",
    "prompt": "Replace the entire desert with a vast frozen alpine lake surrounded by towering jagged snow peaks at dawn. The rider performs a wheelie across blue ice, throwing fine powder snow in a trail behind the back tire. Mirror the bike and rider in the ice beneath them. Soft golden sunrise on the summits and icy blue fill light. Preserve the red motorcycle, rider, exact movement and tracking camera."
  },
  {
    "id": "opera", "task": "B", "seed": 44, "start": 13, "anchor": 0,
    "en": "Encore",
    "zh": "剧院独舞",
    "modeEn": "Background",
    "modeZh": "背景图",
    "ref": "opera-ref.jpg",
    "refEn": "Background photo",
    "refZh": "目标背景参考图",
    "split": 0.36,
    "source": "https://mixkit.co/free-stock-video/portrait-of-a-ballerina-spinning-with-pink-background-40163/",
    "prompt": "Replace the pink studio background using <Picture 1>. Place the ballerina standing in the spotlight on the wooden stage floor, harmonizing her skin, white-and-gold tutu, and soft stage shadow with the warm theater lighting. Preserve the dancer and her exact choreography."
  },
  {
    "id": "lantern", "task": "C", "seed": 145, "start": 10, "anchor": 0,
    "en": "Lanterns",
    "zh": "夜樱灯影",
    "modeEn": "Keyframe",
    "modeZh": "关键帧",
    "ref": "lantern-ref.jpg",
    "refEn": "Edited keyframe · Frame 01",
    "refZh": "编辑关键帧 · 第 01 帧",
    "split": 0.195,
    "source": "https://mixkit.co/free-stock-video/blonde-girl-smiling-head-on-on-the-street-4815/",
    "prompt": "Propagate the edited night canal, glowing paper lanterns, cherry blossoms, and warm twilight portrait lighting from <Picture 1> at frame 0 across the entire video. Preserve the woman, her facial features, smile, windblown hair, black shirt, and exact movement."
  }
];

function setupScreening() {
  const guide = document.body.classList.contains("guide");
  const root = document.getElementById("screening");
  const get = (selector) => root.querySelector(selector);
  get(".viewer").innerHTML = `
    <div class="monitor">
    <div class="comparison">
      <video muted playsinline loop preload="auto" hidden></video>
      <canvas width="1280" height="720" aria-label="MoBack"></canvas>
      <span class="before" data-i18n="take.before">Original</span>
      <span class="after">MoBack</span>
      <div class="divider" aria-hidden="true"><span><svg width="24" height="16" viewBox="0 0 24 16" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M8 3 3 8l5 5M16 3l5 5-5 5"/></svg></span></div>
      <input class="wipe-range" type="range" min="0" max="1280" value="671" aria-label="Compare">
      ${guide ? "" : `
        <button class="ref-inset" type="button" data-zoom-src="" aria-haspopup="dialog" hidden>
          <span><svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="2" y="3" width="20" height="18" rx="3"/><circle cx="8" cy="9" r="1.6"/><path d="m22 15-5-5-10 11"/></svg><b></b></span>
          <img width="1280" height="720" alt="">
        </button>`}
    </div>
    <div class="transport">
      <button type="button" class="run" aria-label="Pause"><span></span></button>
      <input type="range" class="timeline" min="0" max="48" value="0" aria-label="Frame">
      <output>01 / 49</output>
      <button type="button" class="show-prompt" aria-expanded="false" aria-controls="direction">
        ${guide ? '<img class="ref-mini" alt="" hidden>' : ""}
        <span class="show-prompt-label">Prompt +</span>
      </button>
    </div>
    </div>
    <div id="direction" hidden>
      <div class="direction-body">
        <figure class="ref-card" hidden>
          <a class="ref-full" target="_blank" rel="noopener"><img alt=""></a>
          <figcaption></figcaption>
        </figure>
        <div class="direction-copy">
          <p id="shot-prompt" lang="en"></p>
          <div class="direction-actions">
            <button type="button" data-copy-target="shot-prompt"><span data-i18n="take.copy">Copy prompt</span></button>
            <a class="recipe-link" href="start/"></a>
            <a id="source-credit" target="_blank" rel="noopener"></a>
          </div>
        </div>
      </div>
    </div>
    <div class="scene-list"></div>
    <p class="video-error" role="alert" hidden data-i18n="take.error">Unable to load the clip. Try a different scene or watch the film below.</p>
  `;
  const assetBase = guide ? "../assets/screening/" : "assets/screening/";
  const video = get("video");
  const canvas = get("canvas");
  const context = canvas.getContext("2d", { alpha: false });
  const split = get(".wipe-range");
  const timeline = get(".timeline");
  const play = get(".run");
  const reveal = get(".show-prompt");
  const revealLabel = get(".show-prompt-label");
  const refInset = get(".ref-inset");
  const refMini = get(guide ? ".ref-mini" : ".ref-inset img");
  const prompt = get("#direction");
  const dirBody = get(".direction-body");
  const refCard = get(".ref-card");
  const refFull = get(".ref-full");
  const refImg = refCard.querySelector("img");
  const refCap = refCard.querySelector("figcaption");
  const afterTag = get(".after");
  const credit = get("#source-credit");
  const reduced = matchMedia("(prefers-reduced-motion: reduce)");
  let active = 0;
  let visible = false;
  let paused = reduced.matches;
  let raf;
  let poster;
  let pendingFrame = 0;
  let revealStart = null;
  const label = (en, zh) => state.lang === "zh" ? zh : en;
  const number = (n) => String(n).padStart(2, "0");

  function paint() {
    const ready = video.readyState >= 2;
    const source = ready ? video : poster;
    if (!ready && !poster?.naturalWidth) return;
    const w = (ready ? video.videoWidth : poster.naturalWidth) / 2;
    const h = ready ? video.videoHeight : poster.naturalHeight;
    if (canvas.width !== w || canvas.height !== h) {
      const ratio = split.valueAsNumber / Number(split.max);
      canvas.width = w;
      canvas.height = h;
      split.max = w;
      split.value = Math.round(ratio * w);
    }
    const x = split.valueAsNumber;
    // Integer coordinates in native pixels. Scale only the finished canvas.
    if (x) context.drawImage(source, 0, 0, x, h, 0, 0, x, h);
    if (x < w) context.drawImage(source, w + x, 0, w - x, h, x, 0, w - x, h);
    root.style.setProperty("--split", (100 * x / w) + "%");
    get(".divider").hidden = x === 0 || x === w;
    get(".before").hidden = x < w * .24;
    afterTag.hidden = x > w * .76;
    if (refInset) refInset.hidden = !takes[active].ref || x > w * .64;
    if (ready && !video.seeking && Number.isFinite(video.duration)) {
      const frame = Math.min(48, Math.floor(video.currentTime / video.duration * 49));
      timeline.value = frame;
      root.style.setProperty("--time", (100 * frame / 48) + "%");
      get("output").value = number(frame + 1) + " / 49";
    }
  }

  function tick() {
    if (revealStart !== null && video.readyState >= 2 && !video.seeking) {
      // Run once per shot, independent of dropped frames or video loops.
      const now = performance.now();
      if (revealStart === 0) revealStart = now;
      const t = (now - revealStart) / 2000;
      const progress = Math.min(1, Math.max(0, (t - .1) / .33), Math.max(0, (.94 - t) / .32));
      split.value = Math.round(Number(split.max) * takes[active].split * (.5 + .5 * Math.cos(Math.PI * progress)));
      if (t >= .94) revealStart = null;
    }
    paint();
    if (!video.paused) raf = requestAnimationFrame(tick);
  }

  function controls() {
    const text = video.paused ? label("Play", "播放") : label("Pause", "暂停");
    play.setAttribute("aria-label", text);
    play.title = text;
    play.classList.toggle("playing", !video.paused);
  }

  function language() {
    const take = takes[active];
    buttons.forEach((button, i) => {
      button.querySelector("strong").textContent = label(takes[i].en, takes[i].zh);
      button.querySelector(".scene-mode").textContent = label(takes[i].modeEn, takes[i].modeZh);
    });
    afterTag.textContent = "MoBack · " + label(take.modeEn, take.modeZh);
    split.setAttribute("aria-label", label("Drag to compare original and edit", "拖动对比原片与结果"));
    canvas.setAttribute("aria-label", label(take.en, take.zh));
    timeline.setAttribute("aria-label", label("Frame", "帧"));
    const toggleWord = guide && take.ref
      ? label(take.modeEn, take.modeZh)
      : label("Prompt", "提示词");
    revealLabel.textContent = toggleWord + (prompt.hidden ? " +" : " −");
    if (take.ref) {
      refCap.textContent = label(take.refEn, take.refZh);
      refImg.alt = refCap.textContent;
      if (refInset) {
        refMini.alt = refCap.textContent;
        refInset.querySelector("b").textContent = label("Reference", "参考图");
        refInset.setAttribute("aria-label", label("Enlarge ", "放大") + refMini.alt);
      }
    }
    credit.textContent = label("Source footage on Mixkit ↗", "查看 Mixkit 原片 ↗");
    get("[data-copy-target] span").textContent = label("Copy prompt", "复制提示词");
    const link = get(".recipe-link");
    link.hidden = guide;
    link.textContent = label("Use this shot →", "复现镜头 →");
    link.href = "start/?scene=" + take.id + "&lang=" + state.lang;
    const start = document.querySelector("[data-start]");
    if (start) start.href = link.href;
    controls();
  }

  function playback() {
    if (!visible || paused || document.hidden) video.pause();
    else video.play().catch(controls);
  }

  function select(index) {
    pendingFrame = paused ? timeline.valueAsNumber : 0;
    active = index;
    const take = takes[index];
    buttons.forEach((button, i) => button.setAttribute("aria-pressed", i === index));
    get(".video-error").hidden = true;
    prompt.querySelector("p").textContent = take.prompt;
    credit.href = take.source;
    const hasRef = Boolean(take.ref);
    if (guide) refMini.hidden = !hasRef;
    else refInset.hidden = !hasRef;
    refCard.hidden = !hasRef;
    dirBody.classList.toggle("has-ref", hasRef);
    if (hasRef) {
      const refSrc = assetBase + take.ref;
      refMini.src = refSrc;
      if (refInset) refInset.dataset.zoomSrc = refSrc;
      refImg.src = refSrc;
      refFull.href = refSrc;
    }
    cancelAnimationFrame(raf);
    revealStart = paused || reduced.matches ? null : 0;
    split.value = Math.round(take.split * Number(split.max));
    video.pause();
    video.src = assetBase + take.id + ".mp4";
    timeline.value = pendingFrame;
    get("output").value = number(pendingFrame + 1) + " / 49";
    poster = new Image();
    poster.onload = paint;
    poster.src = assetBase + take.id + ".jpg";
    language();
    document.dispatchEvent(new CustomEvent("moback-scene", { detail: take }));
    playback();
  }

  const buttons = takes.map((take, index) => {
    const button = document.createElement("button");
    button.type = "button";
    button.dataset.task = take.task;
    button.innerHTML = '<img alt=""><span class="scene-meta"><small><span class="scene-idx"></span><span class="scene-mode"></span></small><strong></strong></span>';
    button.querySelector("img").src = assetBase + take.id + "-thumb.jpg";
    button.querySelector(".scene-idx").textContent = number(index + 1);
    button.onclick = () => {
      select(index);
      if (location.protocol.startsWith("http")) {
        const url = new URL(location.href);
        url.searchParams.set("scene", take.id);
        history.replaceState(null, "", url);
      }
    };
    get(".scene-list").append(button);
    return button;
  });

  video.addEventListener("play", () => {
    controls();
    cancelAnimationFrame(raf);
    tick();
  });
  video.addEventListener("pause", () => {
    if (video.paused) cancelAnimationFrame(raf);
    controls();
    paint();
  });
  video.addEventListener("loadedmetadata", () => {
    if (pendingFrame) video.currentTime = (pendingFrame + .5) * video.duration / 49;
    pendingFrame = 0;
  });
  video.addEventListener("loadeddata", paint);
  video.addEventListener("seeked", paint);
  video.addEventListener("error", () => { get(".video-error").hidden = false; });
  for (const event of ["pointerdown", "keydown", "input"]) {
    get(".monitor").addEventListener(event, () => {
      revealStart = null;
    }, { capture: true });
  }
  split.addEventListener("input", paint);
  timeline.addEventListener("input", () => {
    if (!Number.isFinite(video.duration)) return;
    paused = true;
    video.pause();
    // Seek into the frame to avoid rounding down at a timestamp boundary.
    video.currentTime = (timeline.valueAsNumber + .5) * video.duration / 49;
  });
  play.onclick = () => { paused = !video.paused; playback(); };
  reveal.onclick = () => {
    prompt.hidden = !prompt.hidden;
    reveal.setAttribute("aria-expanded", !prompt.hidden);
    language();
  };
  document.addEventListener("moback-language", language);
  document.addEventListener("visibilitychange", playback);
  const scene = new URLSearchParams(location.search).get("scene");
  const index = takes.findIndex(take => take.id === scene);
  select(index < 0 ? 0 : index);
  new IntersectionObserver(([entry]) => {
    visible = entry.isIntersecting;
    playback();
  }).observe(canvas);
}

function setupCopyButtons() {
  document.querySelectorAll("[data-copy-target]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const target = document.getElementById(btn.dataset.copyTarget);
      const span = btn.querySelector("span");
      if (!target || !span || btn.classList.contains("is-copied")) return;
      let copied = false;
      try {
        if (navigator.clipboard && navigator.clipboard.writeText) {
          await navigator.clipboard.writeText(target.textContent);
          copied = true;
        }
      } catch {}
      if (!copied) {
        try {
          const ta = document.createElement("textarea");
          ta.value = target.textContent;
          ta.setAttribute("readonly", "");
          ta.style.position = "fixed";
          ta.style.opacity = "0";
          document.body.appendChild(ta);
          ta.select();
          copied = document.execCommand("copy");
          document.body.removeChild(ta);
        } catch {}
      }
      if (copied) {
        const original = span.textContent;
        span.textContent = state.lang === "zh" ? "已复制" : "Copied";
        btn.classList.add("is-copied");
        setTimeout(() => {
          if (span.textContent === "Copied" || span.textContent === "已复制") span.textContent = original;
          btn.classList.remove("is-copied");
        }, 1600);
      }
    });
  });
}
