"""Camera-look effects applied to the raw video before overlays (SRP)."""
import cv2
import numpy as np


class CameraFx:
    """Vignette + sensor scan sweep; disable for more FPS."""

    def __init__(self, enabled: bool = True):
        self.enabled = enabled
        self._cache = {}

    def apply(self, img, t: float):
        if not self.enabled:
            return img
        self._vignette(img)
        self._scan_sweep(img, t)
        return img

    # ------------------------------------------------------------ internals
    def _vignette_mask(self, w, h):
        key = (w, h)
        if key not in self._cache:
            xx, yy = np.meshgrid(np.linspace(-1, 1, w), np.linspace(-1, 1, h))
            d = np.sqrt(xx * xx + yy * yy) / 1.414
            m = np.clip((d - 0.55) / 0.45, 0, 1) * 0.35   # max darkening 35%
            self._cache[key] = m[..., None].astype(np.float32)
        return self._cache[key]

    def _vignette(self, img):
        h, w = img.shape[:2]
        img[:] = (img * (1.0 - self._vignette_mask(w, h))).astype(np.uint8)

    def _scan_sweep(self, img, t, period=6.0, band=80):
        """A soft light band sweeping down the frame like a sensor scan."""
        h, w = img.shape[:2]
        y0 = int((t % period) / period * (h + band)) - band
        prof = (np.linspace(0, 1, band, dtype=np.float32) ** 3) * 0.12
        tint = np.array([150, 220, 170], np.float32)
        for i in range(band):
            y = y0 + i
            if 0 <= y < h:
                a = prof[i]
                img[y] = (img[y].astype(np.float32) * (1 - a)
                          + tint * a).astype(np.uint8)
        lead = y0 + band - 1
        if 0 <= lead < h:
            cv2.line(img, (0, lead), (w - 1, lead), (170, 235, 195), 1,
                     cv2.LINE_AA)
