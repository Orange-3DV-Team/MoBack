"""Integration checks for the long-shot CLI, prompts and file publication."""

import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stderr
from pathlib import Path
from unittest.mock import patch

import numpy as np
import torch
from PIL import Image

import infer
from models.qwen_multimodal_input import (
    QwenMultimodalInputProtocol,
    validate_media_tags,
)
from pipelines.long_video import (
    WindowCache,
    _dynamic_edits,
    check_long_media,
    validate_long_job,
)
from pipelines.turbo import _condition, validate
from video_io.streaming import check_output_directory, video_writer
from video_io.video import write_video


class LongVideoIOTest(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)
        self.path = self.root / "out.mp4"
        self.rgb = np.zeros((32, 48, 3), dtype=np.uint8)
        self.job = {
            "id": "shot",
            "source_video": str(self.path),
            "task": "A",
            "prompt": "Trees",
        }

    def source(self):
        with video_writer(self.path, 24, self.rgb.shape[:2]) as writer:
            for _ in range(5):
                writer.append_data(self.rgb)

    def test_numbered_references_only_bind_to_the_original_edit(self):
        # Drive the real forecast and Qwen tag validation without model weights.
        def query(prompts, **kwargs):
            pixels = kwargs["source_videos"]
            protocol = QwenMultimodalInputProtocol
            _, bindings = protocol._prepare_reference_images(
                kwargs["reference_images"],
                kwargs["anchor_pixel_indices"],
                kwargs["reference_kind_ids"],
                pixels,
                [{"fps": 24.0}],
            )
            protocol._build_sample_content(None, prompts[0], bindings[0])
            return torch.ones(1, 1)

        video = torch.zeros(90, 3, 16, 16)
        for task in ("B", "C"):
            for n in (1, 2, 3):
                prompt = f"Apply <Picture {n}> to <Video 1>. Keep motion."
                job = dict(
                    self.job,
                    task=task,
                    prompt=prompt,
                    reference_images=["key.png"] * n,
                    anchor_frame_indices=[4, 8, 16][:n],
                )
                for custom in (False, True):
                    if custom:
                        job["continuation_prompt"] = f"Use <pICTure  {n}> in <Video 1>."
                    validate_long_job(job)
                    calls = []

                    def render(
                        current, frames, refs, anchors, fps, calls=calls, **opts
                    ):
                        validate_media_tags(current["prompt"], len(refs))
                        self.assertNotIn("<picture", current["prompt"].lower())
                        if not opts.get("return_latent"):
                            return frames
                        calls.append((len(frames), anchors))
                        self.assertIn("<Video 1>", current["forecast"])
                        self.assertNotIn("<picture", current["forecast"].lower())
                        state = {
                            "job": current,
                            "pixels": frames[None],
                            "fps": fps,
                            "refs": refs[None],
                            "anchor_tensor": torch.tensor([anchors]),
                            "kinds": torch.ones(1, len(anchors), dtype=torch.long),
                        }
                        _condition(query, state, forecast=True)
                        _condition(query, state)
                        return frames, frames[None, ::4].transpose(1, 2)

                    first = video[:49]
                    list(
                        _dynamic_edits(
                            job,
                            iter([(40, video[40:89]), (80, video[80:])]),
                            first,
                            first,
                            first[[0, -1]],
                            torch.ones(1, 16, 16),
                            24,
                            render,
                            first_latent=first[None, ::4].transpose(1, 2),
                        )
                    )
                    self.assertEqual(calls, [(49, [4, 8]), (13, [4, 8])])
                    self.assertEqual(job["prompt"], prompt)

    def test_bad_tags_and_geometry_are_rejected(self):
        self.path.touch()
        for overrides in (
            {"prompt": "Use <Picture 1>."},
            {"prompt": "<Video 2>"},
            {"continuation_prompt": "Use <Picture 4>."},
            {"seed": "42"},
            {"seed": True},
            {"seed": 2**64},
            {"resolution_mode": "fixed", "height": 32, "width": 513},
            {"resolution_mode": "fixed", "height": -16, "width": 512},
            {"resolution_mode": "max_side", "resolution_max_side": 15},
        ):
            with self.subTest(overrides), self.assertRaises(ValueError):
                validate({**self.job, **overrides}, long_video=True)

    def cli_args(self, jobs):
        manifest = self.root / "manifest.jsonl"
        manifest.write_text("".join(json.dumps(j) + "\n" for j in jobs))
        return [
            "infer.py",
            "--manifest",
            str(manifest),
            "--output",
            str(self.root),
            "--model",
            ".",
            "--vae",
            ".",
            "--qwen",
            ".",
        ]

    def test_short_cli_skips_long_video_preflight(self):
        self.path.touch()
        with (
            patch.object(sys, "argv", self.cli_args([self.job])),
            patch("pipelines.long_video.check_long_media") as media,
            patch("video_io.streaming.check_output_directory") as output,
            patch("pipelines.turbo.run") as run,
        ):
            infer.main()
        media.assert_not_called()
        output.assert_not_called()
        run.assert_called_once()
        self.assertFalse(run.call_args.args[0].long_video)

    def test_batch_writer_works_without_hard_links_or_pyav(self):
        with (
            patch.object(Path, "hardlink_to", side_effect=OSError(95, "unsupported")),
            patch.dict(sys.modules, {"av": None}),
        ):
            write_video(self.path, torch.zeros(5, 3, 32, 48), 24)
            self.assertGreater(self.path.stat().st_size, 0)

    def test_preflight_checks_later_jobs_before_loading_models(self):
        self.source()
        jobs = [self.job, dict(self.job, id="short", frame_stride=2, num_frames=4)]
        args = self.cli_args(jobs) + ["--long-video"]
        err = io.StringIO()
        with patch.object(sys, "argv", args), patch("pipelines.turbo.run") as run:
            with redirect_stderr(err), self.assertRaises(SystemExit):
                infer.main()
            run.assert_not_called()
        self.assertIn("Requested frame 6", err.getvalue())
        ref = self.root / "bad.png"
        Image.new("RGB", (48, 31)).save(ref)
        with self.assertRaisesRegex(ValueError, "source size"):
            check_long_media(
                dict(
                    self.job,
                    task="B",
                    reference_images=[str(ref)],
                    anchor_frame_indices=[0],
                )
            )

    def test_corrupt_cache_recomputes_once(self):
        cache = WindowCache(self.root, [])
        x = torch.zeros(1)
        calls = []

        def run():
            def sample():
                calls.append(1)
                return x

            return cache.get_or_compute(self.job, x, x, [], 24.0, sample)

        run()
        (entry,) = self.root.glob("*.safetensors")
        entry.write_bytes(b"broken")
        with self.assertWarnsRegex(UserWarning, "Recomputing"):
            run()
        run()
        self.assertEqual(len(calls), 2)

    @unittest.skipUnless(os.name == "posix", "shell subprocess fixture")
    def test_failure_after_last_write_is_not_published(self):
        fake = self.root / "ffmpeg"
        fake.write_text(
            '#!/bin/sh\nfor dest in "$@"; do :; done\n'
            'cat >/dev/null\nprintf incomplete >"$dest"\nexit 23\n'
        )
        fake.chmod(0o700)
        with (
            patch("imageio_ffmpeg.get_ffmpeg_exe", return_value=str(fake)),
            self.assertRaisesRegex(RuntimeError, "status 23"),
        ):
            self.source()
        self.assertEqual(list(self.root.iterdir()), [fake])

    def test_fractional_rate_and_odd_dimensions(self):
        with video_writer(self.path, 30.0078413249, (31, 47)) as writer:
            for _ in range(10):
                writer.append_data(self.rgb[:-1, :-1])
        self.assertTrue(self.path.is_file())

    def test_frame_loss_is_not_published_even_on_success(self):
        with (
            self.assertRaisesRegex(RuntimeError, "Encoded 1 of 2"),
            video_writer(self.path, 24, self.rgb.shape[:2]) as writer,
        ):
            writer.append_data(self.rgb)
            writer.count += 1
        self.assertFalse(self.path.exists())

    def test_competing_writer_wins_without_overwrite(self):
        with (
            self.assertRaises(FileExistsError),
            video_writer(self.path, 24, self.rgb.shape[:2]) as writer,
        ):
            writer.append_data(self.rgb)
            self.path.write_bytes(b"winner")
        self.assertEqual(self.path.read_bytes(), b"winner")

    def test_unsupported_output_directory_is_detected_early(self):
        with (
            patch.object(Path, "hardlink_to", side_effect=OSError(95, "unsupported")),
            self.assertRaisesRegex(OSError, "hard links"),
        ):
            check_output_directory(self.root)
        self.assertEqual(list(self.root.iterdir()), [])
