"""Motion alignment and the streaming lookahead use small CPU-only clips."""

import unittest

import torch

from pipelines.trajectory import _recover, _trajectory, follow_motion


class TrajectoryTest(unittest.TestCase):
    def setUp(self):
        self.rng = torch.Generator().manual_seed(34567)

    def test_translating_texture_keeps_velocity(self):
        # The interior tiles move by one grid cell along either axis. A
        # fixed-coordinate temporal filter would erase the moving texture.
        patch = torch.rand(3, 16, 24, generator=self.rng) * 1.6 - 0.8
        middle = patch.repeat_interleave(4, 1).repeat_interleave(4, 2)
        for dy, dx in [(0, 4), (-4, 0), (4, -4)]:
            with self.subTest(dy=dy, dx=dx):
                frames = torch.stack(
                    [middle.roll((t * dy, t * dx), dims=(-2, -1)) for t in (-1, 0, 1)]
                )
                output = _trajectory(frames)
                torch.testing.assert_close(
                    output[0, :, 16:-16, 16:-16],
                    middle[:, 16:-16, 16:-16],
                    atol=1e-5,
                    rtol=1e-5,
                )
                torch.testing.assert_close(output, _trajectory(frames.flip(0)))

    def test_occlusion_is_not_averaged_with_an_unrelated_pose(self):
        frames = torch.ones(3, 3, 32, 48)
        frames[0] = -1
        result = _trajectory(frames)
        self.assertGreater(result.min(), 0.99)

    def test_unsupported_motion_gets_only_a_small_correction_without_source_colour(
        self,
    ):
        video = torch.zeros(3, 3, 32, 48)
        video[1] = 0.15
        source = torch.rand(video.shape, generator=self.rng) * 2 - 1
        before = video.clone()
        filtered = follow_motion(video, source, "cpu")
        self.assertLess(filtered.abs().max(), 0.15)
        self.assertGreater(filtered.abs().min(), 0.13)
        torch.testing.assert_close(filtered, follow_motion(video, -source, "cpu"))
        torch.testing.assert_close(video, before)

    def test_a_single_bright_particle_does_not_turn_into_a_three_frame_trail(self):
        clip = torch.zeros(5, 3, 32, 48)
        clip[2, :, 14:16, 22:24] = 0.7
        result = _trajectory(clip)
        self.assertGreater(result[1, :, 14:16, 22:24].min(), 0.65)
        self.assertLess(result[[0, 2]].abs().max(), 0.05)

    def test_moving_history_can_correct_a_discoloured_frame(self):
        texture = torch.rand(3, 16, 24, generator=self.rng) - 0.5
        middle = texture.repeat_interleave(4, 1).repeat_interleave(4, 2)
        clip = torch.stack([middle.roll(-4, 2), middle + 0.08, middle.roll(4, 2)])
        out = _trajectory(clip)[0]
        self.assertLess((out - middle)[:, 16:-16, 16:-16].abs().mean(), 0.05)

    def test_matched_detail_beats_a_wrong_temporal_prediction(self):
        original = torch.rand((2, 3, 32, 48), generator=self.rng) - 0.5
        edited = original + 0.22
        guarded = _recover(original, edited, torch.zeros_like(edited))
        torch.testing.assert_close(guarded, edited, atol=2e-6, rtol=1e-5)

    def test_chunks_share_neighbours_and_never_reuse_filtered_results(self):
        frames = torch.rand((20, 3, 32, 48), generator=self.rng) * 2 - 1
        source = torch.rand(frames.shape, generator=self.rng) * 2 - 1
        together = follow_motion(frames, source, "cpu")
        separate = torch.cat(
            [
                follow_motion(frames[i : j + 2], source[i : j + 2], "cpu")
                for i, j in [(0, 1), (1, 6), (6, 17), (17, 18)]
            ]
        )
        self.assertEqual(len(separate), 18)
        self.assertLessEqual(separate.abs().max(), 1)
        torch.testing.assert_close(separate, together)
