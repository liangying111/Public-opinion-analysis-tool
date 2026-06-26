from typing import Dict, Any, List, Callable
from pipeline.agents.base_agent import BaseAgent
from pipeline.agents.data_cleaner import DataCleanerAgent
from pipeline.agents.opinion_extractor import OpinionExtractorAgent
from pipeline.agents.sentiment_classifier import SentimentClassifierAgent
from pipeline.agents.trend_predictor import TrendPredictorAgent
from pipeline.agents.report_generator import ReportGeneratorAgent


class PipelineOrchestrator:
    def __init__(self):
        self.agents: List[BaseAgent] = [
            DataCleanerAgent(),
            OpinionExtractorAgent(),
            SentimentClassifierAgent(),
            TrendPredictorAgent(),
            ReportGeneratorAgent(),
        ]
        self.status: Dict[str, str] = {}
        self.on_progress: Callable = None

    async def run(
        self,
        raw_data: List[Dict],
        project_context: Dict[str, Any],
        on_progress: Callable = None,
    ) -> Dict[str, Any]:
        self.on_progress = on_progress
        results: Dict[str, Any] = {"raw_data": raw_data}

        for agent in self.agents:
            self.status[agent.name] = "running"
            if self.on_progress:
                self.on_progress(agent.name, "running")

            result = await agent.run(results, project_context)
            results[agent.name] = result
            self.status[agent.name] = "done"

            if self.on_progress:
                self.on_progress(agent.name, "done")

        return results["report_generator"]

    def get_status(self) -> Dict[str, str]:
        return self.status.copy()
