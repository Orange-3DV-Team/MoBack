"""Frame-indexed video decoding (Decord / PyAV / imageio) and MP4 encoding."""

from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

try:
    from decord import VideoReader as _DecordVideoReader
except ImportError:
    _DecordVideoReader = None

try:
    from func_timeout import FunctionTimedOut, func_timeout
except ImportError:
    FunctionTimedOut = None
    func_timeout = None

VIDEO_READER_TIMEOUT = 20


class _PyAVVideoReader:
    """Cross-platform frame-indexed video reader backed by PyAV (no decord required)."""

    def __init__(self, path):
        import av

        self._path = str(path)
        self._container = av.open(self._path)
        if not self._container.streams.video:
            self._container.close()
            raise ValueError(f"No video stream found in {self._path}")
        self._stream = self._container.streams.video[0]
        self._stream.thread_type = "AUTO"

        rate = self._stream.average_rate or self._stream.guessed_rate
        self._fps = float(rate) if rate else 24.0

        frames = int(self._stream.frames or 0)
        if frames <= 0:
            frames = sum(1 for _ in self._container.decode(video=0))
            self._container.seek(0)
        self._num_frames = frames

    def __len__(self):
        return self._num_frames

    def get_avg_fps(self):
        return self._fps

    def get_batch(self, batch_index):
        indices = [int(i) for i in batch_index]
        if not indices:
            raise ValueError("batch_index must be non-empty")
        needed = set(indices)
        max_idx = max(needed)
        decoded = {}

        self._container.seek(0)
        for frame_idx, frame in enumerate(self._container.decode(video=0)):
            if frame_idx in needed:
                decoded[frame_idx] = frame.to_ndarray(format="rgb24")
                if len(decoded) == len(needed):
                    break
            if frame_idx >= max_idx:
                break

        missing = needed - set(decoded)
        if missing:
            raise IndexError(
                f"Failed to decode frame indices {sorted(missing)[:5]} from {self._path}"
            )
        return np.stack([decoded[i] for i in indices], axis=0)

    def close(self):
        if self._container is not None:
            self._container.close()
            self._container = None


@contextmanager
def video_reader(path, num_threads=2):
    if _DecordVideoReader is not None:
        reader = _DecordVideoReader(path, num_threads=num_threads)
        try:
            yield reader
        finally:
            del reader
        return

    reader = _PyAVVideoReader(path)
    try:
        yield reader
    finally:
        reader.close()


def get_video_reader_batch(reader, batch_index):
    batch = reader.get_batch(batch_index)
    return batch.asnumpy() if hasattr(batch, "asnumpy") else np.asarray(batch)


def _validate_frame_indices(indices, total_frames):
    indices = np.asarray(indices)
    if indices.ndim != 1 or indices.size == 0:
        raise ValueError("Frame indices must be a non-empty one-dimensional array")
    if not np.issubdtype(indices.dtype, np.integer):
        raise TypeError("Frame indices must use an integer dtype")
    indices = indices.astype(np.int64, copy=False)
    if int(indices.min()) < 0 or int(indices.max()) >= total_frames:
        raise IndexError(
            f"Frame indices [{int(indices.min())}, {int(indices.max())}] are outside "
            f"[0, {total_frames})"
        )
    return indices


def read_video_frames(reader, indices, total_frames, path, timeout=VIDEO_READER_TIMEOUT):
    indices = _validate_frame_indices(indices, total_frames)
    if func_timeout is None:
        return get_video_reader_batch(reader, indices)
    try:
        return func_timeout(
            timeout,
            get_video_reader_batch,
            args=(reader, indices),
        )
    except FunctionTimedOut as exc:
        raise ValueError(f"Read video timeout: {path}") from exc


def write_video(path, video, fps):
    import imageio.v2 as imageio

    # In-place scaling avoids allocating 5 full-video FP32 temporaries on GPU.
    frames = (
        video.clamp_(-1, 1)
        .add_(1.0)
        .mul_(127.5)
        .round_()
        .byte()
        .permute(0, 2, 3, 1)
        .contiguous()
        .cpu()
        .numpy()
    )
    # yuv444p preserves odd source dimensions after cropping native-resolution padding.
    pix_fmt = "yuv444p" if any(n % 2 for n in frames.shape[1:3]) else "yuv420p"
    with TemporaryDirectory(dir=path.parent) as scratch:
        staged = Path(scratch) / path.name
        with imageio.get_writer(
            staged,
            fps=fps,
            codec="libx264",
            quality=8,
            macro_block_size=1,
            pixelformat=pix_fmt,
            ffmpeg_params=["-threads", "2", "-movflags", "+faststart"],
        ) as writer:
            for frame in frames:
                writer.append_data(frame)
        if not staged.is_file() or staged.stat().st_size == 0:
            raise RuntimeError("Video encoding produced an empty file")
        staged.rename(path)
