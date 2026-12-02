"""Ultralytics YOLO adapter (DIP: the heavy dependency stays behind Detector)."""
from ultralytics import YOLO

from drone_hud.detection.base import Detection, Detector


class YoloDetector(Detector):
    """Detects objects with any Ultralytics model, returns plain DTOs."""

    def __init__(self, model_path: str = "yolov8n.pt", conf: float = 0.60):
        self._model = YOLO(model_path)
        self._conf = conf

    def detect(self, frame) -> list:
        result = self._model.predict(frame, conf=self._conf, verbose=False)[0]
        detections = []
        for box in result.boxes:
            x1, y1, x2, y2 = (int(v) for v in box.xyxy[0].tolist())
            cls_id = int(box.cls[0])
            detections.append(Detection(
                x1=x1, y1=y1, x2=x2, y2=y2,
                class_id=cls_id,
                class_name=str(self._model.names.get(cls_id, cls_id)),
                confidence=float(box.conf[0]),
            ))
        return detections
