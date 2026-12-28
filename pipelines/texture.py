"""CPU output correction for dynamic shots. Statistics exclude temporal padding."""

import torch
import torch.nn.functional as F

from .background import analyze_background, motion_weights


def _luma(video):
    # Use 8-bit levels about zero, matching the units of the motion analysis.
    return (video[:, 0] * 0.299 + video[:, 1] * 0.587 + video[:, 2] * 0.114) * 127.5


def _smooth_time(y, radius):
    """Centered mean truncated at either end, without circular padding."""
    index = torch.arange(len(y))
    lo = (index - radius).clamp_min(0)
    hi = (index + radius + 1).clamp_max(len(y))
    sums = torch.cat((torch.zeros_like(y[:1]), y.cumsum(0)))
    return (sums[hi] - sums[lo]) / (hi - lo)[:, None, None]


def _bands(y):
    short = _smooth_time(y, 2)
    long = _smooth_time(y, 6)
    return y - short, short - long, long - y.mean(0)


def _detail(y):
    return y - F.avg_pool2d(y, 3, 1, 1, count_include_pad=False)


class DynamicTexture:
    """Match temporal bands to the first edit without changing Task C's references."""

    def __init__(self, first, analysis):
        self.protected = analysis.protected
        self.tile = max(2, min(first.shape[-2:]) // 16)
        self.size = first.shape[-2:]
        y = _luma(first)
        self.energy = [self._level(band) for band in _bands(y)]
        self.detail = self._level(_detail(y))
        self.motion = self._level(y[8:] - y[:-8])
        self.speed = self._level(y[1:] - y[:-1])

    def _pixels(self, grid):
        return F.interpolate(
            grid[None], self.size, mode="bilinear", align_corners=False
        )[0]

    def _level(self, values):
        grid = F.avg_pool2d(
            values.abs().mean(0, keepdim=True), self.tile, ceil_mode=True
        )
        return F.avg_pool2d(grid, 3, 1, 1, count_include_pad=False)

    def apply(self, source, video):
        """Correct one decoded window before blending. No padded frames enter the statistics."""
        if len(video) < 17:
            return video
        other = analyze_background(source, video)
        if other.unstable:
            return video
        protected = torch.maximum(self.protected, other.protected)
        safe = motion_weights(1 - protected, source)
        mask = self._pixels(safe) * self._pixels(((self.motion - 1) / 2).clamp(0, 1))
        y = _luma(video)
        correction = torch.zeros_like(y)
        for band, target in zip(_bands(y), self.energy):
            ratio = (target + 1) / (self._level(band) + 1)
            correction += self._pixels(ratio.clamp(0.35, 2.0) - 1) * band
        correction.clamp_(-18, 18)
        # Correct the amplitude of fast fluctuations where the current
        # window already contains spatially supported changes.
        adjusted = y + mask * correction
        speed = self._level(adjusted[1:] - adjusted[:-1])
        gain = ((self.speed + 0.5) / (speed + 0.5) - 1).clamp(-0.35, 1.25)
        fast = adjusted - _smooth_time(adjusted, 2)
        coherent = F.avg_pool2d(fast, 3, 1, 1, count_include_pad=False)
        correction += self._pixels(gain) * coherent.clamp(-20, 20)

        # Recheck long-lag motion after restoring fast changes. Dampen excess
        # slow drift without low-pass filtering the whole video.
        adjusted = y + mask * correction
        motion = self._level(adjusted[8:] - adjusted[:-8])
        gain = ((self.motion + 0.5) / (motion + 0.5)).clamp(0.3, 1) - 1
        smooth = _smooth_time(adjusted, 2)
        correction += (self._pixels(gain) * (smooth - smooth.mean(0))).clamp(-20, 20)

        # Re-evaluate the remaining low spatial frequencies after clipping.
        adjusted = y + mask * correction
        motion = self._level(adjusted[8:] - adjusted[:-8])
        gain = ((self.motion + 1) / (motion + 1) - 1).clamp(-0.45, 0.25)
        coarse = F.avg_pool2d(
            _smooth_time(adjusted, 2), 5, 1, 2, count_include_pad=False
        )
        extra = self._pixels(gain) * (coarse - coarse.mean(0)).clamp(-80, 80)
        extra = mask.sqrt() * extra
        adjusted += extra

        # Restore local contrast lost by the time-domain correction.
        fine = _detail(adjusted)
        target = torch.maximum(self.detail, self._level(_detail(y)))
        gain = ((target + 0.25) / (self._level(fine) + 0.25) - 1).clamp(0, 0.9)
        correction += self._pixels(gain) * fine.clamp(-20, 20)
        correction = correction * mask + extra
        return (video + correction[:, None] / 127.5).clamp_(-1, 1)
