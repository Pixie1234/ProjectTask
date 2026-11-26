from __future__ import annotations

import os
import time
from pathlib import Path

from .adaptation import AdaptationEngine, Configuration
from .consumption import ConsumptionMeter
from .devices import Camera, CloudComputer, EdgeComputer, Lamp, PowerPlug, SmartPlugKind
from .dataset_generator import generate_dataset
from .orchestrator import Orchestrator
from .train_models import train_models


def main() -> None:
    role = os.environ.get("ROLE")
    if role == "cloud":
        run_cloud()
        return

    if role == "edge":
        run_edge()
        return

    run_local()


def run_edge() -> None:
    base_dir = Path(__file__).resolve().parent
    artifacts_dir = Path(os.environ.get("ARTIFACT_DIR", str(base_dir / "artifacts")))
    models_dir = artifacts_dir / "models"

    power_model_path = models_dir / "power_model.joblib"
    performance_model_path = models_dir / "performance_model.joblib"

    wait_for_artifacts(power_model_path, performance_model_path)

    engine = AdaptationEngine(str(power_model_path), str(performance_model_path))
    orchestrator = Orchestrator(engine)

    base = Configuration(1, 1, 1, 1, 0.7, 0.5, 1.0, 0.6)
    candidates = engine.build_energy_candidate_space(base)

    decision = orchestrator.optimize_energy_aware(base)
    if decision is None:
        print("No feasible configuration found.")
        return

    print("Scenario comparison:")
    for item in orchestrator.summarize_candidates(candidates):
        prediction = item.prediction
        print(
            f"- {item.strategy}: power={prediction.predicted_power_w:.2f} W, "
            f"performance={prediction.predicted_images_per_minute:.2f} images/min, "
            f"energy_per_image={prediction.energy_per_image:.2f}, "
            f"feasible={prediction.feasible}"
        )

    print(f"Chosen strategy: {decision.strategy}")
    print(f"Predicted power: {decision.prediction.predicted_power_w:.2f} W")
    print(f"Predicted performance: {decision.prediction.predicted_images_per_minute:.2f} images/min")
    print(f"Energy per image: {decision.prediction.energy_per_image:.2f}")

    impossible_candidates = [
        ("too_strict", Configuration(0, 0, 1, 0, 0.0, 0.0, 0.2, 0.0))
    ]
    print(f"Infeasible configuration detected: {orchestrator.detect_infeasible(impossible_candidates)}")

    edge = EdgeComputer(name="edge", is_on=True, cpu_utilization=0.7)
    cloud = CloudComputer(name="cloud", is_on=True, cpu_utilization=0.5)
    camera = Camera(name="camera", is_on=True)
    lamp = Lamp(name="lamp", is_on=True, startup_power_w=46.0, active_power_w=40.0)
    plugs = {
        "edge": PowerPlug("edge_plug", edge),
        "cloud": PowerPlug("cloud_plug", cloud),
        "camera": PowerPlug("camera_plug", camera),
        "lamp": PowerPlug("lamp_plug", lamp),
    }
    meter = ConsumptionMeter()
    total_power = meter.measure_total_power(plugs)
    energy_wh = meter.measure_total_energy(total_power, 5)
    print(f"Measured total power: {total_power:.2f} W")
    print(f"Measured energy for 5s: {energy_wh:.4f} Wh")
    print("Simulated camera frames:")
    for frame in (camera.capture_frame() for _ in range(3)):
        print(f"- frame_id={frame['frame_id']}, brightness={frame['brightness']}, ts={frame['timestamp']}")
    print("Smart plug setup: P100 for control, P110 for power measurement")


