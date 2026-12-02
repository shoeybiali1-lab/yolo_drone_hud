"""Detection-box renderers (OCP: one style per class; LSP: interchangeable)."""
from abc import ABC, abstractmethod

import cv2
import numpy as np

from drone_hud.config import F_PX, REF_HEIGHT_M, SPECIAL_CLASSES
from drone_hud.rendering.canvas import Canvas, dim, pulse


class BoxRenderer(ABC):
    """One visual style for a detection box (Interface Segregation)."""

    @abstractmethod
    def draw(self, img, det, track, t, blink_hz, canvas) -> None:
        """det: Detection, track: Track, canvas: Canvas."""


class NormalBoxRenderer(BoxRenderer):
    """Green drone-style brackets for regular objects."""

    def __init__(self, thickness: int = 2):
        self._thickness = thickness

    def draw(self, img, det, track, t, blink_hz, canvas):
        pal = canvas.pal
        canvas.brackets(img, (det.x1, det.y1), (det.x2, det.y2),
                        pal.hud_green, self._thickness, 16)
        canvas.label(img, f"{det.class_name.upper()} {det.confidence:.0%}",
                     (det.x1, det.y1 - 8), pal.hud_green)
        canvas.conf_bar(img, det.x1 + 2, det.y1 + 2, det.confidence,
                        pal.hud_green)
        canvas.put(img, f"TRK-{track.id:02d}", (det.x1 + 2, det.y2 - 6),
                   dim(pal.hud_green, 0.8), 0.38, 1)


class GlassLockBoxRenderer(BoxRenderer):
    """Blinking light-blue glass frame for special targets."""

    def __init__(self, thickness: int = 3, lock_seconds: float = 1.5):
        self._thickness = thickness
        self._lock_seconds = lock_seconds

    def draw(self, img, det, track, t, blink_hz, canvas):
        pal = canvas.pal
        p = pulse(t, blink_hz)
        pad = int(2 * (1 - p))                       # breathing effect
        bx1, by1 = det.x1 - pad, det.y1 - pad
        bx2, by2 = det.x2 + pad, det.y2 + pad
        canvas.glass(img, (bx1, by1), (bx2, by2), pal.glass_blue,
                     0.10 + 0.28 * p)
        col = tuple(int(c * (0.45 + 0.55 * p)) for c in pal.hud_cyan)
        canvas.glow_rect(img, (bx1, by1), (bx2, by2), col)
        canvas.brackets(img, (bx1, by1), (bx2, by2), col,
                        self._thickness, 22 + int(3 * p))

        prog = min(1.0, (t - track.t_first) / self._lock_seconds)
        name = SPECIAL_CLASSES.get(det.class_id, det.class_name.upper())
        tag = ("[ACQ] " if prog < 1.0 else "[LOCK] ") + \
            f"{name} {det.confidence:.0%}"
        canvas.label(img, tag, (det.x1, det.y1 - 8), col)
        canvas.conf_bar(img, det.x1 + 2, det.y1 + 2, prog, col)

        est = REF_HEIGHT_M.get(det.class_id, 1.0) * F_PX / det.height
        canvas.put(img, f"TRK-{track.id:02d}  EST {min(est, 999):.1f}M",
                   (det.x1 + 2, det.y2 - 6), dim(col, 0.85), 0.38, 1)

        # inner scan line
        sy = det.y1 + int(((t * 0.5) % 1.0) * det.height)
        sy = max(det.y1 + 1, min(det.y2 - 1, sy))
        cv2.line(img, (det.x1 + 3, sy), (det.x2 - 3, sy), col, 1, cv2.LINE_AA)
        cv2.line(img, (det.x1 + 3, sy + 2), (det.x2 - 3, sy + 2),
                 dim(col, 0.45), 1, cv2.LINE_AA)

        # diamond marker above the target
        cx, ty = (det.x1 + det.x2) // 2, max(34, det.y1 - 26)
        pts = np.array([[cx, ty - 8], [cx - 7, ty + 4], [cx + 7, ty + 4]],
                       np.int32)
        cv2.polylines(img, [pts], True, col, 1, cv2.LINE_AA)


class TargetOverlay:
    """Chooses the right renderer per class (OCP: new style = new renderer)."""

    def __init__(self, palette, thickness: int = 2,
                 lock_seconds: float = 1.5, special_map=None):
        self._special_map = SPECIAL_CLASSES if special_map is None \
            else special_map
        self._normal = NormalBoxRenderer(thickness)
        self._special = GlassLockBoxRenderer(thickness + 1, lock_seconds)
        self.canvas = Canvas(palette)

    def draw(self, img, detections, tracks, t, blink_hz) -> None:
        for det, track in zip(detections, tracks):
            renderer = (self._special if det.class_id in self._special_map
                        else self._normal)
            renderer.draw(img, det, track, t, blink_hz, self.canvas)
