"""Stable track IDs over time (SRP: identity only, no drawing, no IO)."""
import math
from dataclasses import dataclass

from drone_hud.detection.base import Detection


@dataclass(frozen=True)
class Track:
    """Identity info of one detection in the current frame."""
    id: int
    t_first: float
    t_last: float


class TrackState:
    """Center-distance matching: same-class nearest track keeps its ID."""

    def __init__(self, max_dist: float = 140.0, ttl: float = 2.0):
        self._tracks = {}
        self._next_id = 1
        self._max_dist = max_dist
        self._ttl = ttl

    def update(self, detections: list, t: float) -> list:
        """detections: list[Detection] -> list[Track] (same order)."""
        tracks = []
        for det in detections:
            cx, cy = det.center
            best, best_d = None, 1e9
            for tid, tr in self._tracks.items():
                if tr["cls"] != det.class_id:
                    continue
                d = math.hypot(tr["cx"] - cx, tr["cy"] - cy)
                if d < best_d:
                    best, best_d = tid, d
            if best is not None and best_d < self._max_dist:
                tr = self._tracks[best]
                tr.update(cx=cx, cy=cy, t_last=t)
                tracks.append(Track(best, tr["t_first"], t))
            else:
                tid = self._next_id
                self._next_id += 1
                self._tracks[tid] = dict(cx=cx, cy=cy, cls=det.class_id,
                                         t_first=t, t_last=t)
                tracks.append(Track(tid, t, t))
        expired = [k for k, v in self._tracks.items()
                   if t - v["t_last"] > self._ttl]
        for k in expired:
            del self._tracks[k]
        return tracks

    def active_count(self) -> int:
        return len(self._tracks)
