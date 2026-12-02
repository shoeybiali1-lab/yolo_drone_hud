"""Telemetry providers (DIP): the HUD consumes Telemetry, not its source."""
import math
import time
from abc import ABC, abstractmethod

from drone_hud.config import Telemetry


class TelemetryProvider(ABC):
    """Any telemetry source (simulated or real UAV link) implements this."""

    @abstractmethod
    def sample(self, t: float) -> Telemetry:
        """Return the telemetry snapshot for time t."""


class SimulatedTelemetry(TelemetryProvider):
    """Cosmetic flight data: ALT / SPD / HDG / BAT / LINK are simulated."""

    def sample(self, t: float) -> Telemetry:
        return Telemetry(
            alt_m=120 + 10 * math.sin(t * 0.25),
            speed_kmh=42 + 8 * math.sin(t * 0.40),
            heading_deg=int(t * 3) % 360,
            battery_pct=96 - 10 * (t % 600) / 600.0,
            link_pct=96 + 2 * math.sin(t * 0.7),
            utc=time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime(t)),
        )
