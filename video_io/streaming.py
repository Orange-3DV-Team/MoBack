"""Stream and verify long shots before publishing the final MP4."""

import math
import subprocess
from contextlib import contextmanager, suppress
from fractions import Fraction
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np


def check_output_directory(directory):
    """Test no-overwrite publication on the actual filesystem before loading weights."""
    directory.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=directory) as scratch:
        probe = Path(scratch) / "probe"
        probe.touch()
        try:
            (probe.parent / "link").hardlink_to(probe)
        except OSError as exc:
            raise OSError(
                f"Cannot create hard links in {directory}. Choose a writable local output directory."
            ) from exc


class _RGBWriter:
    def __init__(self, pipe, size, rate):
        self.pipe = pipe
        self.rate = rate
        self.shape = (*size, 3)
        self.count = 0

    def append_data(self, frame):
        if frame.shape != self.shape or frame.dtype != np.uint8:
            raise ValueError(f"Expected uint8 RGB frame with shape {self.shape}")
        self.pipe.write(np.ascontiguousarray(frame))
        self.count += 1


def _verify_video(path, count, rate, size):
    import av

    with av.open(str(path)) as container:
        stream = container.streams.video[0]
        stream.thread_count = 2
        # FFmpeg can approximate a rate with a large denominator. Compare
        # rates with a tight tolerance, then require exact CFR on the muxed grid.
        actual = stream.average_rate
        if (
            (stream.height, stream.width) != tuple(size)
            or not actual
            or not math.isclose(actual, rate, rel_tol=1e-7)
        ):
            raise RuntimeError(f"Encoded size or frame rate mismatch for {path.name}")
        decoded = 0
        for frame in container.decode(video=0):
            if (
                frame.is_corrupt
                or frame.pts is None
                or frame.pts * frame.time_base * actual != decoded
            ):
                raise RuntimeError(f"Invalid frame {decoded} in {path.name}")
            decoded += 1
        if decoded != count:
            raise RuntimeError(f"Encoded {decoded} of {count} frames for {path.name}")


@contextmanager
def _encode_mp4(staged, fps, size):
    """Stream RGB frames to FFmpeg and check the final encoder status."""
    from imageio_ffmpeg import get_ffmpeg_exe

    height, width = size
    rate = Fraction(fps).limit_denominator()
    if rate <= 0:
        raise ValueError("Output FPS must be positive")
    pix_fmt = "yuv444p" if height % 2 or width % 2 else "yuv420p"
    # Match ImageIO quality=8 and explicitly check the process status.
    # ENOSPC during faststart or trailer writing can occur after the last write.
    cmd = [
        get_ffmpeg_exe(),
        "-v",
        "error",
        "-xerror",
        "-f",
        "rawvideo",
        "-s",
        f"{width}x{height}",
        "-pix_fmt",
        "rgb24",
        "-r",
        str(rate),
        "-i",
        "-",
        "-an",
        "-vcodec",
        "libx264",
        "-pix_fmt",
        pix_fmt,
        "-crf",
        "10",
        "-threads",
        "2",
        "-movflags",
        "+faststart",
        str(staged.resolve()),
    ]
    process = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL)
    writer = _RGBWriter(process.stdin, size, rate)
    try:
        yield writer
        if not writer.count:
            raise RuntimeError("Video encoding produced no frames")
        process.stdin.close()
        code = process.wait()
        if code:
            raise RuntimeError(
                f"FFmpeg exited with status {code} encoding {staged.name}"
            )
    finally:
        if process.poll() is None:
            process.kill()
        with suppress(BrokenPipeError):
            process.stdin.close()
        process.wait()
    if not staged.is_file() or not staged.stat().st_size:
        raise RuntimeError("Video encoding produced an empty file")


@contextmanager
def video_writer(path, fps, size):
    """Stream to a private file. Publish only a complete, decodable, correctly timed MP4."""
    if path.exists():
        raise FileExistsError(path)
    with TemporaryDirectory(dir=path.parent) as scratch:
        staged = Path(scratch) / path.name
        with _encode_mp4(staged, fps, size) as writer:
            yield writer
        _verify_video(staged, writer.count, writer.rate, size)
        # This fails atomically if another process published the same name.
        path.hardlink_to(staged)
