"""Stream a single shot through overlapping MoBack-Turbo windows."""

import hashlib
import json
import warnings
from contextlib import ExitStack
from dataclasses import dataclass
from itertools import islice
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import torch
import torch.nn.functional as F
from safetensors import SafetensorError
from safetensors.torch import load_file, save_file

from models.qwen_multimodal_input import MEDIA_TAG, validate_media_tags
from video_io.inputs import (
    normalize_reference_fields,
    prepare_references,
    transform_frames,
)
from video_io.streaming import video_writer

from .background import analyze_background, motion_weights
from .texture import DynamicTexture
from .trajectory import follow_motion

WINDOW = 49
OVERLAP = 9
GUIDE_STRIDE = 4
PROPAGATE = (
    "Propagate the background, colors and lighting of the edited keyframes throughout "
    "the video. Preserve the subject, identity, clothing, motion and camera of the source video."
)


class WindowCache:
    """Cache final latents, keeping MP4 compression out of the continuation path."""

    def __init__(self, directory, model_paths):
        self.directory = directory
        directory.mkdir(parents=True, exist_ok=True)
        self.signature = hashlib.sha256(b"moback-turbo-window-v1")
        for root in model_paths:
            if root is None:
                continue
            for path in sorted(root.rglob("*")) if root.is_dir() else [root]:
                if path.is_file():
                    stat = path.stat()
                    stamp = (str(path.resolve()), stat.st_size, stat.st_mtime_ns)
                    self.signature.update(json.dumps(stamp).encode())

    def get_or_compute(
        self, job, frames, refs, anchors, fps, compute, *, motion=None, shared=None
    ):
        key = self.signature.copy()
        settings = dict(job, window_frames=WINDOW, overlap_frames=OVERLAP)
        if shared is not None:
            # Identical RGB references can come from different VAE histories.
            digest = hashlib.sha256(b"overlap-soft-v1")
            digest.update(shared.contiguous().numpy())
            settings["history"] = digest.hexdigest()
        key.update(json.dumps([settings, anchors, fps], sort_keys=True).encode())
        inputs = (frames, refs)
        if motion is not None:
            key.update(b"motion-guidance-v1")
            inputs = (*inputs, motion)
        for tensor in inputs:
            key.update(str((tensor.shape, tensor.dtype)).encode())
            key.update(tensor.contiguous().numpy())
        path = self.directory / (key.hexdigest() + ".safetensors")
        if path.is_file():
            try:
                cached = load_file(str(path))["latent"]
                if not torch.isfinite(cached).all():
                    raise ValueError("nonfinite latent")
            except (SafetensorError, KeyError, ValueError) as exc:
                # Leave the entry untouched until a replacement is ready.
                warnings.warn(
                    f"Recomputing invalid cache entry {path.name}: {exc}", stacklevel=2
                )
            else:
                print(f"Reusing {path.name}", flush=True)
                return cached
        latent = compute()
        with TemporaryDirectory(dir=self.directory) as scratch:
            staged = Path(scratch) / path.name
            save_file({"latent": latent.cpu().contiguous()}, str(staged))
            staged.replace(path)
        return latent


def first_references(job):
    if "reference_image" in job or "anchor_frame_index" in job:
        raise ValueError(
            "Use reference_images and anchor_frame_indices in the manifest"
        )
    images, anchors = normalize_reference_fields(job, "long video")
    start = job.get("clip_start_frame", 0)
    stride = job.get("frame_stride", 1)
    limit = min(WINDOW, job.get("num_frames", WINDOW))
    local = []
    for index in anchors:
        frame, remainder = divmod(index - start, stride)
        if remainder or frame < 0 or frame >= limit:
            raise ValueError("Each anchor must be a sampled frame in the first window")
        local.append(frame)
    return images, local


