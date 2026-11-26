from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List

from .devices import PowerPlug


@dataclass
class ConsumptionSample:
    timestamp: datetime
    device_name: str
    power_w: float
    energy_wh: float


@dataclass
class ConsumptionMeter:
    samples: List[ConsumptionSample] = field(default_factory=list)
    total_energy_wh: float = 0.0

    def measure_device(self, device_name: str, power_w: float, elapsed_seconds: float) -> ConsumptionSample:
        energy_wh = power_w * (elapsed_seconds / 3600.0)
        self.total_energy_wh += energy_wh
        sample = ConsumptionSample(datetime.now(), device_name, power_w, energy_wh)
        self.samples.append(sample)
        return sample

    def measure_total_power(self, plugs: Dict[str, PowerPlug]) -> float:
        return sum(plug.read_power() for plug in plugs.values())

    def measure_total_energy(self, total_power_w: float, elapsed_seconds: float) -> float:
        energy_wh = total_power_w * (elapsed_seconds / 3600.0)
        self.total_energy_wh += energy_wh
        return energy_wh
