from typing import Dict, Any
from .base_agent import BaseAgent
from services.llm_client import chat_json


TREND_PROMPT = """你是一个资深舆情分析师。请基于以下分析结果，对舆情走势进行预判。

## 分析背景
{background}

## 数据概览
- 总数据量：{total} 条
- 情感分布：正面 {positive}%，负面 {negative}%，中性 {neutral}%
- 平均情绪强度：{intensity}/5
- 主要情绪：{emotions}

## 核心观点（按频次排序）
{opinions}

请输出趋势预判，JSON格式：
{{
  "overall_trend": "上升/平稳/下降/恶化",
  "risk_level": "高/中/低",
  "key_risks": [
    {{
      "risk": "风险点描述",
      "probability": "高/中/低",
      "impact": "影响描述"
    }}
  ],
  "predictions": [
    {{
      "timeframe": "短期/中期",
      "prediction": "预判内容",
      "basis": "依据"
    }}
  ],
  "suggestions": [
    "建议1",
    "建议2",
    "建议3"
  ]
}}
"""


class TrendPredictorAgent(BaseAgent):
    name = "trend_predictor"
    description = "基于分析结果进行趋势预判"

    async def run(self, input_data: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        sentiment = input_data["sentiment_classifier"]
        opinions = input_data["opinion_extractor"]["opinions"]
        cleaner_stats = input_data["data_cleaner"]
        background = context.get("background", "无特定背景")

        dist = sentiment["sentiment_distribution"]
        opinions_text = "\n".join(
            [f"- {op['opinion']}（频次：{op.get('frequency', 1)}，立场：{op.get('stance', '未知')}）"
             for op in opinions[:10]]
        )

        prompt = TREND_PROMPT.format(
            background=background,
            total=cleaner_stats["total_cleaned"],
            positive=round(dist["positive_ratio"] * 100, 1),
            negative=round(dist["negative_ratio"] * 100, 1),
            neutral=round(dist["neutral_ratio"] * 100, 1),
            intensity=sentiment["avg_intensity"],
            emotions="、".join(sentiment["top_emotions"]),
            opinions=opinions_text,
        )

        result = await chat_json(prompt)
        return result
