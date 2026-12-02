"""Detection abstractions (ISP + DIP): one tiny interface, plain DTOs."""
from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class Detection:
    """One detected object (plain data, no framework types)."""
    x1: int
    y1: int
    x2: int
    y2: int
    class_id: int
    class_name: str
    confidence: float

    @property
    def center(self):
        return (self.x1 + self.x2) // 2, (self.y1 + self.y2) // 2

    @property
    def height(self) -> int:
        return max(1, self.y2 - self.y1)


class Detector(ABC):
    """Any object detector implements only this (Interface Segregation)."""

    @abstractmethod
    def detect(self, frame) -> list:
        """frame: BGR ndarray -> list[Detection]"""
