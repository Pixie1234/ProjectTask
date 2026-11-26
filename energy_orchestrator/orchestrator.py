from __future__ import annotations

from dataclasses import dataclass
from typing import List, Tuple

from .adaptation import AdaptationEngine, Configuration, PredictionResult


@dataclass
class OrchestratorDecision:
    configuration: Configuration
    prediction: PredictionResult
    strategy: str
    score: float


class Orchestrator:
    def __init__(self, engine: AdaptationEngine):
        self.engine = engine

    def find_best_configuration(self, candidates: List[Tuple[str, Configuration]]) -> OrchestratorDecision | None:
        best: OrchestratorDecision | None = None
        for strategy, config in candidates:
            prediction = self.engine.predict(config)
            if not prediction.feasible:
                continue
            score = self._energy_score(prediction)
            if best is None or score < best.score:
                best = OrchestratorDecision(config, prediction, strategy, score)
        return best

    def detect_infeasible(self, candidates: List[Tuple[str, Configuration]]) -> bool:
        return self.find_best_configuration(candidates) is None

    def optimize_energy_aware(self, base: Configuration) -> OrchestratorDecision | None:
        candidates = self.engine.build_energy_candidate_space(base)
        return self.find_best_configuration(candidates)

    def summarize_candidates(self, candidates: List[Tuple[str, Configuration]]) -> list[OrchestratorDecision]:
        ranked: list[OrchestratorDecision] = []
        for strategy, config in candidates:
            prediction = self.engine.predict(config)
            ranked.append(OrchestratorDecision(config, prediction, strategy, self._energy_score(prediction)))
        ranked.sort(key=lambda item: (not item.prediction.feasible, item.score, item.prediction.predicted_power_w, -item.prediction.predicted_images_per_minute))
        return ranked

    def _energy_score(self, prediction: PredictionResult) -> float:
        if not prediction.feasible:
            return float("inf")
        return prediction.energy_per_image
