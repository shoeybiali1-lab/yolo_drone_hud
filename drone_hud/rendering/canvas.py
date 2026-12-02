"""Low-level drawing primitives (SRP: pixels only, no HUD policy)."""
import math

import cv2
import numpy as np

FONT = cv2.FONT_HERSHEY_SIMPLEX


def pulse(t: float, hz: float) -> float:
    """Smooth 0..1..0 wave for blinking effects."""
    return 0.5 + 0.5 * math.sin(2.0 * math.pi * hz * t)


def dim(color, k: float = 0.4):
    """Darkened version of a color (for glow / subtle lines)."""
    return tuple(int(c * k) for c in color)


class Canvas:
    """Reusable draw helpers shared by every component."""

    def __init__(self, palette):
        self.pal = palette

    # ----------------------------------------------------------- text ----
    def put(self, img, text, org, color, scale=0.45, th=1):
        cv2.putText(img, text, org, FONT, scale, color, th, cv2.LINE_AA)

    def text_w(self, img, text, scale=0.45, th=1) -> int:
        return cv2.getTextSize(text, FONT, scale, th)[0][0]

    def label(self, img, text, org, color, scale=0.48, pad=3, th=1):
        """Text with a dark background so it stays readable over video."""
        tw = self.text_w(img, text, scale, th)
        th_h = cv2.getTextSize(text, FONT, scale, th)[0][1]
        x = max(0, min(int(org[0]), img.shape[1] - tw - 2 * pad))
        y = max(th_h + 2 * pad, min(int(org[1]), img.shape[0] - 2))
        cv2.rectangle(img, (x, y - th_h - 2 * pad),
                      (x + tw + 2 * pad, y + pad), self.pal.black, -1)
        self.put(img, text, (x + pad, y), color, scale, th)

    # ---------------------------------------------------------- shapes ---
    def glass(self, img, p1, p2, color, alpha):
        """Transparent glass tint inside a rectangle."""
        h, w = img.shape[:2]
        x1, y1 = max(0, int(p1[0])), max(0, int(p1[1]))
        x2, y2 = min(w, int(p2[0])), min(h, int(p2[1]))
        if x2 - x1 < 2 or y2 - y1 < 2:
            return
        roi = img[y1:y2, x1:x2]
        tint = np.empty_like(roi)
        tint[:, :] = color
        img[y1:y2, x1:x2] = cv2.addWeighted(roi, 1.0 - alpha, tint, alpha, 0)

    def strip(self, img, y, height, alpha=0.45):
        """Dark translucent horizontal strip (HUD bars)."""
        h, w = img.shape[:2]
        y2 = min(h, y + height)
        if y2 <= y:
            return
        s = img[y:y2, :]
        dark = np.empty_like(s)
        dark[:, :] = self.pal.black
        img[y:y2, :] = cv2.addWeighted(s, 1.0 - alpha, dark, alpha, 0)

    def brackets(self, img, p1, p2, color, thickness=2, length=16):
        """Drone-style corner brackets (instead of a full rectangle)."""
        x1, y1 = int(p1[0]), int(p1[1])
        x2, y2 = int(p2[0]), int(p2[1])
        L = max(4, min(length, (x2 - x1) // 2, (y2 - y1) // 2))
        for cx, cy, dx, dy in ((x1, y1, 1, 1), (x2, y1, -1, 1),
                               (x1, y2, 1, -1), (x2, y2, -1, -1)):
            cv2.line(img, (cx, cy), (cx + dx * L, cy), color, thickness,
                     cv2.LINE_AA)
            cv2.line(img, (cx, cy), (cx, cy + dy * L), color, thickness,
                     cv2.LINE_AA)

    def glow_rect(self, img, p1, p2, color, thickness=1):
        """Rectangle with a cheap two-pass glow."""
        cv2.rectangle(img, p1, p2, dim(color, 0.4), 3, cv2.LINE_AA)
        cv2.rectangle(img, p1, p2, color, thickness, cv2.LINE_AA)

    def conf_bar(self, img, x, y, value, color, width=54, height=4):
        """Small horizontal bar used as confidence / lock progress."""
        cv2.rectangle(img, (x, y), (x + width, y + height), self.pal.black, -1)
        cv2.rectangle(img, (x, y), (x + int(width * value), y + height),
                      color, -1)
