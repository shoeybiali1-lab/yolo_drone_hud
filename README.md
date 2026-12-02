# YOLO Drone HUD

Real-time object detection with a **military drone / UAV camera HUD** overlay.
Built on **YOLOv8 (Ultralytics) + OpenCV**.

![HUD Preview](sample_hud.jpg)

## Features

- Real-time detection from **webcam, phone IP camera, RTSP drone feed, video/image files**
- Military-style **corner-bracket boxes** with class label + confidence bar
- **Special targets** (Person / Bird / Airplane) get a **blinking light-blue glass frame**
  with `ACQ -> LOCK` progress bar, inner scan line and diamond marker
- Professional HUD: scrolling **compass tape**, **speed & altitude ladders**,
  **radar minimap** with target blips, sensor **scan sweep**, cinematic **vignette**, glow lines
- Stable track IDs (`TRK-01` ...) + cosmetic estimated distance (`EST`)
- Adaptive telemetry bars: REC, UAV ID, UTC clock, BAT, LINK, GPS, FPS

## Install (Windows CMD)

```bat
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

Or simply run `setup_and_run.bat` (inside the project folder).

## Run

```bat
python main.py --source 0
```

Press **Q** or **ESC** to exit. The YOLOv8n weights (`yolov8n.pt`) are
auto-downloaded on first run.

## Sources

| Source | Command |
| --- | --- |
| Webcam (laptop) | `--source 0` |
| Second / USB webcam | `--source 1` |
| Phone IP cam (IP Webcam app) | `--source http://192.168.1.5:8080/video` |
| Phone IP cam (DroidCam) | `--source http://192.168.1.5:4747/video` |
| Drone RTSP stream | `--source rtsp://192.168.1.100:8554/live` |
| Video file | `--source video.mp4` |
| Image file | `--source photo.jpg` |

Replace the IP with your own device IP (phone and PC must share the same Wi-Fi).

## Options

| Flag | Default | Description |
| --- | --- | --- |
| `--source` | `0` | webcam index / file path / http(s) / rtsp URL |
| `--model` | `yolov8n.pt` | any Ultralytics model (`yolov8s.pt`, ...) |
| `--conf` | `0.60` | confidence threshold (60 percent) |
| `--blink` | `1.5` | blink frequency (Hz) of special targets |
| `--thickness` | `2` | bracket line thickness |
| `--no-fx` | off | disable vignette + scan sweep (more FPS on weak PCs) |

## Architecture (SOLID)

```text
main.py                     composition root - the only place with concrete classes
drone_hud/
    config.py               data only: Palette, HudConfig, Telemetry, class maps
    source.py               FrameSource ABC + webcam / file / stream / image + factory
    app.py                  DroneHudApp orchestrator (frame pipeline + loop)
    detection/
        base.py             Detection DTO + Detector ABC
        yolo_detector.py    Ultralytics adapter
        tracker.py          stable track IDs (TRK-01 ...)
    rendering/
        base.py             HudContext + HudComponent ABC
        canvas.py           low-level drawing primitives
        effects.py          vignette + scan sweep
        telemetry.py        TelemetryProvider ABC + simulator
        components.py       HUD elements + HudRenderer
        targets.py          box styles: NormalBoxRenderer / GlassLockBoxRenderer
tests/
    test_tracker.py         unit tests (python tests/test_tracker.py)
```

| Principle | Where it lives |
| --- | --- |
| **S**ingle Responsibility | detector, tracker, canvas, effects, components, overlay, app each do exactly one job |
| **O**pen/Closed | new HUD element = new `HudComponent` + `hud.add()`; new source type = new `FrameSource`; new box style = new `BoxRenderer` - no existing code changes |
| **L**iskov Substitution | `WebcamSource` / `VideoFileSource` / `StreamSource` / `ImageFileSource` are interchangeable behind `FrameSource` |
| **I**nterface Segregation | tiny interfaces only: `Detector.detect()`, `FrameSource.read()`, `HudComponent.draw()`, `BoxRenderer.draw()` |
| **D**ependency Inversion | `DroneHudApp` depends on abstractions (Detector / FrameSource / overlay / HudRenderer / TelemetryProvider); `main.py` injects the concrete classes |

## Notes

- Compass / altitude / speed / battery / link values are **simulated telemetry**
  rendered for the HUD look (real UAV telemetry would require the drone SDK).
- `EST` distance is a size-based estimate, **not** a real measurement.
- Special classes use COCO ids: person `0`, airplane `4`, bird `14`.
- Tested with Python 3.10+ / ultralytics 8.x.

## Persian quick start (راهنمای سریع)

```bat
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python main.py --source 0
```

کادر اشیا به سبک دوربین پهباد است؛ انسان / پرنده / هواپیما داخل فریم شیشه‌ای
آبی کمرنگ و چشمک‌زن قرار می‌گیرند. خروج با کلید Q یا ESC.
