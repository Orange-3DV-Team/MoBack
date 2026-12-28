"""Prepare pixel-aligned source clips and reference images for video editing."""

import math
import os

import numpy as np
import torch
import torchvision.transforms.functional as TF
from PIL import Image

from .video import read_video_frames, video_reader

SPATIAL_SIZE_POLICY = "joint_log_area_aspect_no_upscale_v2"


def compute_pixel_alignment(vae_spatial_compression_ratio, dit_patch_size):
    compression = int(vae_spatial_compression_ratio)
    patch_size = tuple(int(value) for value in dit_patch_size)
    if compression < 1:
        raise ValueError(
            f"VAE spatial_compression_ratio must be positive, got {vae_spatial_compression_ratio!r}"
        )
    if len(patch_size) != 3 or any(value < 1 for value in patch_size):
        raise ValueError(
            f"DiT patch_size must contain three positive integers, got {dit_patch_size!r}"
        )
    return compression * patch_size[1], compression * patch_size[2]


def normalize_spatial_alignment(spatial_alignment):
    if isinstance(spatial_alignment, int):
        alignment = (spatial_alignment, spatial_alignment)
    else:
        alignment = tuple(int(value) for value in spatial_alignment)
    if len(alignment) != 2 or any(value < 1 for value in alignment):
        raise ValueError(
            f"spatial_alignment must contain two positive integers, got {spatial_alignment!r}"
        )
    return alignment


def select_aligned_output_size(
    height,
    width,
    target_pixel_area,
    spatial_alignment,
):
    """Select a nearby aligned size without upscaling the source frame.

    The ideal continuous size preserves the input aspect ratio at the requested
    pixel area, while its resize scale is capped at one so smaller inputs retain
    their native scale. Only a fixed 5x5 neighborhood of aligned sizes is
    evaluated. The score combines log aspect distortion with log isotropic-scale
    error, so choosing a sharper aspect match cannot silently move far away from
    the effective compute target. Candidate height and width are both bounded by
    the corresponding input dimension, making the no-upscale contract explicit.
    """
    height = int(height)
    width = int(width)
    target_pixel_area = int(target_pixel_area)
    if height < 1 or width < 1 or target_pixel_area < 1:
        raise ValueError(
            "height, width and target_pixel_area must be positive, got "
            f"height={height}, width={width}, area={target_pixel_area}"
        )
    alignment_height, alignment_width = normalize_spatial_alignment(spatial_alignment)
    input_pixel_area = height * width
    effective_target_area = min(target_pixel_area, input_pixel_area)
    scale = math.sqrt(effective_target_area / float(input_pixel_area))
    ideal_height = height * scale
    ideal_width = width * scale
    if ideal_height < alignment_height or ideal_width < alignment_width:
        raise ValueError(
            "The input resolution cannot be represented at the effective pixel "
            "area and spatial alignment without upscaling a side: "
            f"input={(height, width)}, requested_area={target_pixel_area}, "
            f"effective_area={effective_target_area}, "
            f"alignment={(alignment_height, alignment_width)}"
        )
    center_height_units = max(1, round(ideal_height / alignment_height))
    center_width_units = max(1, round(ideal_width / alignment_width))
    height_units = range(max(1, center_height_units - 2), center_height_units + 3)
    width_units = range(max(1, center_width_units - 2), center_width_units + 3)
    input_aspect = width / float(height)
    maximum_area = (
        math.ceil(ideal_height / alignment_height)
        * alignment_height
        * math.ceil(ideal_width / alignment_width)
        * alignment_width
    )

    candidates = []
    for height_unit in height_units:
        candidate_height = height_unit * alignment_height
        for width_unit in width_units:
            candidate_width = width_unit * alignment_width
            if candidate_height > height or candidate_width > width:
                continue
            candidate_area = candidate_height * candidate_width
            if candidate_area > maximum_area:
                continue
            candidate_aspect = candidate_width / float(candidate_height)
            aspect_error = abs(math.log(candidate_aspect / input_aspect))
            isotropic_scale_error = 0.5 * abs(
                math.log(candidate_area / float(effective_target_area))
            )
            joint_error = math.hypot(aspect_error, isotropic_scale_error)
            candidates.append(
                (
                    joint_error,
                    aspect_error,
                    isotropic_scale_error,
                    candidate_height,
                    candidate_width,
                )
            )
    _, _, _, output_height, output_width = min(candidates)
    return output_height, output_width


