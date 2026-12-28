"""General behavior of the output-only motion and texture correction."""

import unittest

import torch

from pipelines.background import analyze_background
from pipelines.texture import DynamicTexture, _bands


class DynamicTextureTest(unittest.TestCase):
    def setUp(self):
        self.source = torch.full((49, 3, 48, 80), -0.9)
        t = torch.arange(49).reshape(-1, 1, 1, 1)
        x = torch.arange(80).reshape(1, 1, 1, -1)
        self.video = (0.26 * torch.sin(0.28 * (x - t))).expand_as(self.source).clone()

    def corrector(self, video):
        analysis = analyze_background(self.source, video)
        return DynamicTexture(video, analysis)

    def test_temporal_decomposition_and_static_regions(self):
        y = self.video[:, 0]
        torch.testing.assert_close(sum(_bands(y)), y - y.mean(0))
        still = self.video[:1].expand_as(self.video)
        engine = self.corrector(still)
        torch.testing.assert_close(engine.apply(self.source, self.video), self.video)

    def test_continuous_motion_rescales_both_ways_and_keeps_direction(self):
        engine = self.corrector(self.video)

        def motion(x):
            return (x[8:] - x[:-8]).abs().mean().item()

        for scale in (0.35, 2.0):
            current = self.video * scale
            before = current.clone()
            result = engine.apply(self.source, current)
            self.assertLess(
                abs(motion(result) - motion(self.video)),
                abs(motion(before) - motion(self.video)),
            )
            forward = (result[1:, :, :, 1:] - result[:-1, :, :, :-1]).abs().mean()
            backward = (result[1:, :, :, :-1] - result[:-1, :, :, 1:]).abs().mean()
            self.assertLess(forward, backward)
            torch.testing.assert_close(current, before)
            self.assertLessEqual(result.abs().max().item(), 1.0)

    def test_first_window_cannot_inject_a_trajectory_into_a_still_window(self):
        x = torch.arange(80)[None, None, None, :]
        t = torch.arange(49)[:, None, None, None]
        first = (((x - 3 * t) % 23 == 0).float() * 0.5 + 0.1).expand_as(self.video)
        engine = self.corrector(first)
        empty = torch.zeros_like(self.video)
        torch.testing.assert_close(engine.apply(self.source, empty), empty)
        flat = first[:1].expand_as(first)
        torch.testing.assert_close(engine.apply(self.source, flat), flat)
        # Reversing the first edit preserves all amplitude statistics.
        # Transferring a time-indexed signal would change the result.
        reverse = self.corrector(first.flip(0))
        current = self.video * 0.35
        torch.testing.assert_close(
            engine.apply(self.source, current), reverse.apply(self.source, current)
        )

    def test_original_motion_protection_and_short_or_unstable_windows(self):
        engine = self.corrector(self.video)
        current = self.video * 0.5
        src = self.source.clone()
        src[1::2, :, :, :30] = 0.9
        out = engine.apply(src, current)
        torch.testing.assert_close(out[..., :24], current[..., :24])
        self.assertGreater(
            (out[..., 56:] - current[..., 56:]).abs().mean().item(), 0.001
        )
        src[1::2] = 0.9
        self.assertIs(engine.apply(src, current), current)
        for n in (10, 16, 17, 41, 49):
            tail = current[:n]
            out = engine.apply(self.source[:n], tail)
            self.assertEqual(out.shape, tail.shape)
            self.assertTrue(torch.isfinite(out).all())
            if n < 17:
                self.assertIs(out, tail)
