"""Application orchestrator (DIP: depends only on abstractions)."""
import time

import cv2

from drone_hud.config import SPECIAL_CLASSES, HudConfig
from drone_hud.rendering.base import HudContext


class DroneHudApp:
    """Runs source -> detector -> tracker -> overlays, one frame at a time.

    Every collaborator is injected, so any part can be swapped for a
    test double or another implementation without touching this class.
    """

    def __init__(self, source, detector, tracker, overlay, hud, telemetry,
                 fx, cfg: HudConfig | None = None,
                 window_title: str = "YOLO UAV HUD   (Q or ESC = exit)",
                 save_suffix: str = "_hud.jpg"):
        self._source = source
        self._detector = detector
        self._tracker = tracker
        self._overlay = overlay
        self._hud = hud
        self._telemetry = telemetry
        self._fx = fx
        self._cfg = cfg or HudConfig()
        self._window = window_title
        self._save_suffix = save_suffix

    # ------------------------------------------------------------ pipeline
    def process_frame(self, frame, t: float, fps: float = 30.0):
        """Push one frame through the pipeline; returns the annotated frame."""
        detections = self._detector.detect(frame)
        tracks = self._tracker.update(detections, t)

        targets, n_special = [], 0
        for det in detections:
            special = det.class_id in SPECIAL_CLASSES
            n_special += 1 if special else 0
            cx, cy = det.center
            targets.append((cx / frame.shape[1], cy / frame.shape[0], special))

        frame = self._fx.apply(frame, t)                 # video-look effects
        self._overlay.draw(frame, detections, tracks, t, self._cfg.blink_hz)
        ctx = HudContext(t=t, fps=fps, conf=self._cfg.conf,
                         blink_hz=self._cfg.blink_hz,
                         telemetry=self._telemetry.sample(t),
                         targets=tuple(targets),
                         n_objects=len(detections), n_special=n_special)
        self._hud.draw(frame, ctx)
        return frame

    # ---------------------------------------------------------------- loop
    def run(self, display: bool = True):
        if not self._source.open():
            raise SystemExit(f"[X] Cannot open source")
        win = self._window
        if display:
            cv2.namedWindow(win, cv2.WINDOW_NORMAL)
        fps, t_prev = 0.0, time.time()
        try:
            while True:
                ok, frame = self._source.read()
                if not ok:
                    break
                t = time.time()
                dt = t - t_prev
                t_prev = t
                if dt > 0:
                    fps = 0.9 * fps + 0.1 * (1.0 / dt)

                out = self.process_frame(frame, t, fps)
                if self._source.is_image:
                    self._save(out)
                    if display:
                        cv2.imshow(win, out)
                        cv2.waitKey(0)
                    break
                if display:
                    cv2.imshow(win, out)
                    if (cv2.waitKey(1) & 0xFF) in (ord("q"), 27):
                        break
        finally:
            self._source.release()
            if display:
                cv2.destroyAllWindows()

    def _save(self, frame):
        path = getattr(self._source, "path", None)
        if not path:
            return
        out_path = path.rsplit(".", 1)[0] + self._save_suffix
        cv2.imwrite(out_path, frame)
        print(f"[OK] saved -> {out_path}")
