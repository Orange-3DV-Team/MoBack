"""Synthetic, aligned source/edit pairs. No checkpoints or subject coordinates in inference."""

import unittest
from unittest.mock import Mock, patch

import torch

from pipelines.background import (
    analyze_background,
    guide_motion,
    motion_weights,
)
from pipelines.long_video import _BackgroundStabilizer
from pipelines.sampler import LightX2VFourStep
from pipelines.turbo import _condition, _sample


class BackgroundTest(unittest.TestCase):
    def test_shared_motion_follows_one_noise_path_through_both_experts(self):
        noise = torch.arange(13).float().reshape(1, 1, 13, 1, 1)
        x = noise.clone()
        eps = noise[:, :, 1:3]
        clean = torch.full_like(eps, -2.0)
        state = {
            "latent": x,
            "context": torch.zeros(1),
            "visual": {},
            "shared": (clean, eps),
        }
        model = Mock(return_value=torch.zeros_like(x))
        scheduler = LightX2VFourStep("cpu")
        for steps in [(0, 1), (2, 3)]:
            state["latent"] = _sample(model, state, scheduler, steps, "cpu")
        for i, call in enumerate(model.call_args_list):
            sigma = scheduler.sigmas[i]
            expected = (1 - sigma) * clean + sigma * eps
            torch.testing.assert_close(call.args[0][:, :, 1:3], expected.bfloat16())
        torch.testing.assert_close(x, noise)
        torch.testing.assert_close(state["latent"][:, :, :1], noise[:, :, :1])
        torch.testing.assert_close(state["latent"][:, :, 3:], noise[:, :, 3:])
        # The last prediction is free. A hard reset after sampling causes a cut.
        torch.testing.assert_close(state["latent"][:, :, 1:3], expected)

    def test_dynamic_conditioning_switches_text_video_only(self):
        pixels = torch.randn(1, 17, 3, 16, 16)
        refs = pixels[:, [8, 16]]
        keys = torch.tensor([[8, 16]])
        state = {
            "job": {
                "forecast": "Flow downhill",
                "prompt": "Continue",
            },
            "pixels": pixels,
            "refs": refs,
            "anchor_tensor": keys,
            "kinds": torch.ones_like(keys),
            "fps": 24,
            "latent": torch.zeros(1, 4, 5, 2, 2),
            "motion": torch.ones(1, 4, 4),
            "visual": {"reference_latents": torch.randn(1, 4, 2, 2, 2)},
        }
        query = Mock(side_effect=[torch.ones(1, 2), torch.zeros(1, 2)])
        state["motion_context"] = _condition(query, state, forecast=True)
        state["context"] = _condition(query, state)
        early, late = query.call_args_list
        self.assertEqual(early.args[0], ["Flow downhill"])
        self.assertEqual(late.args[0], ["Continue"])
        for call in (early, late):
            self.assertIs(call.kwargs["source_videos"], pixels)
        for key in ("reference_images", "anchor_pixel_indices", "reference_kind_ids"):
            self.assertEqual(early.kwargs[key].shape[1], 0)
            self.assertEqual(late.kwargs[key].shape[1], 2)
        self.assertIs(late.kwargs["reference_images"], refs)
        model = Mock(return_value=torch.zeros_like(state["latent"]))
        scheduler = LightX2VFourStep("cpu")
        for steps in [(0, 1), (2, 3)]:
            state["latent"] = _sample(model, state, scheduler, steps, "cpu")
        for index, call in enumerate(model.call_args_list):
            self.assertEqual(call.args[2][0][0].item(), float(index < 2))
            self.assertIs(
                call.kwargs["reference_latents"], state["visual"]["reference_latents"]
            )
        self.assertEqual(model.call_count, 4)

    def test_guide_uses_current_temporal_innovations_and_cannot_animate_a_flat_tile(
        self,
    ):
        # Same overall variance. Rapid changes should receive more emphasis.
        slow = torch.tensor([-1, -1, -1, -1, 1, 1, 1, 1])
        fast = torch.tensor([-1, 1] * 4)
        clean = torch.stack([slow, fast, torch.ones_like(slow)], 1).float()
        clean = torch.cat([clean[:3], clean])[None, None, :, None, :]
        weights = torch.ones(1, 1, 3)
        result = clean - guide_motion(clean, torch.zeros_like(clean), 1, weights, 9)
        torch.testing.assert_close(result[..., 2], clean[..., 2])
        torch.testing.assert_close(result[:, :, :3], clean[:, :, :3])
        torch.testing.assert_close(result.mean(2), clean.mean(2))
        change = (result - clean).abs().mean(dim=(0, 1, 2, 3))
        self.assertGreater(change[1], change[0])

    def test_motion_guidance_skips_the_final_step_and_regular_jobs(self):
        state = {
            "latent": torch.arange(6, dtype=torch.float32).view(1, 1, 6, 1, 1),
            "visual": {},
            "context": torch.zeros(1),
        }
        model = Mock(return_value=torch.zeros_like(state["latent"]))
        with patch("pipelines.background.guide_motion", wraps=guide_motion) as guide:
            regular = _sample(model, state, LightX2VFourStep("cpu"), range(4), "cpu")
            guide.assert_not_called()
            torch.testing.assert_close(regular, state["latent"])
            scheduler = LightX2VFourStep("cpu")
            guided = dict(state, motion=torch.ones(1, 4, 4))
            for steps in [(0, 1), (2, 3)]:
                guided["latent"] = _sample(model, guided, scheduler, steps, "cpu")
            self.assertEqual(
                [c.args[2] for c in guide.call_args_list], scheduler.sigmas[:3].tolist()
            )
            self.assertEqual(model.call_count, 8)
            torch.testing.assert_close(regular[:, :, :3], guided["latent"][:, :, :3])
            self.assertGreater(guided["latent"].std(), regular.std())

    def test_motion_guidance_preserves_noise_overlap_and_temporal_mean(self):
        generator = torch.Generator().manual_seed(41)
        latent = torch.randn(1, 4, 10, 8, 10, generator=generator)
        velocity = torch.randn(latent.shape, generator=generator)
        weights = torch.ones(1, 16, 20)
        weights[:, :, :10] = 0
        clean = latent - 0.8 * velocity
        result = latent - 0.8 * guide_motion(latent, velocity, 0.8, weights, 9)
        torch.testing.assert_close(result[:, :, :3], clean[:, :, :3])
        torch.testing.assert_close(result[..., :5], clean[..., :5])
        torch.testing.assert_close(result.mean(2), clean.mean(2))
        self.assertGreater(
            result[:, :, 3:, :, 5:].std(2).mean(), clean[:, :, 3:, :, 5:].std(2).mean()
        )
        # A short final window with a single new latent has no motion to amplify.
        torch.testing.assert_close(
            guide_motion(latent[:, :, :4], velocity[:, :, :4], 1, weights, 9),
            velocity[:, :, :4],
        )

    def test_new_source_movement_suppresses_motion_guidance(self):
        source = torch.zeros(17, 3, 64, 128)
        source[1::2, :, :, 64:] = 0.9
        field = motion_weights(torch.ones(1, 64, 128), source)
        self.assertEqual(field[..., :30].min(), 1)
        self.assertEqual(field[..., 90:].max(), 0)

    def test_anchor_refines_matching_static_detail_without_changing_subject(self):
        anchor = torch.full((3, 64, 128), 0.08)
        anchor[:, :, 88:] = 1.0
        guard = _BackgroundStabilizer(anchor=anchor)
        ramp = torch.tensor([0.0, 0.5, 1.0]).view(3, 1, 1, 1)
        source = torch.full((9, 3, 64, 128), -0.9)
        source[:, :, :, :32] = 0
        for _ in range(2):
            edited = torch.zeros_like(source)
            guard.apply(edited, ramp, analyze_background(source, edited))
        self.assertEqual(edited[..., :16].abs().max(), 0)
        self.assertEqual(edited[..., 100:].abs().max(), 0)
        self.assertAlmostEqual(edited[-1, 0, 32, 60].item(), 0.072, places=5)

    def test_relighting_and_motion_preserve_multiple_subjects(self):
        source = torch.full((17, 3, 96, 192), -0.85)
        video = torch.full_like(source, 0.55)
        # A motionless texture and a moving patch with reversed contrast.
        stripes = torch.arange(32) % 2 * 0.6
        source[:, :, 20:58, 14:46] = stripes - 0.45
        video[:, :, 20:58, 14:46] = stripes * 0.8 + 0.15
        for i, (original, edit) in enumerate(zip(source, video)):
            x = 112 + i * 3
            original[:, 45:76, x : x + 18] = 0.8
            edit[:, 45:76, x : x + 18] = -0.6

        mask = analyze_background(source, video).protected[0]
        self.assertGreater(mask[30:48, 20:40].min(), 0.99)
        self.assertGreater(mask[50:70, 116:170].mean(), 0.95)
        self.assertLess(mask[:, 72:90].max(), 0.01)
        mirrored = analyze_background(source.flip(-1), video.flip(-1))
        torch.testing.assert_close(mirrored.protected[0], mask.flip(-1))

    def test_excludes_both_footprints_and_preserves_real_background_correction(self):
        stabilizer = _BackgroundStabilizer()
        ramp = torch.tensor([0.0, 0.5, 1.0]).view(3, 1, 1, 1)
        source = torch.full((9, 3, 64, 192), -0.8)
        edit = torch.zeros_like(source)
        for i, x in enumerate([12, 136]):
            # Same colour as the edit only within a featureless subject.
            src = source.clone()
            src[..., x : x + 36] = 0.0
            current = edit + i * 0.04
            analysis = analyze_background(src, current)
            stabilizer.apply(current, ramp, analysis)
        for x in (28, 152):
            torch.testing.assert_close(
                current[..., x], torch.full_like(current[..., x], 0.04)
            )
        self.assertLess(current[-1, :, :, 90].mean(), 0.01)

    def test_strategy_depends_on_unmatched_motion_and_plate_availability(self):
        job = {"task": "B", "reference_images": ["one"]}
        source = torch.full((17, 3, 64, 96), -0.9)
        edit = torch.full_like(source, 0.6)
        still = analyze_background(source, edit)
        self.assertEqual(still.strategy(job), "plate")
        self.assertEqual(
            still.strategy(dict(job, reference_images=["one", "two"])), "stable"
        )
        edit[1::2, :, :, :32] = 0.1
        self.assertEqual(analyze_background(source, edit).strategy(job), "dynamic")
        source[1::2] = 0.1
        edit[1::2] = 0.25
        self.assertEqual(analyze_background(source, edit).strategy(job), "rolling")

    def test_plate_matches_only_similar_background_and_first_edit_is_unchanged(self):
        plate = torch.full((3, 64, 96), 0.05)
        plate[:, :, :32] = -1.0
        stabilizer = _BackgroundStabilizer(plate=plate)
        blend = torch.tensor([0.0, 0.5, 1.0]).view(3, 1, 1, 1)
        first = torch.zeros((9, 3, 64, 96))
        source = torch.full_like(first, -0.9)
        stabilizer.apply(first, blend, analyze_background(source, first))
        self.assertTrue(torch.all(first == 0))
        later = torch.full_like(first, 0.10)
        stabilizer.apply(later, blend, analyze_background(source, later))
        self.assertAlmostEqual(later[-1, 0, 16, 12].item(), 0.01, places=5)
        self.assertAlmostEqual(later[-1, 0, 16, 84].item(), 0.055, places=5)
        self.assertTrue(torch.all(plate[:, :, :32] == -1.0))

    def test_single_frame_and_tiny_flat_regions_are_finite(self):
        source = torch.zeros(1, 3, 8, 16)
        metrics = analyze_background(source, source)
        torch.testing.assert_close(
            metrics.protected, torch.ones_like(metrics.protected)
        )
        self.assertEqual(metrics.widespread_motion, 0.0)
        self.assertEqual(metrics.background_motion, 0.0)
