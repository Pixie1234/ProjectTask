from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime
import math
import random


class SmartPlugKind(str, Enum):
    P100 = "P100"
    P110 = "P110"


@dataclass
class Device(ABC):
    name: str
    is_on: bool = False

    def power_on(self) -> None:
        self.is_on = True

    def power_off(self) -> None:
        self.is_on = False

    @abstractmethod
    def get_power(self) -> float:
        raise NotImplementedError


@dataclass
class Computer(Device):
    base_power_w: float = 0.0
    idle_power_w: float = 0.0
    cpu_utilization: float = 0.0
    throttle_level: float = 1.0

    def set_cpu_utilization(self, utilization: float) -> None:
        if not math.isfinite(utilization):
            raise ValueError("CPU utilization must be finite.")
        self.cpu_utilization = max(0.0, min(utilization, 1.0))

    def throttle(self, level: float) -> None:
        if not math.isfinite(level):
            raise ValueError("Throttle level must be finite.")
        self.throttle_level = max(0.1, min(level, 1.0))

    def get_power(self) -> float:
        if not self.is_on:
            return 0.0
        dynamic = self.base_power_w * self.cpu_utilization * self.throttle_level
        return self.idle_power_w + dynamic


@dataclass
class EdgeComputer(Computer):
    base_power_w: float = 55.0
    idle_power_w: float = 20.0


@dataclass
class CloudComputer(Computer):
    base_power_w: float = 180.0
    idle_power_w: float = 60.0


@dataclass
class Camera(Device):
    idle_power_w: float = 3.0
    processing_power_w: float = 3.0
    processing_load: float = 0.0

    def set_processing_load(self, load: float) -> None:
        self.processing_load = max(0.0, min(load, 1.0))

    def capture_frame(self) -> dict:
        if not self.is_on:
            raise RuntimeError("Camera is off.")

        return {
            "timestamp": datetime.now().isoformat(timespec="seconds"),
            "frame_id": random.randint(1000, 9999),
            "width": 1920,
            "height": 1080,
            "brightness": round(random.uniform(0.2, 0.9), 3),
        }

    def get_power(self) -> float:
        if not self.is_on:
            return 0.0

        return self.idle_power_w + (self.processing_power_w * self.processing_load)


@dataclass
class Lamp(Device):
    startup_power_w: float = 0.0
    active_power_w: float = 0.0
    variation_w: float = 2.0
    _first_reading: bool = field(default=True, init=False, repr=False)

    def power_on(self) -> None:
        super().power_on()
        self._first_reading = True

    def get_power(self) -> float:
        if not self.is_on:
            return 0.0
        if self._first_reading:
            self._first_reading = False
            return self.startup_power_w or self.active_power_w

        low = max(0.0, self.active_power_w - self.variation_w)
        high = self.active_power_w + self.variation_w
        return round(random.uniform(low, high), 2)


@dataclass
class PowerPlug:
    name: str
    device: Device
    kind: SmartPlugKind = SmartPlugKind.P110

    def read_power(self) -> float:
        if self.kind != SmartPlugKind.P110:
            raise NotImplementedError("This smart plug model does not support power measurement.")
        return self.device.get_power()

    def switch_on(self) -> None:
        self.device.power_on()

    def switch_off(self) -> None:
        self.device.power_off()
