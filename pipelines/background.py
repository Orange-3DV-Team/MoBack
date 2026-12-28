"""Source-aware background analysis on the CPU, in the aligned output coordinates."""

from dataclasses import dataclass

import torch
import torch.nn.functional as F


@dataclass
class BackgroundAnalysis:
    protected: torch.Tensor
    background_motion: float
    widespread_motion: float
    activity: torch.Tensor

    @property
    def unstable(self):
        # Widespread changes in both clips make fixed coordinates unreliable.
        return self.widespread_motion > 0.5

    def strategy(self, job):
        if self.unstable:
            return "rolling"
        if self.background_motion > 0.1:
            return "dynamic"
        if job["task"] == "B" and len(job["reference_images"]) == 1:
            return "plate"
        return "stable"


def _smooth(x):
    return F.avg_pool2d(x, 7, 1, 3, count_include_pad=False)


def _agreement(x, y):
    """Local normalized correlation over space and time, ignoring flat/noisy patches."""
    energies = torch.stack([(x * x).mean(0), (y * y).mean(0), (x * y).mean(0)])
    xx, yy, xy = F.avg_pool2d(energies, 11, 1, 5, count_include_pad=False).unbind()
    return xy / (xx.clamp_min(4) * yy.clamp_min(4)).sqrt()


def analyze_background(source, video):
    """Find retained shapes and motion even under relighting, without a subject class."""
    # Average RGB in 8-bit units. Use the same grid for the two aligned real clips.
    tile = max(1, round(min(video.shape[-2:]) / 160))

    def reduce(clip):
        return F.avg_pool2d(clip, tile, ceil_mode=True) * 127.5

    a, b = reduce(source), reduce(video)
    x, y = a.mean(1), b.mean(1)
    # High-pass features retain stationary detail. Temporal features also catch
    # moving silhouettes whose local contrast changes against a new background.
    spatial = _agreement(x - _smooth(x), y - _smooth(y))
    dx, dy = x - x.mean(0), y - y.mean(0)
    lag = min(4, len(x) - 1)
    temporal = spatial
    if lag:
        temporal = _agreement(x[lag:] - x[:-lag], y[lag:] - y[:-lag]).abs()
    # Require neighbourhood support before dilating. A single accidental
    # edge or colour match between unrelated backgrounds is common.
    retained = torch.maximum(_smooth(spatial[None])[0], temporal)
    retained = ((retained - 0.55) / 0.22).clamp(0, 1)[None]
    similar = _smooth((a - b).abs().mean((0, 1))[None])
    retained = torch.maximum(retained, ((14 - similar) / 5).clamp(0, 1))
    retained = (_smooth(retained) * 2.5 - 0.3).clamp(0, 1)
    # Extend the guard into low-texture interiors and around edges, then feather.
    protected = _smooth(F.max_pool2d(retained, 11, 1, 5))
    before = dx.square().mean(0).sqrt()
    after = dy.square().mean(0).sqrt()
    new = (after > 10) & (protected < 0.5)
    widespread = (after > 10) & (before > 10)
    activity = _smooth(((after[None] - 6) / 12).clamp(0, 1)) * (1 - protected)
    return BackgroundAnalysis(
        protected, new.float().mean().item(), widespread.float().mean().item(), activity
    )


def motion_weights(activity, source):
    """Fade out motion guidance wherever this source window is already moving."""
    tile = max(1, round(min(source.shape[-2:]) / 160))
    rgb = F.avg_pool2d(source, tile, ceil_mode=True)
    variation = rgb.std(dim=0, correction=0).mean(0, keepdim=True) * 127.5
    guard = F.max_pool2d(((variation - 8) / 18).clamp(0, 1), 7, 1, 3)
    return _smooth(activity * (1 - guard))


def guide_motion(latent, velocity, sigma, weights, overlap):
    """Increase temporal contrast in the clean estimate, never in the initial noise."""
    # The causal VAE has one single-frame slot followed by groups of four.
    # Leave every slot touching the incoming overlap unchanged.
    start = 1 + (overlap + 2) // 4
    if latent.shape[2] - start < 2:
        return velocity
    clean = latent[:, :, start:] - sigma * velocity[:, :, start:]
    residual = clean - clean.mean(dim=2, keepdim=True)
    mask = F.interpolate(weights[None], clean.shape[-2:], mode="area").unsqueeze(2)
    # Negative half-Laplacian with zero endpoint flux. Each difference
    # enters twice with opposite signs, including in a two-slot tail.
    diff = clean[:, :, 1:] - clean[:, :, :-1]
    fast = 0.5 * (F.pad(diff, (0, 0, 0, 0, 1, 0)) - F.pad(diff, (0, 0, 0, 0, 0, 1)))
    # Balance fast changes against overall variation in this prediction.
    # A constant estimate has zero correction, even on an active tile.
    power = residual.square().mean((1, 2), keepdim=True)
    fast_power = fast.square().mean((1, 2), keepdim=True)
    scale = (power / (fast_power + 1e-4)).sqrt().clamp(0.5, 2)
    update = 0.45 * residual + 0.65 * scale * fast
    guided = velocity.clone()
    guided[:, :, start:] -= mask.sqrt() * update / sigma
    return guided
