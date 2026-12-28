"""Local motion consistency for dynamic shots, independent of the model references."""

import torch
import torch.nn.functional as F

from .texture import _detail, _luma


def _trajectory(clip):
    """Estimate a velocity at the current pose from both adjacent frames."""
    # Quarter resolution reduces the search to 81 offsets within 16 pixels.
    small = F.avg_pool2d(clip, 4, 4)
    h, w = small.shape[-2:]
    past, now, future = small[:-2], small[1:-1], small[2:]
    left = F.pad(past, (4,) * 4, mode="replicate")
    right = F.pad(future, (4,) * 4, mode="replicate")
    costs = []
    for dy in range(-4, 5):
        for dx in range(-4, 5):
            # Seek corresponding points, including the middle observation to
            # reject unrelated matches between the two neighbouring frames.
            a = left[:, :, 4 - dy : 4 - dy + h, 4 - dx : 4 - dx + w]
            b = right[:, :, 4 + dy : 4 + dy + h, 4 + dx : 4 + dx + w]
            err = (a - b).abs() + 0.5 * ((a - now).abs() + (b - now).abs())
            costs.append(err.mean(1) + 0.003 * (dx * dx + dy * dy))
    cost = F.avg_pool2d(torch.stack(costs, 1), 3, 1, 1, count_include_pad=False)
    field = cost.argmin(dim=1)
    uv = torch.stack((field % 9 - 4, field // 9 - 4), dim=1).float()
    height, width = clip.shape[-2:]
    uv = F.interpolate(uv, (height, width), mode="bilinear", align_corners=False)
    offset = 4 * uv.permute(0, 2, 3, 1)
    y, x = torch.meshgrid(
        torch.arange(height, device=clip.device),
        torch.arange(width, device=clip.device),
        indexing="ij",
    )
    scale = clip.new_tensor([2 / width, 2 / height])
    grid = (torch.stack((x, y), -1) + 0.5) * scale - 1

    def warp(frames, step):
        return F.grid_sample(
            frames, grid + step * scale, align_corners=False, padding_mode="border"
        )

    a, b = warp(clip[:-2], -offset), warp(clip[2:], offset)
    current = clip[1:-1]
    # Limit the influence of inconsistent histories, e.g. at an occlusion.
    residual = (a + b) * 0.5 - current
    strength = 0.68 / (1 + ((a - b).abs().mean(1, True) / 0.23).square())
    # A near-zero field on fine moving texture acts like a temporal blur.
    # Give it little weight unless matching improves agreement, or an
    # appearance change has support over a whole patch.
    def mismatch(p, q):
        return F.avg_pool2d(
            (p - q).abs().mean(1, True), 9, 1, 4, count_include_pad=False
        )

    raw = mismatch(clip[:-2], clip[2:])
    fit = mismatch(a, b)
    gain = (raw - fit) / (raw + 0.01)
    strength *= torch.maximum(2 * gain, raw / 0.23).clamp(0.1, 1)
    return (current + strength * residual.clamp(-0.25, 0.25)).clamp(-1, 1)


def _recover(source, video, filtered):
    """Keep source-aligned motion and restore local luma detail under relighting."""
    lum = torch.stack((_luma(source), _luma(video)))
    a, b = lum - F.avg_pool2d(lum, 9, 1, 4, count_include_pad=False)
    energy = F.avg_pool2d(
        torch.stack((a * a, b * b, a * b)), 13, 4, 6, count_include_pad=False
    )
    xx, yy, xy = energy.unbind()
    scale = ((yy + 4) / (xx + 4)).sqrt()
    corr = xy / (xx.clamp_min(6) * yy.clamp_min(6)).sqrt()
    gate = ((corr - 0.34) / 0.38).clamp(0, 1) * ((scale - 0.15) / 0.35).clamp(0, 1)

    def up(z):
        return F.interpolate(
            z[None], a.shape[-2:], mode="bilinear", align_corners=False
        )[0]

    gate = up(gate)
    change = (up(scale.clamp(0.72, 1.85)) * a - b).clamp(-25, 25) * gate
    out = torch.lerp(filtered, video, gate[:, None])
    boost = 0.16 * _detail(_luma(out)).clamp(-16, 16) * (1 - gate)
    return (out + ((0.90 * change + boost) / 127.5)[:, None]).clamp_(-1, 1)


def follow_motion(frames, source, device):
    """Return the interior frames. The caller provides a one-frame halo at each end."""
    pixels = frames.size(-2) * frames.size(-1)
    batch = max(1, min(8, 8 * 640 * 352 // pixels))
    output = []
    with torch.autocast(torch.device(device).type, enabled=False):
        for i in range(0, len(frames) - 2, batch):
            clip = frames[i : i + batch + 2].to(device)
            original = source[i + 1 : i + len(clip) - 1].to(device)
            result = _recover(original, clip[1:-1], _trajectory(clip))
            output.append(result.cpu())
    return torch.cat(output)