def run_local() -> None:
    base_dir = Path(__file__).resolve().parent
    data_dir = base_dir / "data"
    models_dir = base_dir / "models"

    dataset_path = generate_dataset(str(data_dir / "synthetic_dataset.csv"), rows=400)
    power_model_path, performance_model_path = train_models(str(dataset_path), str(models_dir))

    engine = AdaptationEngine(str(power_model_path), str(performance_model_path))
    orchestrator = Orchestrator(engine)

    base = Configuration(1, 1, 1, 1, 0.7, 0.5, 1.0, 0.6)
    candidates = engine.build_energy_candidate_space(base)
    decision = orchestrator.optimize_energy_aware(base)

    print("Scenario comparison:")
    for item in orchestrator.summarize_candidates(candidates):
        prediction = item.prediction
        print(
            f"- {item.strategy}: power={prediction.predicted_power_w:.2f} W, "
            f"performance={prediction.predicted_images_per_minute:.2f} images/min, "
            f"energy_per_image={prediction.energy_per_image:.2f}, "
            f"feasible={prediction.feasible}"
        )

    if decision is None:
        print("No feasible configuration found.")
        return

    print(f"Chosen strategy: {decision.strategy}")
    print(f"Predicted power: {decision.prediction.predicted_power_w:.2f} W")
    print(f"Predicted performance: {decision.prediction.predicted_images_per_minute:.2f} images/min")
    print(f"Energy per image: {decision.prediction.energy_per_image:.2f}")

    impossible_candidates = [
        ("too_strict", Configuration(0, 0, 1, 0, 0.0, 0.0, 0.2, 0.0))
    ]
    print(f"Infeasible configuration detected: {orchestrator.detect_infeasible(impossible_candidates)}")

    edge = EdgeComputer(name="edge", is_on=True, cpu_utilization=0.7)
    cloud = CloudComputer(name="cloud", is_on=True, cpu_utilization=0.5)
    camera = Camera(name="camera", is_on=True)
    lamp = Lamp(name="lamp", is_on=True, startup_power_w=46.0, active_power_w=40.0)
    plugs = {
        "edge": PowerPlug("edge_plug", edge),
        "cloud": PowerPlug("cloud_plug", cloud),
        "camera": PowerPlug("camera_plug", camera),
        "lamp": PowerPlug("lamp_plug", lamp),
    }
    meter = ConsumptionMeter()
    total_power = meter.measure_total_power(plugs)
    energy_wh = meter.measure_total_energy(total_power, 5)
    print(f"Measured total power: {total_power:.2f} W")
    print(f"Measured energy for 5s: {energy_wh:.4f} Wh")
    print("Simulated camera frames:")
    for frame in (camera.capture_frame() for _ in range(3)):
        print(f"- frame_id={frame['frame_id']}, brightness={frame['brightness']}, ts={frame['timestamp']}")


def wait_for_artifacts(power_model_path: Path, performance_model_path: Path) -> None:
    deadline = time.time() + 30
    while not power_model_path.exists() or not performance_model_path.exists():
        if time.time() >= deadline:
            raise FileNotFoundError("Timed out waiting for cloud-trained models in the shared artifact directory.")
        print("Waiting for cloud-trained models...")
        time.sleep(1)


def run_cloud() -> None:
    base_dir = Path(__file__).resolve().parent
    artifacts_dir = Path(os.environ.get("ARTIFACT_DIR", str(base_dir / "artifacts")))
    data_dir = artifacts_dir / "data"
    models_dir = artifacts_dir / "models"

    dataset_path = generate_dataset(str(data_dir / "synthetic_dataset.csv"), rows=400)
    power_model_path, performance_model_path = train_models(str(dataset_path), str(models_dir))

    cloud = CloudComputer(name="cloud", is_on=True, cpu_utilization=0.9)
    plug = PowerPlug("cloud_plug", cloud, kind=SmartPlugKind.P110)
    meter = ConsumptionMeter()

    power = plug.read_power()
    energy_wh = meter.measure_total_energy(power, 5)

    print("Cloud container active")
    print("Heavy CV processing simulated")
    print(f"Cloud power estimate: {power:.2f} W")
    print(f"Cloud energy for 5s: {energy_wh:.4f} Wh")
    print(f"Models trained and stored at: {models_dir}")
    print("Smart plug setup: P100 for control, P110 for power measurement")


if __name__ == "__main__":
    main()
