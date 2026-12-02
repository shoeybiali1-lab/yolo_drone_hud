"""Unit tests for the tracker (pure Python, no cv2 needed).

Run:  python tests/test_tracker.py      (or: pytest tests/)
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from drone_hud.detection.base import Detection
from drone_hud.detection.tracker import TrackState


def det(x1, y1, x2, y2, cls=0):
    return Detection(x1, y1, x2, y2, cls, "person", 0.9)


def test_same_object_keeps_id():
    tracker = TrackState()
    t1 = tracker.update([det(100, 100, 200, 200)], t=0.0)
    t2 = tracker.update([det(105, 103, 205, 203)], t=0.1)
    assert t1[0].id == t2[0].id


def test_new_object_gets_new_id():
    tracker = TrackState()
    t1 = tracker.update([det(100, 100, 200, 200)], t=0.0)
    t2 = tracker.update([det(600, 400, 700, 500)], t=0.1)
    assert t1[0].id != t2[0].id


def test_expired_track_is_removed():
    tracker = TrackState(ttl=1.0)
    tracker.update([det(100, 100, 200, 200)], t=0.0)
    tracker.update([det(105, 103, 205, 203)], t=0.1)
    assert tracker.active_count() == 1
    tracker.update([det(600, 400, 700, 500)], t=5.0)
    assert tracker.active_count() == 1


def test_classes_do_not_match_each_other():
    tracker = TrackState()
    t1 = tracker.update([det(100, 100, 200, 200, cls=0)], t=0.0)
    t2 = tracker.update([det(100, 100, 200, 200, cls=14)], t=0.1)
    assert t1[0].id != t2[0].id


if __name__ == "__main__":
    test_same_object_keeps_id()
    test_new_object_gets_new_id()
    test_expired_track_is_removed()
    test_classes_do_not_match_each_other()
    print("[OK] tracker tests passed")
