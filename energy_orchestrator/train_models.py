from __future__ import annotations

import joblib
import math
import pandas as pd
from pathlib import Path
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error
from sklearn.model_selection import train_test_split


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


def train_models(dataset_csv: str, output_dir: str) -> tuple[Path, Path]:
    data = pd.read_csv(dataset_csv)
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)

    train_data, test_data = train_test_split(data, test_size=0.2, random_state=42)

    power_model = RandomForestRegressor(n_estimators=100, random_state=42)
    power_model.fit(train_data[POWER_FEATURES], train_data["total_power_w"])
    power_predictions = power_model.predict(test_data[POWER_FEATURES])
    power_mae = mean_absolute_error(test_data["total_power_w"], power_predictions)
    power_rmse = math.sqrt(mean_squared_error(test_data["total_power_w"], power_predictions))

    performance_model = RandomForestRegressor(n_estimators=100, random_state=42)
    performance_model.fit(train_data[PERFORMANCE_FEATURES], train_data["images_per_minute"])
    performance_predictions = performance_model.predict(test_data[PERFORMANCE_FEATURES])
    performance_mae = mean_absolute_error(test_data["images_per_minute"], performance_predictions)
    performance_rmse = math.sqrt(mean_squared_error(test_data["images_per_minute"], performance_predictions))

    print("Model evaluation:")
    print(f"- Power model MAE: {power_mae:.4f}")
    print(f"- Power model RMSE: {power_rmse:.4f}")
    print(f"- Performance model MAE: {performance_mae:.4f}")
    print(f"- Performance model RMSE: {performance_rmse:.4f}")

    power_path = out / "power_model.joblib"
    performance_path = out / "performance_model.joblib"
    joblib.dump(power_model, power_path)
    joblib.dump(performance_model, performance_path)
    return power_path, performance_path
