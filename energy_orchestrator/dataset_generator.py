from __future__ import annotations

import csv
import random
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import List


POWER_FEATURES = [
    "edge_on",
    "cloud_on",
    "camera_on",
    "lamp_on",
    "edge_cpu_utilization",
    "cloud_cpu_utilization",
    "throttling_level",
    "workload_distribution",
]

PERFORMANCE_FEATURES = [
    "edge_on",
    "cloud_on",
    "camera_on",
    "edge_cpu_utilization",
    "cloud_cpu_utilization",
    "throttling_level",
    "workload_distribution",
]


@dataclass
class ScenarioRow:
    edge_on: int
    cloud_on: int
    camera_on: int
    lamp_on: int
    edge_cpu_utilization: float
    cloud_cpu_utilization: float
    throttling_level: float
    workload_distribution: float
    total_power_w: float
    images_per_minute: float
    valid: int


def estimate_total_power(edge_on: int, cloud_on: int, camera_on: int, lamp_on: int, edge_cpu: float, cloud_cpu: float, throttle: float) -> float:
    total = 0.0
    if edge_on:
        total += 20.0 + 55.0 * edge_cpu * throttle
    if cloud_on:
        total += 60.0 + 180.0 * cloud_cpu * throttle
    if camera_on:
        total += 6.0
    if lamp_on:
        total += 40.0
    return total


def estimate_images_per_minute(edge_on: int, cloud_on: int, camera_on: int, edge_cpu: float, cloud_cpu: float, workload: float, throttle: float) -> float:
    if not camera_on:
        return 0.0
    base = 1.0 + 10.0 * workload
    edge_factor = (0.5 + edge_cpu) if edge_on else 0.2
    cloud_factor = (0.5 + cloud_cpu) if cloud_on else 0.1
    return max(0.0, base * (edge_factor + cloud_factor) * throttle)


def generate_dataset(output_csv: str, rows: int = 300, seed: int = 7) -> Path:
    random.seed(seed)
    path = Path(output_csv)
    path.parent.mkdir(parents=True, exist_ok=True)

    records: List[ScenarioRow] = []
    for _ in range(rows):
        edge_on = random.randint(0, 1)
        cloud_on = random.randint(0, 1)
        camera_on = random.randint(0, 1)
        lamp_on = random.randint(0, 1)
        edge_cpu = round(random.uniform(0.0, 1.0), 3)
        cloud_cpu = round(random.uniform(0.0, 1.0), 3)
        throttle = round(random.uniform(0.2, 1.0), 3)
        workload = round(random.uniform(0.0, 1.0), 3)

        total_power = round(
            estimate_total_power(edge_on, cloud_on, camera_on, lamp_on, edge_cpu, cloud_cpu, throttle),
            3,
        )
        images_per_minute = round(
            estimate_images_per_minute(edge_on, cloud_on, camera_on, edge_cpu, cloud_cpu, workload, throttle),
            3,
        )
        valid = int(images_per_minute >= 1.0 and total_power <= 1000.0)

        records.append(
            ScenarioRow(
                edge_on,
                cloud_on,
                camera_on,
                lamp_on,
                edge_cpu,
                cloud_cpu,
                throttle,
                workload,
                total_power,
                images_per_minute,
                valid,
            )
        )

    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(asdict(records[0]).keys()))
        writer.writeheader()
        for record in records:
            writer.writerow(asdict(record))

    return path