def normalize_reference_fields(values, context):
    plural_images = values.get("reference_images")
    plural_anchors = values.get("anchor_frame_indices")
    single_image = values.get("reference_image")
    single_anchor = values.get("anchor_frame_index")
    has_plural = plural_images is not None or plural_anchors is not None
    has_single = single_image is not None or single_anchor is not None
    if has_plural and has_single:
        raise ValueError(f"{context} mixes singular and plural reference fields")
    if has_plural:
        if not isinstance(plural_images, list) or not isinstance(plural_anchors, list):
            raise ValueError(f"{context} reference_images and anchor_frame_indices must be lists")
        images = [str(value) for value in plural_images]
        anchors = plural_anchors
    else:
        images = [single_image] if single_image is not None else []
        anchors = [single_anchor] if single_anchor is not None else []
    if len(images) != len(anchors) or not 0 <= len(images) <= 3:
        raise ValueError(f"{context} must contain matching reference/anchor lists of length 0..3")
    if any(not image for image in images):
        raise ValueError(f"{context} contains an empty reference path")
    normalized_anchors = []
    for anchor in anchors:
        if isinstance(anchor, bool) or not isinstance(anchor, int) or anchor < 0:
            raise ValueError(f"{context} anchors must be non-negative integers, got {anchors}")
        normalized_anchors.append(anchor)
    if len(set(normalized_anchors)) != len(normalized_anchors):
        raise ValueError(f"{context} anchors must be distinct")
    ordered = sorted(zip(normalized_anchors, images))
    return [image for _, image in ordered], [anchor for anchor, _ in ordered]


def choose_clip_indices(total_frames, anchor_frame_index, clip_start_frame, num_frames, stride):
    indices, local_indices, clip_start_frame = choose_clip_indices_for_anchors(
        total_frames,
        [anchor_frame_index],
        clip_start_frame,
        num_frames,
        stride,
    )
    return indices, local_indices[0], clip_start_frame


