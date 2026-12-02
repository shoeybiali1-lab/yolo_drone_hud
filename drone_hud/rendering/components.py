"""Concrete HUD components (OCP: each element is a replaceable plugin)."""
import math

import cv2
import numpy as np

from drone_hud.rendering.base import HudComponent
from drone_hud.rendering.canvas import Canvas, dim, pulse


class ScreenFrameComponent(HudComponent):
    """Big glowing brackets at the four screen corners."""

    def draw(self, img, ctx, canvas):
        h, w = img.shape[:2]
        m, L = 18, 46
        green = canvas.pal.hud_green
        for cx, cy, dx, dy in ((m, m, 1, 1), (w - m, m, -1, 1),
                               (m, h - m, 1, -1), (w - m, h - m, -1, -1)):
            cv2.line(img, (cx, cy), (cx + dx * L, cy), dim(green, 0.35), 3,
                     cv2.LINE_AA)
            cv2.line(img, (cx, cy), (cx, cy + dy * L), dim(green, 0.35), 3,
                     cv2.LINE_AA)
            cv2.line(img, (cx, cy), (cx + dx * L, cy), green, 1, cv2.LINE_AA)
            cv2.line(img, (cx, cy), (cx, cy + dy * L), green, 1, cv2.LINE_AA)


class CrosshairComponent(HudComponent):
    """Glowing center reticle with small side wings."""

    def draw(self, img, ctx, canvas):
        h, w = img.shape[:2]
        cx, cy = w // 2, h // 2
        gap, ln = 16, 28
        green = canvas.pal.hud_green
        for a, b, c, d in ((cx - gap - ln, cy, cx - gap, cy),
                           (cx + gap, cy, cx + gap + ln, cy),
                           (cx, cy - gap - ln, cx, cy - gap),
                           (cx, cy + gap, cx, cy + gap + ln)):
            cv2.line(img, (a, b), (c, d), dim(green, 0.35), 3, cv2.LINE_AA)
            cv2.line(img, (a, b), (c, d), green, 1, cv2.LINE_AA)
        cv2.circle(img, (cx, cy), 4, green, 1, cv2.LINE_AA)
        cv2.circle(img, (cx, cy), 1, green, -1, cv2.LINE_AA)
        for s in (-1, 1):
            x0 = cx + s * (gap + ln + 10)
            cv2.line(img, (x0, cy), (x0 + s * 14, cy), dim(green, 0.6), 1,
                     cv2.LINE_AA)


class TopBarComponent(HudComponent):
    """Top strip: REC dot, camera id, UTC clock (+ telemetry if it fits)."""

    def draw(self, img, ctx, canvas):
        h, w = img.shape[:2]
        pal = canvas.pal
        canvas.strip(img, 0, 36)
        rec_on = pulse(ctx.t, 1.0) > 0.5
        cv2.circle(img, (76, 17), 5, pal.red if rec_on else pal.gray, -1,
                   cv2.LINE_AA)
        canvas.put(img, "REC", (88, 22), pal.white)
        canvas.put(img, "UAV-01 | YOLO LIVE", (132, 22), pal.hud_green)
        utc_x = w - canvas.text_w(img, ctx.telemetry.utc) - 76
        canvas.put(img, ctx.telemetry.utc, (utc_x, 22), pal.white)

        tele = (f"ALT {ctx.telemetry.alt_m:5.1f}M   "
                f"SPD {ctx.telemetry.speed_kmh:4.1f}KM/H   "
                f"HDG {ctx.telemetry.heading_deg:03d}DEG")
        if canvas.text_w(img, tele) < w // 2 - 150:
            canvas.put(img, tele, (76, 48), dim(pal.white, 0.9), 0.4, 1)