def validate_long_job(job):
    seed = job.get("seed", 42)
    if type(seed) is not int or not -(1 << 63) <= seed < (1 << 64):
        raise ValueError("seed must be an integer in the PyTorch seed range")
    mode = job.get("resolution_mode", "original")
    if mode == "fixed":
        for key in ("width", "height"):
            value = job.get(key)
            if type(value) is not int or value < 16 or value % 16:
                raise ValueError(f"{key} must be a positive multiple of 16")
    if mode == "max_side":
        limit = job.get("resolution_max_side")
        if type(limit) is not int or limit < 16:
            raise ValueError("resolution_max_side must be an integer of at least 16")
    for key, default in (
        ("num_frames", 1),
        ("frame_stride", 1),
        ("clip_start_frame", 0),
    ):
        value = job.get(key, default)
        if type(value) is not int or value < (0 if key == "clip_start_frame" else 1):
            raise ValueError(f"Invalid {key}: {value!r}")
    if not isinstance(job.get("continuation_prompt", PROPAGATE), str):
        raise TypeError("continuation_prompt must be a string")
    images, _ = first_references(job)
    validate_media_tags(job["prompt"], len(images))
    if "continuation_prompt" in job:
        validate_media_tags(job["continuation_prompt"], len(images))


def check_long_media(job):
    """Check metadata for the whole manifest before reserving model memory."""
    import av
    from PIL import Image

    with av.open(job["source_video"]) as container:
        if not container.streams.video:
            raise ValueError("No video stream in source_video")
        stream = container.streams.video[0]
        native = stream.width, stream.height
        start = job.get("clip_start_frame", 0)
        last = start + (job.get("num_frames", 1) - 1) * job.get("frame_stride", 1)
        last = max([last, *job.get("anchor_frame_indices", [])])
        # Some formats omit the count. The streaming reader still checks EOF.
        if stream.frames and last >= stream.frames:
            raise ValueError(
                f"Requested frame {last}, source reports {stream.frames} frames"
            )
    for path in job.get("reference_images", []):
        with Image.open(path) as image:
            if image.size != native:
                raise ValueError(
                    f"Reference {path} is {image.size}, expected source size {native}"
                )


def _continuation_text(job, *, forecast=False):
    """Picture numbers name the first job's images, never the new local anchors."""
    text = job.get("continuation_prompt", job["prompt"] if forecast else PROPAGATE)
    # Forecast has no images. Even with full conditioning, a continuation
    # supplies different poses and can have fewer pictures than the first edit.
    role = (
        "the established background" if job["task"] == "B" else "the established edit"
    )
    return MEDIA_TAG.sub(
        lambda tag: role if tag[1].lower() == "picture" else tag[0], text
    )


def windows(frames, length, overlap):
    """Yield sampled windows, retaining only the source overlap between reads."""
    frames = iter(frames)
    tail = []
    start = 0
    while True:
        chunk = tail + list(islice(frames, length - len(tail)))
        if len(chunk) == len(tail):
            if not start:
                raise ValueError("No source frames at clip_start_frame")
            return
        yield start, chunk
        if len(chunk) < length:
            return
        start += length - overlap
        tail = chunk[-overlap:]


def _source_frames(container, job):
    start = job.get("clip_start_frame", 0)
    stride = job.get("frame_stride", 1)
    count = job.get("num_frames")
    selected = islice(container.decode(video=0), start, None, stride)
    for n, frame in enumerate(selected, 1):
        yield frame.to_ndarray(format="rgb24")
        if n == count:
            return
    if count is not None:
        raise ValueError(f"Source ended before {count} sampled frames were available")


def _pad_time(frames):
    """Repeat the last real frame at most three times for the causal VAE."""
    extra = (1 - len(frames)) % 4
    if not extra:
        return frames
    return torch.cat([frames, frames[-1:].expand(extra, -1, -1, -1)])


