from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import joblib
import pandas as pd

from .dataset_generator import POWER_FEATURES, PERFORMANCE_FEATURES


@dataclass
class Configuration:
    edge_on: int
    cloud_on: int
    camera_on: int
    lamp_on: int
    edge_cpu_utilization: float
    cloud_cpu_utilization: float
    throttling_level: float
    workload_distribution: float


@dataclass
class PredictionResult:
    predicted_power_w: float
    predicted_images_per_minute: float
    feasible: bool

    @property
    def energy_per_image(self) -> float:
        if self.predicted_images_per_minute <= 0:
            return float("inf")
        return self.predicted_power_w / self.predicted_images_per_minute


class AdaptationEngine:
    def __init__(self, power_model_path: str, performance_model_path: str, max_power_w: float = 1000.0, min_images_per_minute: float = 1.0):
        self.power_model = joblib.load(power_model_path)
        self.performance_model = joblib.load(performance_model_path)
        self.max_power_w = max_power_w
        self.min_images_per_minute = min_images_per_minute

    def predict(self, config: Configuration) -> PredictionResult:
        frame = pd.DataFrame([
            {
                "edge_on": config.edge_on,
                "cloud_on": config.cloud_on,
                "camera_on": config.camera_on,
                "lamp_on": config.lamp_on,
                "edge_cpu_utilization": config.edge_cpu_utilization,
                "cloud_cpu_utilization": config.cloud_cpu_utilization,
                "throttling_level": config.throttling_level,
                "workload_distribution": config.workload_distribution,
            }
        ])
        power = float(self.power_model.predict(frame[POWER_FEATURES])[0])
        performance = float(self.performance_model.predict(frame[PERFORMANCE_FEATURES])[0])
        feasible = power <= self.max_power_w and performance >= self.min_images_per_minute
        return PredictionResult(power, performance, feasible)

    def power_on_off(self, config: Configuration, device: str, state: int) -> Configuration:
        updated = Configuration(**config.__dict__)
        setattr(updated, f"{device}_on", state)
        return updated

    def throttle(self, config: Configuration, level: float) -> Configuration:
        updated = Configuration(**config.__dict__)
        updated.throttling_level = level
        return updated

    def reallocate_workload(self, config: Configuration, workload_distribution: float) -> Configuration:
        updated = Configuration(**config.__dict__)
        updated.workload_distribution = workload_distribution
        return updated

    def build_energy_candidate_space(self, base: Configuration) -> list[tuple[str, Configuration]]:
        candidates: list[tuple[str, Configuration]] = [("normal", base)]

        for level in (0.9, 0.7, 0.5, 0.3):
            candidates.append((f"throttled_{level}", self.throttle(base, level)))

        for workload in (0.9, 0.7, 0.5):
            candidates.append((f"cloud_assisted_{workload}", self.reallocate_workload(base, workload)))

        for cloud_state in (1, 0):
            for lamp_state in (1, 0):
                updated = self.power_on_off(base, "cloud", cloud_state)
                updated = self.power_on_off(updated, "lamp", lamp_state)
                label = f"cloud_{'on' if cloud_state else 'off'}_lamp_{'on' if lamp_state else 'off'}"
                candidates.append((label, updated))

        combined = self.power_on_off(base, "cloud", 1)
        combined = self.power_on_off(combined, "lamp", 0)
        for level in (0.8, 0.6, 0.4):
            candidates.append((f"cloud_on_lamp_off_throttled_{level}", self.throttle(combined, level)))

        return candidates
