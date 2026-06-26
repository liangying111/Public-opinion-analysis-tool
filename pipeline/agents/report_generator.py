from typing import Dict, Any
from .base_agent import BaseAgent
from services.llm_client import chat


REPORT_PROMPT = """你是一个专业的舆情报告撰写者。请基于以下分析数据，生成一份完整的舆情分析报告。

## 分析背景
{background}

## 数据清洗结果
- 原始数据：{total_raw} 条
- 有效数据：{total_cleaned} 条
- 过滤：{removed} 条

## 情感分析结果
- 正面：{positive}%
- 负面：{negative}%
- 中性：{neutral}%
- 平均情绪强度：{intensity}/5
- 主要情绪：{emotions}

## 核心观点
{opinions}

## 趋势预判
- 整体走势：{trend}
- 风险等级：{risk_level}
- 风险点：{risks}
- 预测：{predictions}
- 建议：{suggestions}

---

请生成一份结构化的舆情报告，包含以下四个部分。使用 Markdown 格式，内容要具体、有数据支撑、有分析深度：

1. **整体情况**：概述舆情全貌，包含数据量级、情感分布、核心结论
2. **舆情观点一览**：列出主要观点，标注立场和热度
3. **讨论详情**：深入分析各主要话题，引用代表性原文
4. **趋势预判**：未来走势判断、风险提示、应对建议

注意：语言要简洁专业，避免空泛描述，多用数据说话。
"""


class ReportGeneratorAgent(BaseAgent):
    name = "report_generator"
    description = "整合所有分析结果生成最终报告"

    async def run(self, input_data: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        cleaner = input_data["data_cleaner"]
        opinions_data = input_data["opinion_extractor"]["opinions"]
        sentiment = input_data["sentiment_classifier"]
        trend = input_data["trend_predictor"]
        background = context.get("background", "无特定背景")

        dist = sentiment["sentiment_distribution"]
        opinions_text = "\n".join(
            [f"- **{op['opinion']}**（立场：{op.get('stance', '未知')}，频次：{op.get('frequency', 1)}）\n  代表原文：{'；'.join(op.get('representative_quotes', [])[:2])}"
             for op in opinions_data[:15]]
        )

        risks_text = "\n".join(
            [f"  - {r['risk']}（概率：{r['probability']}）" for r in trend.get("key_risks", [])]
        )
        predictions_text = "\n".join(
            [f"  - [{p['timeframe']}] {p['prediction']}" for p in trend.get("predictions", [])]
        )
        suggestions_text = "\n".join(
            [f"  - {s}" for s in trend.get("suggestions", [])]
        )

        prompt = REPORT_PROMPT.format(
            background=background,
            total_raw=cleaner["total_raw"],
            total_cleaned=cleaner["total_cleaned"],
            removed=cleaner["removed"],
            positive=round(dist["positive_ratio"] * 100, 1),
            negative=round(dist["negative_ratio"] * 100, 1),
            neutral=round(dist["neutral_ratio"] * 100, 1),
            intensity=sentiment["avg_intensity"],
            emotions="、".join(sentiment["top_emotions"]),
            opinions=opinions_text,
            trend=trend.get("overall_trend", "未知"),
            risk_level=trend.get("risk_level", "未知"),
            risks=risks_text,
            predictions=predictions_text,
            suggestions=suggestions_text,
        )

        report_md = await chat(prompt)
        return {
            "report_markdown": report_md,
            "metadata": {
                "total_data": cleaner["total_cleaned"],
                "sentiment_distribution": dist,
                "top_opinions_count": len(opinions_data),
                "risk_level": trend.get("risk_level", "未知"),
            }
        }