class CompassComponent(HudComponent):
    """Scrolling heading tape (N/E/S/W ticks) under the top bar."""

    def draw(self, img, ctx, canvas):
        h, w = img.shape[:2]
        hdg = ctx.telemetry.heading_deg
        y0, half = 56, 130
        x0, x1 = w // 2 - half, w // 2 + half
        col = dim(canvas.pal.hud_green, 0.55)
        cv2.line(img, (x0, y0), (x1, y0), col, 1, cv2.LINE_AA)
        for deg in range(-180, 181, 15):
            a = (hdg + deg) % 360
            x = w // 2 + int(deg * 2.0)
            if x < x0 + 6 or x > x1 - 6:
                continue
            big = a % 90 == 0
            cv2.line(img, (x, y0), (x, y0 + (9 if big else 5)),
                     canvas.pal.white if big else col, 1, cv2.LINE_AA)
            if big:
                lbl = {0: "N", 90: "E", 180: "S", 270: "W"}.get(a % 360)
                if lbl:
                    canvas.put(img, lbl, (x - 4, y0 + 20),
                               canvas.pal.hud_green, 0.42, 1)
        cv2.line(img, (w // 2, y0 - 2), (w // 2 - 5, y0 - 9),
                 canvas.pal.white, 1, cv2.LINE_AA)
        cv2.line(img, (w // 2, y0 - 2), (w // 2 + 5, y0 - 9),
                 canvas.pal.white, 1, cv2.LINE_AA)
        canvas.put(img, f"HDG {hdg:03d}", (x1 + 10, y0 + 6),
                   dim(canvas.pal.hud_green, 0.8), 0.4, 1)


class LadderComponent(HudComponent):
    """Scrolling tape for speed (side='L') or altitude (side='R').

    The value comes from ctx through value_of, so one class serves both.
    """

    def __init__(self, side: str, step: int, ppu: float, unit: str,
                 value_of):
        self._side = side
        self._step = step
        self._ppu = ppu
        self._unit = unit
        self._value_of = value_of            # ctx -> float

    def draw(self, img, ctx, canvas):
        h, w = img.shape[:2]
        cy = h // 2
        value = self._value_of(ctx)
        if self._side == "L":
            x_out, x_in = 24, 46
        else:
            x_out, x_in = w - 24, w - 46
        col = dim(canvas.pal.hud_green, 0.5)
        base = int(round(value / self._step)) * self._step
        for i in range(-3, 4):
            v = base + i * self._step
            if v < 0:
                continue
            y = int(cy - (v - value) * self._ppu)
            if not (cy - 75 <= y <= cy + 75) or abs(y - cy) < 13:
                continue
            cv2.line(img, (x_out, y), (x_in, y), col, 1, cv2.LINE_AA)
            lbl = f"{v}"
            if self._side == "L":
                canvas.put(img, lbl,
                           (x_out - canvas.text_w(img, lbl, 0.36) - 3, y + 4),
                           dim(canvas.pal.hud_green, 0.75), 0.36, 1)
            else:
                canvas.put(img, lbl, (x_out + 3, y + 4),
                           dim(canvas.pal.hud_green, 0.75), 0.36, 1)
        tri = np.array([[x_in, cy - 4], [x_in, cy + 4],
                        [x_in + (5 if self._side == "L" else -5), cy]], np.int32)
        cv2.fillPoly(img, [tri], canvas.pal.hud_green)
        txt = f"{value:.0f} {self._unit}"
        if self._side == "L":
            canvas.put(img, txt, (x_in + 8, cy + 4), canvas.pal.white, 0.4, 1)
        else:
            canvas.put(img, txt,
                       (x_in - 8 - canvas.text_w(img, txt, 0.4), cy + 4),
                       canvas.pal.white, 0.4, 1)


class RadarComponent(HudComponent):
    """Radar minimap: rotating sweep + blips of all detected objects."""

    def __init__(self, x: int = 86, y_from_bottom: int = 108, radius: int = 40):
        self._x = x
        self._y_from_bottom = y_from_bottom
        self._r = radius

    def draw(self, img, ctx, canvas):
        h, w = img.shape[:2]
        cx, cy = self._x, h - self._y_from_bottom
        r = self._r
        col = dim(canvas.pal.hud_green, 0.5)
        cv2.circle(img, (cx, cy), r, col, 1, cv2.LINE_AA)
        cv2.circle(img, (cx, cy), r // 2, dim(canvas.pal.hud_green, 0.3), 1,
                   cv2.LINE_AA)
        cv2.line(img, (cx - r, cy), (cx + r, cy),
                 dim(canvas.pal.hud_green, 0.25), 1, cv2.LINE_AA)
        cv2.line(img, (cx, cy - r), (cx, cy + r),
                 dim(canvas.pal.hud_green, 0.25), 1, cv2.LINE_AA)
        ang0 = (ctx.t * 1.5) % (2 * math.pi)
        for k, kA in enumerate((0.9, 0.5, 0.25)):
            ang = ang0 - k * 0.12
            x2 = cx + int(math.cos(ang) * r)
            y2 = cy + int(math.sin(ang) * r)
            cv2.line(img, (cx, cy), (x2, y2),
                     dim(canvas.pal.hud_green, kA), 1, cv2.LINE_AA)
        cv2.circle(img, (cx, cy), 2, canvas.pal.hud_green, -1, cv2.LINE_AA)
        for nx, ny, special in ctx.targets:
            bx = cx - r + int(nx * 2 * r)
            by = cy - r + int(ny * 2 * r)
            if special and pulse(ctx.t, 2.0) > 0.4:
                cv2.circle(img, (bx, by), 3, canvas.pal.hud_cyan, -1,
                           cv2.LINE_AA)
                cv2.circle(img, (bx, by), 5, dim(canvas.pal.hud_cyan), 1,
                           cv2.LINE_AA)
            elif not special:
                cv2.circle(img, (bx, by), 2, dim(canvas.pal.hud_green, 0.8),
                           -1, cv2.LINE_AA)


class BottomBarComponent(HudComponent):
    """Bottom strip: adaptive stats, battery, link, GPS."""

    def draw(self, img, ctx, canvas):
        h, w = img.shape[:2]
        pal = canvas.pal
        canvas.strip(img, h - 30, 30)
        tel = ctx.telemetry
        if w >= 1000:
            left = (f"OBJ {ctx.n_objects:02d}   SPCL {ctx.n_special:02d}   "
                    f"CONF {ctx.conf:.2f}   FPS {ctx.fps:4.1f}")
            right = (f"BAT {tel.battery_pct:4.1f}%   LINK {tel.link_pct:4.1f}%"
                     f"   GPS 35.6892N 051.3890E")
        else:
            left = (f"OBJ {ctx.n_objects:02d}  SPCL {ctx.n_special:02d}  "
                    f"FPS {ctx.fps:.0f}")
            right = f"BAT {tel.battery_pct:.0f}%  GPS 35.68N 051.38E"
        canvas.put(img, left, (76, h - 14), pal.hud_green)
        canvas.put(img, right, (w - canvas.text_w(img, right) - 76, h - 14),
                   pal.white)


class LockBannerComponent(HudComponent):
    """Blinking banner when at least one special target is visible."""

    def draw(self, img, ctx, canvas):
        if ctx.n_special and pulse(ctx.t, ctx.blink_hz * 0.5) > 0.35:
            h, w = img.shape[:2]
            banner = ">>> TARGET LOCKED <<<"
            canvas.label(img, banner,
                         (w // 2 - canvas.text_w(img, banner, 0.55, 2) // 2,
                          h - 48),
                         canvas.pal.hud_cyan, 0.55, th=2)


#: default scene layout (order matters: bars first, banner last)
DEFAULT_COMPONENTS = (
    TopBarComponent(),
    BottomBarComponent(),
    ScreenFrameComponent(),
    CrosshairComponent(),
    CompassComponent(),
    LadderComponent("L", 5, 3, "KM/H", lambda c: c.telemetry.speed_kmh),
    LadderComponent("R", 10, 3, "M", lambda c: c.telemetry.alt_m),
    RadarComponent(),
    LockBannerComponent(),
)


class HudRenderer:
    """Draws every registered component (OCP: extend via add())."""

    def __init__(self, palette, components=None):
        self.canvas = Canvas(palette)
        self.components = list(DEFAULT_COMPONENTS if components is None
                               else components)

    def add(self, component: HudComponent):
        self.components.append(component)

    def draw(self, img, ctx):
        for component in self.components:
            component.draw(img, ctx, self.canvas)
