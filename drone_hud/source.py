"""Frame sources (LSP: interchangeable; OCP: factory maps new kinds)."""
from abc import ABC, abstractmethod

import cv2


class FrameSource(ABC):
    """One frame producer. Webcam / file / stream / image are interchangeable
    (Liskov Substitution) - the app only knows this interface."""

    is_image = False

    @abstractmethod
    def open(self) -> bool:
        """Try to open the source; True on success."""

    @abstractmethod
    def read(self):
        """Return (ok, frame|None) for the next frame."""

    @abstractmethod
    def release(self) -> None:
        """Free the underlying resource."""


class _CaptureSource(FrameSource):
    """Common wrapper around cv2.VideoCapture."""

    def __init__(self, spec):
        self._spec = spec
        self._cap = None

    def open(self) -> bool:
        self._cap = cv2.VideoCapture(self._spec)
        return bool(self._cap.isOpened())

    def read(self):
        ok, frame = self._cap.read()
        return ok, frame if ok else None

    def release(self) -> None:
        if self._cap is not None:
            self._cap.release()


class WebcamSource(_CaptureSource):
    def __init__(self, index: int = 0):
        super().__init__(index)
        self.index = index


class StreamSource(_CaptureSource):
    """HTTP(s) MJPEG / RTSP / RTMP network streams (phone IP cam, drone)."""

    def __init__(self, url: str):
        super().__init__(url)
        self.url = url


class VideoFileSource(_CaptureSource):
    def __init__(self, path: str):
        super().__init__(path)
        self.path = path


class ImageFileSource(FrameSource):
    """Single image: yields exactly one frame, then ends."""

    is_image = True

    def __init__(self, path: str):
        self.path = path
        self._frame = None
        self._done = False

    def open(self) -> bool:
        self._frame = cv2.imread(self.path)
        return self._frame is not None

    def read(self):
        if self._done:
            return False, None
        self._done = True
        return True, self._frame

    def release(self) -> None:
        pass


def create_source(spec: str) -> FrameSource:
    """Factory: maps the --source value to the right implementation."""
    s = str(spec)
    low = s.lower()
    if s.isdigit():
        return WebcamSource(int(s))
    if low.startswith(("http://", "https://", "rtsp://", "rtmp://")):
        return StreamSource(s)
    if low.endswith((".jpg", ".jpeg", ".png", ".bmp")):
        return ImageFileSource(s)
    return VideoFileSource(s)
