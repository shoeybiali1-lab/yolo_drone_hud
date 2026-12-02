"""Entry point + composition root: builds the object graph, runs the app.

This is the ONLY place where concrete classes are instantiated; everything
below depends on abstractions (Dependency Inversion).
"""
import argparse


def parse_args():
    ap = argparse.ArgumentParser(
        description="YOLOv8 object detection with UAV / drone camera HUD")
    ap.add_argument("--source", default="0",
                    help="webcam index (0) or video/image path or http/rtsp URL")
    ap.add_argument("--model", default="yolov8n.pt",
                    help="ultralytics model (yolov8n.pt / yolov8s.pt ...)")
    ap.add_argument("--conf", type=float, default=0.60,
                    help="confidence threshold (default 0.60 = 60 percent)")
    ap.add_argument("--blink", type=float, default=1.5,
                    help="blink frequency (Hz) for special targets")
    ap.add_argument("--thickness", type=int, default=2,
                    help="bracket line thickness")
    ap.add_argument("--no-fx", action="store_true",
                    help="disable vignette + scan sweep (more FPS)")
    return ap.parse_args()


def build_app(args):
    """Compose the application from the parsed CLI arguments."""
    from drone_hud.app import DroneHudApp
    from drone_hud.config import HudConfig
    from drone_hud.detection.tracker import TrackState
    from drone_hud.detection.yolo_detector import YoloDetector
    from drone_hud.rendering.components import HudRenderer
    from drone_hud.rendering.effects import CameraFx
    from drone_hud.rendering.targets import TargetOverlay
    from drone_hud.rendering.telemetry import SimulatedTelemetry
    from drone_hud.source import create_source

    cfg = HudConfig(conf=args.conf, blink_hz=args.blink,
                    thickness=args.thickness, fx_enabled=not args.no_fx)
    return DroneHudApp(
        source=create_source(args.source),
        detector=YoloDetector(args.model, conf=args.conf),
        tracker=TrackState(),
        overlay=TargetOverlay(palette=cfg.palette, thickness=args.thickness,
                              lock_seconds=cfg.lock_seconds),
        hud=HudRenderer(cfg.palette),
        telemetry=SimulatedTelemetry(),
        fx=CameraFx(enabled=cfg.fx_enabled),
        cfg=cfg,
    )


def main():
    build_app(parse_args()).run(display=True)


if __name__ == "__main__":
    main()