class _BackgroundStabilizer:
    """Correct slow drift in stationary regions without recycling output frames."""

    def __init__(self, *, plate=None, anchor=None):
        self.reference = None
        self.plate = plate
        self.anchor = anchor

    def apply(self, video, blend, analysis=None):
        # Work in small tiles for a soft motion mask. Thresholds below are in
        # 8-bit RGB levels. A busy neighbouring tile also protects fine edges.
        size = video.shape[-2:]
        tile = max(2, min(size) // 72)

        def pool(pixels):
            return F.avg_pool2d(pixels, tile, ceil_mode=True)

        std, mean = torch.std_mean(video, dim=0, correction=0)
        # Small displacements of a high-contrast edge can give large pixel
        # variance. Check both tile colour changes and fine motion within tiles.
        fine = pool(std.mean(0, keepdim=True))
        coarse = pool(video).std(dim=0, correction=0).mean(0, keepdim=True)
        motion = torch.maximum(fine * 0.6, coarse) * 127.5
        if self.reference is None:
            # For a single locked Task B reference, trust the supplied
            # background where it agrees with the first actual edit.
            if self.plate is not None:
                mean = _restore_background(mean, self.plate)
            self.reference = mean, motion
            # An edited keyframe can contain a person. Never use it as
            # a clean background plate or to estimate temporal stability.
            if self.anchor is not None:
                self.anchor = _restore_background(mean, self.anchor)
            self.first_analysis = analysis
            self.previous = torch.zeros_like(mean)
            return

        first, first_motion = self.reference
        difference = first - mean
        still = (12 - torch.maximum(motion, first_motion)) / 6
        error = pool(difference.abs().mean(0, keepdim=True)) * 127.5
        similar = (30 - error) / 16
        confidence = torch.minimum(still, similar).clamp_(0, 1)
        neighbour = -F.max_pool2d(-confidence, 3, 1, 1)
        confidence = torch.minimum(confidence, 2 * neighbour)
        weight = F.interpolate(
            confidence[None], size, mode="bilinear", align_corners=False
        )[0]
        if analysis is not None:
            # Exclude both the original and the current footprint. Otherwise an
            # object could leave a ghost when it uncovers similar-coloured pixels.
            protected = torch.maximum(self.first_analysis.protected, analysis.protected)
            if self.first_analysis.unstable or analysis.unstable:
                weight.zero_()
            else:
                weight.mul_(
                    1
                    - F.interpolate(
                        protected[None], size, mode="bilinear", align_corners=False
                    )[0]
                )
        if self.anchor is not None:
            difference = self.anchor - mean
        offset = difference.clamp_(-32 / 127.5, 32 / 127.5).mul_(weight * 0.9)
        # One offset per pixel for the entire window preserves temporal
        # differences outside the blend, except when clipping at RGB bounds.
        video[: len(blend)].add_(torch.lerp(self.previous, offset, blend))
        video[len(blend) :].add_(offset)
        video.clamp_(-1, 1)
        self.previous = offset


def _write(writer, video, padding, native):
    if padding:
        left, _, top, _ = padding
        video = video[..., top : top + native[0], left : left + native[1]]
    rgb = ((video + 1) * 127.5).round().byte().permute(0, 2, 3, 1).contiguous().numpy()
    for frame in rgb:
        writer.append_data(frame)


def _restore_background(guide, plate):
    """Transfer matching patches of a plate or aligned edit to a reference frame."""
    radius = max(2, min(guide.shape[-2:]) // 56)
    kernel = 2 * radius + 1

    def smooth(x):
        return F.avg_pool2d(x, kernel, 1, radius, count_include_pad=False)

    # Compare both local colour and texture. Expand regions of disagreement to
    # protect the subject, then soften the mask. This never changes output pixels directly.
    delta = guide - plate
    error = smooth(
        (0.7 * smooth(delta).abs() + 0.3 * delta.abs()).mean(0, keepdim=True)
    )
    error = F.max_pool2d(error, kernel, 1, radius)
    confidence = smooth(((0.30 - error) / 0.18).clamp(0, 1))
    return torch.lerp(guide, plate, confidence)


def _sparse_guides(
    job, container, size, padding, first_pair, origin, plate, fps, render
):
    """Yield aligned edits in sampled-frame order, keeping only one guide window."""
    stride = GUIDE_STRIDE
    sparse = dict(job, frame_stride=job.get("frame_stride", 1) * stride)
    if "num_frames" in job:
        sparse["num_frames"] = (job["num_frames"] - 1) // stride + 1
    previous = None
    for start, chunk in windows(_source_frames(container, sparse), WINDOW, OVERLAP):
        source = _pad_time(transform_frames(np.stack(chunk), size, padding))
        current = dict(sparse, num_frames=len(source))
        if start and plate is not None:
            # A fixed camera gives us a clean Task B reference for every guide
            # pass. Reusing it limits drift without restarting the dense shot.
            local, edits = [0], plate.unsqueeze(0)
        else:
            current.update(task="C", prompt=_continuation_text(job))
            if previous is None:
                # The first regular-speed edit determines the scene even for A/B jobs.
                local = [0, (WINDOW - 1) // stride]
                edits = first_pair
            else:
                local = [0, OVERLAP // 2, OVERLAP - 1]
                edits = previous[local]
                if origin is not None:
                    source[0], edits[0] = origin
        result = render(current, source, edits, local, fps / stride)[: len(chunk)]
        print(
            f"{job['id']} guide [{start * stride}, {(start + len(chunk) - 1) * stride}] "
            f"stride {stride}, Task {current['task']}",
            flush=True,
        )
        skip = 0 if previous is None else OVERLAP
        previous = result[-OVERLAP:].clone()
        del source, chunk
        for index in range(skip, len(result)):
            yield result[index]
        del result


def _take_guide(guides, target):
    for index, edit in guides:
        if index == target:
            return edit
    raise ValueError("Sparse guide ended before the requested source frame")


def _continuation(pending, guides, start, count, plate):
    """All keys refer to a real sampled pose, including on a padded last window."""
    target = (start + count - 1) // GUIDE_STRIDE
    position = target * GUIDE_STRIDE - start
    # A short tail may end before the next guide sample. In that case
    # the last sampled pose has already been consumed by the prior window.
    if position >= OVERLAP:
        future = _take_guide(guides, target)
        if plate is not None:
            future = _restore_background(future, plate)
        return torch.stack((pending[0], pending[-1], future)), [
            0,
            OVERLAP - 1,
            position,
        ]

    keys = [0, OVERLAP // 2, OVERLAP - 1]
    return pending[keys], keys


@dataclass
class WindowEdit:
    """Real frames for propagation and the corresponding latent for output."""

    frames: torch.Tensor
    latent: torch.Tensor


def _low_band(latent, count):
    """Summarize complete four-frame groups, excluding the causal start and padding."""
    groups = (count - 1) // 4
    if groups < 1:
        return None
    mean = latent[:, :, 1 : 1 + groups].float().mean(dim=2)
    return F.avg_pool2d(mean, 9, 1, 4, count_include_pad=False).unsqueeze(2)


def _anchor_output(edit, anchor, decode):
    """Correct slow spatial drift only in a separate VAE decode for the writer."""
    current = _low_band(edit.latent, len(edit.frames))
    if current is None:
        return edit.frames
    delta = anchor - current
    # Bound the per-location channel RMS. A large change can be a new pose.
    distance = delta.square().mean(dim=1, keepdim=True).sqrt()
    delta = delta * (0.22 / distance.clamp_min(0.22))
    corrected = edit.latent + 0.7 * delta
    return decode(corrected, edit.frames.shape[-2:])[: len(edit.frames)]


# Each window advances 40 frames, aligned with both guide grids.
BLOCK_WINDOWS = 7
ROOT_STRIDE = 8


def _guide(job, first, block, pair, stride, fps, render):
    """Sample aligned real poses only. Never turn a VAE padding frame into a key."""
    # Window starts are multiples of both strides. The first shared pose
    # belongs to the preceding window, so start new samples one stride later.
    pieces = [first[::stride]]
    for _, clip in block:
        pieces.append(clip[OVERLAP - 1 + stride :: stride])
    length = len(first)
    step = length - OVERLAP
    limit = length if stride == GUIDE_STRIDE else (len(block) + 1) * step // stride + 1
    sampled = torch.cat(pieces)[:limit]
    source = _pad_time(sampled)
    current = dict(
        job, num_frames=len(source), frame_stride=job.get("frame_stride", 1) * stride
    )
    return render(current, source, pair, [0, (length - 1) // stride], fps / stride)[
        : len(sampled)
    ]


def _dynamic_edits(
    job, timeline, initial_source, first, pair, activity, fps, render, *, first_latent
):
    """Carry two real poses and their full VAE groups along one forward timeline."""
    pending = first[-OVERLAP:].clone()
    previous = first_latent
    prior = initial_source
    base_job = dict(job, task="C", prompt=_continuation_text(job))
    forecast = _continuation_text(job, forecast=True)
    seed = job.get("seed", 42)
    end = OVERLAP - 1
    step = WINDOW - OVERLAP
    # Skip the causal first slot and carry the last two complete VAE groups.
    shared = slice(1 + step // 4, 1 + (WINDOW - 1) // 4)

    while block := list(islice(timeline, BLOCK_WINDOWS)):
        base = block[0][0] - step
        local = _guide(base_job, prior, block, pair, GUIDE_STRIDE, fps, render)
        root = None
        for start, clip in block:
            # Both sparse guides use the same origin. They correct only
            # matching patches at the second pose, never the motion history.
            offset = start - base + end
            if offset // GUIDE_STRIDE < len(local):
                guide = local[offset // GUIDE_STRIDE]
            else:
                if root is None:
                    root = _guide(
                        base_job, prior, block, pair, ROOT_STRIDE, fps, render
                    )
                guide = root[offset // ROOT_STRIDE]
            anchors = [end - 4, end]
            refs = torch.stack(
                (pending[end - 4], _restore_background(pending[end], guide))
            )
            source = _pad_time(clip)
            current = dict(
                base_job,
                num_frames=len(source),
                forecast=forecast,
                seed=(seed + start) % (1 << 63),
            )
            # The first VAE slot is a singleton with no matching predecessor.
            # guide_motion takes a square root, giving 40% gain here.
            frames, latent = render(
                current,
                source,
                refs,
                anchors,
                fps,
                motion=motion_weights(activity, clip) * 0.16,
                shared=previous[:, :, shared],
                return_latent=True,
            )
            frames = frames[: len(clip)]
            pending = frames[-OVERLAP:].clone()
            previous = latent
            yield start, clip, WindowEdit(frames, latent)
        prior = block[-1][1]
        pair = frames[[0, -1]]
        del block, local, root


def _write_dynamic(
    job,
    timeline,
    source,
    first,
    latent,
    pair,
    analysis,
    fps,
    render,
    decode,
    size,
    padding,
    native,
    writer,
    blend,
    device,
):
    def prepared():
        for start, chunk in timeline:
            yield start, transform_frames(np.stack(chunk), size, padding)

    anchor = _low_band(latent, len(first))
    tail = first[-OVERLAP:].clone()
    _write(writer, first[:-OVERLAP], padding, native)
    texture = DynamicTexture(first, analysis)
    # The previous output sample and one not-yet-written sample straddle
    # each chunk boundary. Keep raw neighbours to avoid recursive filtering.
    history = first[-OVERLAP - 1 : -OVERLAP]
    original = source[-OVERLAP - 1 : -OVERLAP]
    for start, clip, edit in _dynamic_edits(
        job,
        prepared(),
        source,
        first,
        pair,
        analysis.activity,
        fps,
        render,
        first_latent=latent,
    ):
        result = _anchor_output(edit, anchor, decode)
        core = texture.apply(clip, result)
        core[:OVERLAP] = torch.lerp(tail, core[:OVERLAP], blend)
        tail = core[-OVERLAP:].clone()
        raw = torch.cat((history, core[:-OVERLAP]))
        src = torch.cat((original, clip[:-OVERLAP]))
        if len(raw) > 2:
            _write(writer, follow_motion(raw, src, device), padding, native)
        history = raw[-2:].clone()
        original = src[-2:].clone()
        print(f"{job['id']} processed {start + len(clip)} frames", flush=True)
    if len(history) == 2:
        # Only the final endpoint lacks a future sample.
        raw = torch.cat((history, tail, tail[-1:]))
        src = torch.cat((original, clip[-OVERLAP:], clip[-1:]))
        tail = follow_motion(raw, src, device)
    _write(writer, tail, padding, native)


def edit_shot(job, options, output, alignment, render, *, decode, device="cpu"):
    """Stream a shot through one automatic Task C pipeline with bounded history."""
    import av

    images, anchors = first_references(job)
    alpha = torch.linspace(0, torch.pi, OVERLAP).view(-1, 1, 1, 1)
    blend = (1 - alpha.cos()) / 2
    with av.open(job["source_video"]) as container, ExitStack() as stack:
        if not container.streams.video:
            raise ValueError("No video stream in source_video")
        stream = container.streams.video[0]
        fps = float(stream.average_rate or stream.guessed_rate or 24) / job.get(
            "frame_stride", 1
        )
        native = (stream.height, stream.width)
        size, padding, refs = prepare_references(options, images, native, alignment)
        timeline = windows(_source_frames(container, job), WINDOW, OVERLAP)
        _, chunk = next(timeline)
        if anchors and max(anchors) >= len(chunk):
            raise ValueError("Anchor beyond the end of the source")
        source = _pad_time(transform_frames(np.stack(chunk), size, padding))
        first, latent = render(
            dict(job, num_frames=len(source)),
            source,
            refs,
            anchors,
            fps,
            return_latent=True,
        )
        first = first[: len(chunk)]
        with video_writer(output, fps, native if padding else size) as writer:
            if len(first) < WINDOW:
                _write(writer, first, padding, native)
                return

            analysis = analyze_background(source, first)
            mode = analysis.strategy(job)
            print(
                f"{job['id']} background: {mode}, background motion "
                f"{analysis.background_motion:.1%}, shared motion {analysis.widespread_motion:.1%}",
                flush=True,
            )
            plate = refs[0] if mode == "plate" else None
            stabilizer = None
            if mode in ("plate", "stable"):
                anchor = refs[0] if job["task"] == "C" and anchors == [0] else None
                stabilizer = _BackgroundStabilizer(plate=plate, anchor=anchor)
                stabilizer.apply(first, blend, analysis)

            origin = None
            pair = first[[0, -1]]
            if mode != "rolling":
                if job["task"] == "C":
                    origin = (source[anchors[0]].clone(), refs[0])
                    if anchors[0] == 0:
                        pair[0] = refs[0]
                else:
                    origin = (source[0].clone(), first[0].clone())

            if mode == "dynamic":
                _write_dynamic(
                    job,
                    timeline,
                    source,
                    first,
                    latent,
                    pair,
                    analysis,
                    fps,
                    render,
                    decode,
                    size,
                    padding,
                    native,
                    writer,
                    blend,
                    device,
                )
                return
            output_tail = first[-OVERLAP:].clone()
            pending = output_tail
            _write(writer, first[:-OVERLAP], padding, native)
            del first, latent, chunk, source
            guides = None
            for start, chunk in timeline:
                if guides is None:
                    lookahead = stack.enter_context(av.open(job["source_video"]))
                    edits = _sparse_guides(
                        job, lookahead, size, padding, pair, origin, plate, fps, render
                    )
                    stack.callback(edits.close)
                    guides = enumerate(edits)
                count = len(chunk)
                source = _pad_time(transform_frames(np.stack(chunk), size, padding))
                current = dict(
                    job,
                    task="C",
                    prompt=_continuation_text(job),
                    num_frames=len(source),
                )
                refs, local = _continuation(pending, guides, start, count, plate)
                core = render(current, source, refs, local, fps)[:count]
                previous = pending
                # Keep uncorrected frames out of the encoder until after taking
                # the next Task C anchors. This avoids compounding drift.
                pending = core[-OVERLAP:].clone()
                if stabilizer is not None:
                    current_analysis = analyze_background(source[:count], core)
                core[:OVERLAP] = torch.lerp(previous, core[:OVERLAP], blend)
                if stabilizer is not None:
                    stabilizer.apply(core, blend, current_analysis)
                output_tail = core[-OVERLAP:].clone()
                _write(writer, core[:-OVERLAP], padding, native)
                del core, source
                print(f"{job['id']} processed {start + count} frames", flush=True)
            _write(writer, output_tail, padding, native)
