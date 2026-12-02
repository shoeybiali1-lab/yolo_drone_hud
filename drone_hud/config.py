"""Central configuration: constants, palette, settings (SRP: data only)."""
from dataclasses import dataclass, field

# COCO class ids that trigger the blinking glass frame
SPECIAL_CLASSES = {0: "PERSON", 4: "AIRCRAFT", 14: "BIRD"}

# rough real height (m) per class, used for the cosmetic EST distance
REF_HEIGHT_M = {0: 1.7, 4: 25.0, 14: 0.35}
F_PX = 620.0  # virtual focal length for the EST distance


@dataclass(frozen=True)
class Palette:
    """All HUD colors in one place (BGR)."""
    hud_green: tuple = (150, 255, 130)
    hud_cyan: tuple = (255, 225, 160)
    glass_blue: tuple = (255, 215, 150)
    red: tuple = (70, 70, 255)
    white: tuple = (255, 255, 255)
    gray: tuple = (60, 60, 60)
    black: tuple = (15, 15, 15)


@dataclass(frozen=True)
class Telemetry:
    """Flight-telemetry snapshot rendered on the HUD."""
    alt_m: float
    speed_kmh: float
    heading_deg: int
    battery_pct: float
    link_pct: float
    utc: str


@dataclass(frozen=True)
class HudConfig:
    """Every knob of the overlay in one immutable object."""
    conf: float = 0.60          # confidence threshold (60 percent)
    blink_hz: float = 1.5       # blink frequency of special targets
    thickness: int = 2          # bracket thickness
    fx_enabled: bool = True     # vignette + scan sweep
    lock_seconds: float = 1.5   # ACQ -> LOCK duration
    palette: Palette = field(default_factory=Palette)
