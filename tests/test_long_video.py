"""CPU timeline and MP4 checks with an identity stand-in for the GPU renderer."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import av
import numpy as np
import torch
from PIL import Image

from pipelines.long_video import (
    WindowCache,
    _BackgroundStabilizer,
    _dynamic_edits,
    _low_band,
    _restore_background,
    edit_shot,
    first_references,
    windows,
)
from pipelines.turbo import _job_options, validate
from video_io.video import write_video


class LongVideoTest(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.source = self.root / "source.mp4"
        self.output = self.root / "edit.mp4"
        self.job = {
            "id": "edit",
            "source_video": str(self.source),
            "task": "A",
            "prompt": "test",
        }

    def make_source(self):
        levels = torch.arange(36, dtype=torch.float) * 6 + 10
        write_video(
            self.source,
            (levels / 127.5 - 1).view(-1, 1, 1, 1).expand(-1, 3, 29, 35).clone(),
            24,
        )

    def edit(self, renderer, decode=None):
        def render(
            job,
            frames,
            refs,
            anchors,
            fps,
            *,
            motion=None,
            return_latent=False,
            shared=None,
        ):
            result = renderer(job, frames, refs, anchors, fps, motion)
            if return_latent:
                latent = torch.full(
                    (1, 16, (len(frames) - 1) // 4 + 1, 4, 6), float(motion is not None)
                )
                return result, latent
            return result

        validate(self.job, long_video=True)
        edit_shot(
            self.job,
            _job_options(self.job),
            self.output,
            (16, 16),
            render,
            decode=decode,
        )

    def test_window_coverage_and_no_redundant_tail(self):
        for count in range(1, 430):
            timeline = []
            for start, chunk in windows(range(count), 49, 9):
                self.assertEqual(chunk, list(range(start, min(start + 49, count))))
                self.assertGreater(len(chunk), 9 if start else 0)
                timeline.extend(chunk[9 if start else 0 :])
            self.assertEqual(timeline, list(range(count)))
        with self.assertRaisesRegex(ValueError, "No source"):
            list(windows([], 9, 3))

    def output_frame_count(self):
        with av.open(self.output) as container:
            return sum(1 for _ in container.decode(video=0))

    def test_static_plate_protects_occlusions_and_does_not_mutate_inputs(self):
        guide = torch.full((3, 68, 80), 0.05)
        guide[:, 20:48, 20:48] = 1
        plate = torch.zeros_like(guide)
        restored = _restore_background(guide, plate)
        torch.testing.assert_close(restored[:, 23:45, 23:45], guide[:, 23:45, 23:45])
        torch.testing.assert_close(restored[:, :, 62:], plate[:, :, 62:])
        self.assertAlmostEqual(guide[0, 0, 0].item(), 0.05)
        self.assertTrue(torch.all(plate == 0))

    def test_anchor_ignores_causal_start_and_incomplete_groups(self):
        z = torch.ones(1, 16, 4, 5, 6)
        z[:, :, [0, 3]] = 100
        reference = _low_band(z, 12)
        torch.testing.assert_close(reference, torch.ones_like(reference))
        self.assertIsNone(_low_band(z, 4))

    def test_background_offset_preserves_motion_and_protects_occlusions(self):
        stabilizer = _BackgroundStabilizer()
        ramp = torch.tensor([0.0, 0.5, 1.0]).view(3, 1, 1, 1)
        base = torch.zeros(9, 3, 32, 48)
        base[1::2, :, :, :8] = 0.6
        first = base.clone()
        stabilizer.apply(first, ramp)
        torch.testing.assert_close(first, base)
        current = torch.full_like(first, 0.04)
        current[1::2, :, :, 14:20] = 0.6
        current[:, :, :, 26:31] = 1.0
        current[1::2, :, :, 38:] += 0.005
        before = current.clone()
        stabilizer.apply(current, ramp)
        for x in [4, 17, 28]:
            torch.testing.assert_close(current[..., x], before[..., x])
        torch.testing.assert_close(current[0], before[0])
        self.assertLess(current[2:, :, :, 42:].mean(), 0.01)
        torch.testing.assert_close(current[2:].diff(dim=0), before[2:].diff(dim=0))

    def test_failure_does_not_publish_partial_video(self):
        self.make_source()
        self.job.update(num_frames=37)
        with self.assertRaisesRegex(ValueError, "Source ended"):
            self.edit(lambda job, frames, *_: frames.clone())
        self.assertFalse(self.output.exists())

    def test_single_window_preserves_stride_and_odd_native_size(self):
        self.make_source()
        self.job.update(clip_start_frame=1, frame_stride=2)
        calls = []

        def render(job, frames, refs, anchors, fps, motion):
            calls.append((job["task"], tuple(frames.shape), fps))
            torch.testing.assert_close(frames[-1], frames[-4])
            return frames.clone()

        self.edit(render)
        self.assertEqual(calls, [("A", (21, 3, 32, 48), 12)])
        with av.open(self.output) as c:
            frames = list(c.decode(video=0))
            self.assertEqual(
                (frames[0].width, frames[0].height, len(frames)), (35, 29, 18)
            )
            self.assertEqual(c.streams.video[0].average_rate, 12)
            levels = [x.to_ndarray(format="rgb24").mean() for x in frames]
            np.testing.assert_allclose(levels, np.arange(18) * 12 + 16, atol=6)

    def test_dynamic_shot_321_uses_sparse_guides_once_and_raw_references(self):
        write_video(self.source, torch.full((321, 3, 32, 48), -0.8), 24)
        guides, calls, corrected, poses = [], [], [], []

        def render(job, frames, refs, anchors, fps, motion):
            out = torch.full_like(frames, 0.9)
            out[1::2] = 0.1
            if fps in (6, 3):
                self.assertIsNone(motion)
                self.assertEqual(job["task"], "C")
                guides.append(anchors)
            elif motion is not None:
                self.assertEqual(job["forecast"], self.job["prompt"])
                calls.append(job.get("seed", 42))
                poses.append(anchors)
                self.assertEqual(job["task"], "C")
                self.assertAlmostEqual(refs.mean().item(), 0.9, places=4)
            return out

        def decode(latent, size):
            torch.testing.assert_close(latent, torch.full_like(latent, 1 - 0.22 * 0.7))
            n = (latent.shape[2] - 1) * 4 + 1
            corrected.append(n)
            return torch.full((n, 3, *size), -0.5)

        self.edit(render, decode)
        self.assertEqual(guides, [[0, 12], [0, 6]])
        self.assertEqual(calls, [82, 122, 162, 202, 242, 282, 322])
        self.assertEqual(poses, [[4, 8]] * 7)
        self.assertEqual(corrected, [49] * 6 + [41])
        with av.open(self.output) as c:
            means = [f.to_ndarray(format="rgb24").mean() for f in c.decode(video=0)]
        self.assertEqual(len(means), 321)
        self.assertTrue(all(55 < x < 72 for x in means[49:]))
        self.assertGreater(means[0], 225)

    def test_dynamic_seeds_follow_real_positions_across_blocks_and_prompt_wins(self):
        job = dict(self.job, seed=(1 << 63) - 40, continuation_prompt="Follow the wind")
        frames = torch.arange(610).view(-1, 1, 1, 1).expand(-1, 3, 8, 8).float()
        starts = list(range(40, len(frames) - 9, 40))
        timeline = ((i, frames[i : i + 49]) for i in starts)
        seen = {}

        def render(current, source, refs, anchors, fps, **kwargs):
            self.assertEqual(current["prompt"], "Follow the wind")
            if kwargs.get("return_latent"):
                self.assertEqual(current["forecast"], "Follow the wind")
                t = int(source[0, 0, 0, 0])
                self.assertNotIn(t, seen)
                seen[t] = current["seed"]
                return source, source[None, ::4].transpose(1, 2)
            return source

        first = frames[:49]
        edits = _dynamic_edits(
            job,
            timeline,
            first,
            first,
            first[[0, -1]],
            torch.ones(1, 8, 8),
            24,
            render,
            first_latent=first[None, ::4].transpose(1, 2),
        )
        self.assertEqual([i for i, _, _ in edits], starts)
        self.assertEqual(seen, {t: t - 40 for t in starts})
        self.assertEqual(job["prompt"], self.job["prompt"])

    def test_motion_pair_keeps_the_earlier_pose_unmodified(self):
        source = torch.zeros(250, 3, 8, 8)
        starts = range(40, 250 - 9, 40)
        timeline = ((i, source[i : i + 49]) for i in starts)
        first = source[:49]
        seen = []

        def render(job, frames, refs, anchors, fps, **kwargs):
            if not kwargs.get("return_latent"):
                # Only the shared boundary key should be corrected to this value.
                return torch.full_like(frames, 0.1)
            seen.append((anchors, refs[:, 0, 0, 0].tolist()))
            return frames.clone(), frames[None, ::4].transpose(1, 2)

        edits = _dynamic_edits(
            self.job,
            timeline,
            first,
            first,
            first[[0, -1]],
            torch.ones(1, 8, 8),
            24,
            render,
            first_latent=first[None, ::4].transpose(1, 2),
        )
        self.assertEqual([start for start, _, _ in edits], list(starts))
        self.assertEqual([a for a, _ in seen], [[4, 8]] * 6)
        for (_, values), expected in zip(seen, [[0, 0.1]] * 6, strict=True):
            np.testing.assert_allclose(values, expected, atol=1e-6)

    def test_forward_windows_keep_real_poses_and_chronological_inputs(self):
        # Encode a unique time index in each frame. A reversed clip, a shifted
        # reference, or a padded end pose used as a key will fail this test.
        def render(job, frames, refs, anchors, fps, **kwargs):
            times = frames[:, 0, 0, 0]
            real = times.unique_consecutive()
            self.assertTrue(torch.all(real.diff() == 24 / fps))
            self.assertLess(max(anchors), len(real))
            torch.testing.assert_close(refs, frames[anchors])
            if kwargs.get("return_latent"):
                dense = frames[None, ::4].transpose(1, 2)
                torch.testing.assert_close(
                    dense[:, :, 1 : 1 + anchors[-1] // 4], kwargs["shared"]
                )
                return frames.clone(), dense
            return frames.clone()

        for count in (50, 89, 90, 130, 171, 217, 255, 290, 321, 329, 330, 627):
            with self.subTest(count=count):
                source = (
                    torch.arange(count).float().view(-1, 1, 1, 1).expand(-1, 3, 8, 8)
                )
                first = source[:49]
                timeline = ((i, source[i : i + 49]) for i in range(40, count - 9, 40))
                edits = _dynamic_edits(
                    self.job,
                    timeline,
                    first,
                    first,
                    first[[0, -1]],
                    torch.zeros(1, 8, 8),
                    24,
                    render,
                    first_latent=first[None, ::4].transpose(1, 2),
                )
                joined = torch.cat([first] + [edit.frames[9:] for _, _, edit in edits])
                torch.testing.assert_close(joined, source)

    def test_dynamic_short_tail_is_sampled_once_and_padded_only_internally(self):
        write_video(self.source, torch.full((54, 3, 32, 48), -0.8), 24)
        calls = []

        def render(job, frames, refs, anchors, fps, motion):
            calls.append((len(frames), anchors))
            out = torch.full_like(frames, 0.9)
            out[1::2] = 0.1
            return out

        self.edit(render, lambda z, size: torch.zeros(17, 3, *size))
        self.assertEqual(calls, [(49, []), (17, [0, 12]), (17, [4, 8])])
        self.assertEqual(self.output_frame_count(), 54)

    def test_static_task_c_samples_key_on_source_timeline_and_handles_partial_tail(
        self,
    ):
        write_video(self.source, torch.zeros(102, 3, 32, 48), 24)
        ref = self.root / "edit.png"
        Image.new("RGB", (48, 32), "red").save(ref)
        self.job.update(
            task="C",
            reference_images=[str(ref)],
            anchor_frame_indices=[9],
            frame_stride=2,
            clip_start_frame=1,
            continuation_prompt="Continue",
        )
        self.assertEqual(first_references(self.job)[1], [4])
        calls = []

        def render(job, frames, refs, anchors, fps, motion):
            self.assertIsNone(motion)
            if calls:
                self.assertEqual(job["prompt"], "Continue")
            calls.append((job["task"], anchors, fps, len(frames)))
            return frames.clone()

        self.edit(render)
        self.assertEqual(calls, [("C", [4], 12, 49), ("C", [0, 4, 8], 12, 13)])
        self.assertEqual(self.output_frame_count(), 51)
        for i in (2, 99):
            with self.assertRaisesRegex(ValueError, "first window"):
                first_references(dict(self.job, anchor_frame_indices=[i]))

    def test_static_plate_uses_aligned_future_and_restarts_guide(self):
        write_video(self.source, torch.zeros(251, 3, 32, 48), 24)
        ref = self.root / "plate.png"
        Image.new("RGB", (48, 32), "white").save(ref)
        self.job.update(task="B", reference_images=[str(ref)], anchor_frame_indices=[0])
        guides, keys = [], []

        def render(job, frames, refs, anchors, fps, motion):
            self.assertIsNone(motion)
            if fps in (6, 3):
                guides.append((job["task"], anchors))
            else:
                keys.append(anchors)
            return frames.clone()

        self.edit(render)
        self.assertEqual(guides, [("C", [0, 12]), ("B", [0])])
        self.assertEqual(keys, [[0]] + [[0, 8, 48]] * 5 + [[0, 4, 8]])
        self.assertEqual(self.output_frame_count(), 251)

    def test_fail_after_first_window_leaves_no_partial_output(self):
        write_video(self.source, torch.zeros(81, 3, 32, 48), 24)

        def render(job, frames, *args):
            if job["task"] == "C":
                raise RuntimeError("failure")
            return frames.clone()

        with self.assertRaisesRegex(RuntimeError, "failure"):
            self.edit(render)
        self.assertFalse(self.output.exists())

    def test_arbitrary_length_requires_long_video(self):
        self.source.touch()
        validate(dict(self.job, num_frames=320), long_video=True)
        with self.assertRaisesRegex(ValueError, "4k"):
            validate(dict(self.job, num_frames=320))
        for key, value in [
            ("frame_stride", False),
            ("clip_start_frame", -1),
            ("num_frames", 0),
        ]:
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, key):
                validate({**self.job, key: value}, long_video=True)

    def test_cache_resumes_after_failure_and_invalidates_changed_inputs(self):
        weights = self.root / "model"
        weights.mkdir()
        checkpoint = weights / "model.safetensors"
        checkpoint.write_bytes(b"v1")
        folder = self.root / "cache"
        frames = torch.zeros(9, 3, 8, 8)
        refs = frames[:0]
        calls = []

        def compute():
            calls.append(1)
            if len(calls) == 1:
                raise RuntimeError("interrupted")
            return torch.tensor([len(calls)])

        def run():
            cache = WindowCache(folder, [weights])
            return cache.get_or_compute(
                self.job, frames, refs, [], 24.0, compute
            ).item()

        with self.assertRaisesRegex(RuntimeError, "interrupted"):
            run()
        self.assertFalse(list(folder.iterdir()))
        self.assertEqual(run(), 2)
        self.assertEqual(run(), 2)
        frames[3] = 1
        self.assertEqual(run(), 3)
        refs = frames[:1]
        self.assertEqual(run(), 4)
        self.job["seed"] = 7
        self.assertEqual(run(), 5)
        checkpoint.write_bytes(b"changed")
        self.assertEqual(run(), 6)
        cache = WindowCache(folder, [weights])
        for value, expected in [(0.4, 7), (0.4, 7), (0.6, 8)]:
            result = cache.get_or_compute(
                self.job,
                frames,
                refs,
                [],
                24.0,
                compute,
                motion=torch.full((1, 4, 6), value),
            )
            self.assertEqual(result.item(), expected)

        for prompt, expected in [("wind", 9), ("wind", 9), ("rain", 10)]:
            result = cache.get_or_compute(
                dict(self.job, forecast=prompt),
                frames,
                refs,
                [],
                24.0,
                compute,
                motion=torch.full((1, 4, 6), 0.6),
            )
            self.assertEqual(result.item(), expected)

        # Temporal history matters even if decoded reference frames coincide.
        for history, expected in [(0.1, 11), (0.1, 11), (0.2, 12)]:
            result = cache.get_or_compute(
                dict(self.job, forecast="rain"),
                frames,
                refs,
                [],
                24.0,
                compute,
                motion=torch.full((1, 4, 6), 0.6),
                shared=torch.full((1, 2, 4, 6), history),
            )
            self.assertEqual(result.item(), expected)

    def test_filter_reads_each_real_centre_once_even_with_one_new_frame(self):
        # Log the original neighbours seen by the temporal filter. An average
        # of consecutive frames would hide a one-frame shift or a lost endpoint.
        levels = torch.arange(132).float() * 0.30 + 23
        write_video(
            self.source,
            (levels / 127.5 - 1).view(-1, 1, 1, 1).expand(-1, 3, 32, 48).clone(),
            24,
        )
        with av.open(self.source) as c:
            original = [f.to_ndarray(format="rgb24").mean() for f in c.decode(video=0)]
        for count in (49, 50, 89, 90, 132):
            with self.subTest(count=count):
                self.job["num_frames"] = count
                seen = []

                def render(job, frames, refs, anchors, fps, motion):
                    out = torch.full_like(frames, 0.9)
                    out[1::2] = 0.1
                    return out

                def collect(raw, src, device, seen=seen):
                    self.assertEqual(raw.shape, src.shape)
                    seen.extend(((src[1:-1].mean((1, 2, 3)) + 1) * 127.5).tolist())
                    return raw[1:-1]

                self.output = self.root / f"edited_{count}.mp4"
                with patch("pipelines.long_video.follow_motion", side_effect=collect):
                    self.edit(
                        render,
                        lambda z, size: torch.zeros(1 + 4 * (z.shape[2] - 1), 3, *size),
                    )
                self.assertEqual(self.output_frame_count(), count)
                np.testing.assert_allclose(
                    seen,
                    original[40:count] if count > 49 else [],
                    atol=0.2,
                )

    def test_longer_than_two_blocks_and_one_frame_tail(self):
        write_video(self.source, torch.full((610, 3, 32, 48), -0.8), 24)

        def render(job, frames, refs, anchors, fps, motion):
            self.assertTrue(all(0 <= i < len(frames) for i in anchors))
            out = torch.full_like(frames, 0.9)
            out[1::2] = 0.1
            return out

        self.edit(
            render, lambda z, size: torch.zeros(1 + 4 * (z.shape[2] - 1), 3, *size)
        )
        self.assertEqual(self.output_frame_count(), 610)
