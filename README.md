# new-vscode-project

Starter workspace.

## How to run

### Local

```bash
python3 -m energy_orchestrator.main
```

### Docker

```bash
docker build -t energy-orchestrator .
docker run --rm energy-orchestrator
```

### Docker Compose

```bash
docker compose up --build
```

Compose starts two services:
- `cloud`: generates synthetic data and trains the models
- `edge`: loads the trained models and runs the orchestrator

## Run locally

```bash
python3 -m energy_orchestrator.main
```

## Run in Docker

```bash
docker build -t energy-orchestrator .
docker run --rm energy-orchestrator
```

## Run with Docker Compose

```bash
docker compose up --build
```

In compose:
- `cloud` trains the models and stores them in the shared `artifacts/` folder
- `edge` loads those trained models and runs the orchestrator and measurements

## Smart plugs

The simulation follows the smart-plug setup used in the experiments:
- `P100` for power control only
- `P110` for power control and power measurement

## Architecture

```mermaid
flowchart LR
  Camera --> Edge[Edge Computer]
  Edge --> Cloud[Cloud Computer]
  Lamp --> P110L[P110 Smart Plug]
  Camera --> P110C[P110 Smart Plug]
  Edge --> P110E[P110 Smart Plug]
  Cloud --> P110CL[P110 Smart Plug]

  Cloud --> DS[Synthetic Dataset]
  DS --> Train[Model Training]
  Train --> Models[Prediction Models]
  Models --> Orchestrator[Energy-Aware Orchestrator]
  Orchestrator --> Adapt[Adaptation Strategies]
  Adapt --> Edge
```

## Report text

This prototype simulates an edge-cloud energy management system with a camera, lamp, edge computer, and cloud computer. Smart plugs are used to represent controllable and measurable devices, where P100 models switchable devices and P110 models devices with power measurement capability. The cloud container generates synthetic data and trains prediction models, while the edge container loads the trained models, evaluates candidate configurations, and applies energy-aware adaptation strategies under non-functional requirements such as minimum image rate and maximum power budget. The orchestrator also detects when no feasible configuration exists.
