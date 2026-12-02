"""HUD abstractions (OCP + DIP): components plug into any renderer."""
from abc import ABC, abstractmethod
from dataclasses import dataclass

from drone_hud.config import Telemetry


@dataclass(frozen=True)
class HudContext:
    """Everything a component may need for one frame (plain data)."""
    t: float
    fps: float
    conf: float
    blink_hz: float
    telemetry: Telemetry
    targets: tuple            # ((nx, ny, is_special), ...) for the radar
    n_objects: int
    n_special: int


class HudComponent(ABC):
    """One self-contained HUD element.

    Open/Closed Principle: add new elements by implementing this and
    registering the instance with HudRenderer.add() - no existing code
    needs to change.
    """

    @abstractmethod
    def draw(self, img, ctx, canvas) -> None:
        """Draw this element onto img (BGR ndarray)."""