def choose_clip_indices_for_anchors(
    total_frames,
    anchor_frame_indices,
    clip_start_frame,
    num_frames,
    stride,
):
    if num_frames < 1 or (num_frames - 1) % 4 != 0:
        raise ValueError(f"num_frames must be 4n+1, got {num_frames}")
    if stride < 1:
        raise ValueError("frame_stride must be positive")
    anchors = [int(value) for value in anchor_frame_indices]
    if len(set(anchors)) != len(anchors):
        raise ValueError("anchor_frame_indices must be a distinct list")
    if any(anchor < 0 or anchor >= total_frames for anchor in anchors):
        raise ValueError(f"anchor_frame_indices={anchors} must lie inside [0, {total_frames})")
    required_span = (num_frames - 1) * stride + 1
    if total_frames < required_span:
        raise ValueError(
            f"Source contains {total_frames} frames but inference requires {required_span}"
        )

    if not anchors:
        clip_start_frame = 0 if clip_start_frame is None else int(clip_start_frame)
        if clip_start_frame < 0 or clip_start_frame + required_span > total_frames:
            raise ValueError(
                f"clip_start_frame={clip_start_frame} cannot fit {num_frames} frames "
                f"with stride={stride} inside a {total_frames}-frame video"
            )
    elif clip_start_frame is None:
        valid_starts = []
        for first_local_index in range(num_frames):
            candidate_start = anchors[0] - first_local_index * stride
            if candidate_start < 0 or candidate_start + required_span > total_frames:
                continue
            offsets = [anchor - candidate_start for anchor in anchors]
            if all(0 <= offset < required_span and offset % stride == 0 for offset in offsets):
                valid_starts.append(candidate_start)
        if not valid_starts:
            raise ValueError(
                f"Cannot construct a {num_frames}-frame stride-{stride} clip "
                f"containing anchors {anchors}"
            )
        center = (num_frames - 1) / 2.0
        clip_start_frame = min(
            valid_starts,
            key=lambda start: abs(
                sum((anchor - start) / stride for anchor in anchors) / len(anchors) - center
            ),
        )
    else:
        if clip_start_frame < 0 or clip_start_frame + required_span > total_frames:
            raise ValueError(
                f"clip_start_frame={clip_start_frame} cannot fit {num_frames} frames "
                f"with stride={stride} inside a {total_frames}-frame video"
            )
        offsets = [anchor - clip_start_frame for anchor in anchors]
        if any(offset < 0 or offset % stride != 0 for offset in offsets):
            raise ValueError("An anchor does not lie on the requested sampled frame grid")
        if any(offset // stride >= num_frames for offset in offsets):
            raise ValueError("An anchor lies outside the requested inference clip")

    indices = clip_start_frame + np.arange(num_frames, dtype=np.int64) * stride
    local_indices = [int((anchor - clip_start_frame) // stride) for anchor in anchors]
    return indices, local_indices, int(clip_start_frame)


def compute_output_size(
    height,
    width,
    resolution,
    spatial_alignment,
):
    mode = resolution["mode"]
    if mode == "original":
        alignment_height, alignment_width = map(int, spatial_alignment)
        aligned_height = (
            (int(height) + alignment_height - 1) // alignment_height
        ) * alignment_height
        aligned_width = ((int(width) + alignment_width - 1) // alignment_width) * alignment_width
        return aligned_height, aligned_width
    if mode == "legacy_area":
        return select_aligned_output_size(
            height,
            width,
            int(resolution["sample_area"])
            if "sample_area" in resolution
            else int(resolution["sample_size"]) ** 2,
            spatial_alignment,
        )
    alignment_height, alignment_width = map(int, spatial_alignment)
    if mode == "fixed":
        output_height = int(resolution["height"])
        output_width = int(resolution["width"])
        if output_height % alignment_height or output_width % alignment_width:
            raise ValueError(
                "Fixed resolution must be divisible by the model spatial alignment "
                f"{spatial_alignment}, got {(output_height, output_width)}"
            )
        return output_height, output_width
    max_side = int(resolution["max_side"])
    if max_side < max(alignment_height, alignment_width):
        raise ValueError(
            f"max_side must be at least the model spatial alignment {spatial_alignment}"
        )
    scale = min(1.0, max_side / max(int(height), int(width)))
    scaled_height = max(1, round(int(height) * scale))
    scaled_width = max(1, round(int(width) * scale))
    output_height = max(
        alignment_height,
        round(scaled_height / alignment_height) * alignment_height,
    )
    output_width = max(
        alignment_width,
        round(scaled_width / alignment_width) * alignment_width,
    )
    if output_height > max_side or output_width > max_side:
        reduction = min(max_side / output_height, max_side / output_width)
        output_height = max(
            alignment_height,
            math.floor(output_height * reduction / alignment_height) * alignment_height,
        )
        output_width = max(
            alignment_width,
            math.floor(output_width * reduction / alignment_width) * alignment_width,
        )
    return output_height, output_width


def resolution_policy(mode):
    return {
        "original": "source_native_pad_to_alignment_crop_v1",
        "max_side": "max_side_aligned_aspect_v1",
        "fixed": "fixed_resize_v1",
        "legacy_area": SPATIAL_SIZE_POLICY,
    }[mode]


def resolve_resolution(values, fallback):
    mode = values.get("resolution_mode", getattr(fallback, "resolution_mode", None))
    sample_area = values.get("sample_area", getattr(fallback, "sample_area", None))
    if sample_area is not None:
        if mode is not None or values.get(
            "preserve_source_resolution", fallback.preserve_source_resolution
        ):
            raise ValueError("sample_area cannot be combined with another resolution mode")
        if int(sample_area) < 1:
            raise ValueError("sample_area must be positive")
        return {"mode": "legacy_area", "sample_area": int(sample_area)}
    if mode is None:
        if bool(values.get("preserve_source_resolution", fallback.preserve_source_resolution)):
            return {"mode": "original"}
        return {
            "mode": "legacy_area",
            "sample_size": int(values.get("sample_size", fallback.sample_size)),
        }
    if mode == "original":
        resolution = {"mode": mode}
    elif mode == "max_side":
        resolution = {
            "mode": mode,
            "max_side": int(values.get("resolution_max_side", fallback.resolution_max_side)),
        }
    else:
        resolution = {
            "mode": mode,
            "height": int(values.get("resolution_height", fallback.resolution_height)),
            "width": int(values.get("resolution_width", fallback.resolution_width)),
        }
    if any(value < 1 for key, value in resolution.items() if key != "mode"):
        raise ValueError(f"Resolution values must be positive: {resolution}")
    return resolution


def resolve_pipeline_spatial_alignment(pipeline):
    """Return the pixel grid satisfying both DiT and pipeline conditioning."""
    vae_spatial_compression_ratio = int(pipeline.vae.config.spatial_compression_ratio)
    dit_alignment = compute_pixel_alignment(
        vae_spatial_compression_ratio,
        pipeline.transformer.patch_size,
    )
    visual_alignment = getattr(
        pipeline,
        "visual_input_spatial_alignment",
        dit_alignment,
    )
    if isinstance(visual_alignment, int):
        visual_alignment = (visual_alignment, visual_alignment)
    visual_alignment = tuple(int(value) for value in visual_alignment)
    if len(visual_alignment) != 2 or any(value < 1 for value in visual_alignment):
        raise ValueError(
            "Pipeline visual_input_spatial_alignment must contain two positive "
            f"integers, got {visual_alignment!r}"
        )
    return tuple(
        math.lcm(int(dit_value), int(visual_value))
        for dit_value, visual_value in zip(dit_alignment, visual_alignment)
    )


def symmetric_padding(input_size, output_size):
    input_height, input_width = map(int, input_size)
    output_height, output_width = map(int, output_size)
    if output_height < input_height or output_width < input_width:
        raise ValueError(f"Padding target {output_size} is smaller than input {input_size}")
    height_delta = output_height - input_height
    width_delta = output_width - input_width
    top = height_delta // 2
    bottom = height_delta - top
    left = width_delta // 2
    right = width_delta - left
    return left, right, top, bottom


def transform_frames(frames, output_size, padding=None):
    tensor = torch.from_numpy(frames).permute(0, 3, 1, 2).float().div_(255.0)
    if padding is None:
        tensor = TF.resize(tensor, list(output_size), antialias=True)
    elif any(padding):
        left, right, top, bottom = padding
        tensor = torch.nn.functional.pad(
            tensor,
            (left, right, top, bottom),
            mode="replicate",
        )
    return tensor.mul_(2.0).sub_(1.0)


def load_inputs(args, spatial_alignment):
    if not os.path.isfile(args.source_video):
        raise FileNotFoundError(f"Source video does not exist: {args.source_video}")
    reference_images, anchor_frame_indices = normalize_reference_fields(
        {
            "reference_images": args.reference_images,
            "anchor_frame_indices": args.anchor_frame_indices,
        },
        "inference arguments",
    )
    for reference_image in reference_images:
        if not os.path.isfile(reference_image):
            raise FileNotFoundError(f"Reference image does not exist: {reference_image}")

    with video_reader(args.source_video) as reader:
        total_frames = len(reader)
        source_fps = float(reader.get_avg_fps())
        indices, anchor_local_indices, clip_start_frame = choose_clip_indices_for_anchors(
            total_frames=total_frames,
            anchor_frame_indices=anchor_frame_indices,
            clip_start_frame=args.clip_start_frame,
            num_frames=args.num_frames,
            stride=args.frame_stride,
        )
        source_frames = read_video_frames(
            reader,
            indices,
            total_frames,
            args.source_video,
        )

    original_size = source_frames.shape[1:3]
    output_size, padding, reference_tensor = prepare_references(
        args, reference_images, original_size, spatial_alignment
    )
    source_tensor = transform_frames(source_frames, output_size, padding)
    return (
        source_tensor.permute(1, 0, 2, 3).unsqueeze(0),
        reference_tensor.unsqueeze(0),
        anchor_local_indices,
        anchor_frame_indices,
        clip_start_frame,
        source_fps,
        output_size,
        tuple(map(int, original_size)),
        padding,
    )


def prepare_references(args, reference_images, original_size, spatial_alignment):
    reference_frames = []
    for reference_image in reference_images:
        with Image.open(reference_image) as image:
            reference_frame = np.asarray(image.convert("RGB")).copy()
        if reference_frame.shape[:2] != original_size:
            raise ValueError(
                "Pixel-aligned inference requires every reference and source to "
                "have the same original resolution, got "
                f"reference={reference_frame.shape[:2]}, "
                f"source={original_size}"
            )
        reference_frames.append(reference_frame)

    resolution = resolve_resolution(vars(args), args)
    output_size = compute_output_size(
        *original_size,
        resolution,
        spatial_alignment,
    )
    padding = (
        symmetric_padding(original_size, output_size) if resolution["mode"] == "original" else None
    )
    reference_tensor = (
        torch.empty((0, 3, *output_size))
        if not reference_frames
        else transform_frames(np.stack(reference_frames), output_size, padding)
    )
    return output_size, padding, reference_tensor
