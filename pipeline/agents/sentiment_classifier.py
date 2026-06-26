from typing import Dict, Any, List
from .base_agent import BaseAgent
from services.llm_client import chat_json
from config import BATCH_SIZE


SENTIMENT_PROMPT = """你是一个情感分析专家。请对以下用户评论进行情感分类和情绪强度评分。

用户评论数据：
{comments}

请对每条评论进行分析，输出JSON格式：
{{
  "results": [
    {{
      "index": 评论序号,
      "sentiment": "positive/negative/neutral",
      "intensity": 1-5的强度分（5为最强烈）,
      "emotion": "主要情绪标签（如愤怒、喜悦、失望、期待等）"
    }}
  ],
  "summary": {{
    "positive_ratio": 正面比例（小数）,
    "negative_ratio": 负面比例（小数）,
    "neutral_ratio": 中性比例（小数）,
    "avg_intensity": 平均情绪强度,
    "top_emotions": ["最频繁的情绪1", "情绪2", "情绪3"]
  }}
}}
"""


class SentimentClassifierAgent(BaseAgent):
    name = "sentiment_classifier"
    description = "对评论进行情感分类和情绪分析"

    async def run(self, input_data: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        cleaned_data: List[Dict] = input_data["data_cleaner"]["cleaned_data"]

        all_results = []
        for i in range(0, len(cleaned_data), BATCH_SIZE):
            batch = cleaned_data[i:i + BATCH_SIZE]
            comments_text = "\n".join(
                [f"[{idx+1}] {item['content']}" for idx, item in enumerate(batch)]
            )
            prompt = SENTIMENT_PROMPT.format(comments=comments_text)
            result = await chat_json(prompt)
            all_results.append(result)

        merged = self._merge_results(all_results, len(cleaned_data))
        return merged

    def _merge_results(self, batch_results: List[Dict], total: int) -> Dict:
        positive = 0
        negative = 0
        neutral = 0
        intensities = []
        emotions = []

        for batch in batch_results:
            summary = batch.get("summary", {})
            results = batch.get("results", [])
            batch_size = len(results) or 1

            positive += summary.get("positive_ratio", 0) * batch_size
            negative += summary.get("negative_ratio", 0) * batch_size
            neutral += summary.get("neutral_ratio", 0) * batch_size
            intensities.append(summary.get("avg_intensity", 3))
            emotions.extend(summary.get("top_emotions", []))

        total = total or 1
        emotion_counts = {}
        for e in emotions:
            emotion_counts[e] = emotion_counts.get(e, 0) + 1
        top_emotions = sorted(emotion_counts.keys(), key=lambda x: emotion_counts[x], reverse=True)[:5]

        return {
            "sentiment_distribution": {
                "positive_ratio": round(positive / total, 3),
                "negative_ratio": round(negative / total, 3),
                "neutral_ratio": round(neutral / total, 3),
            },
            "avg_intensity": round(sum(intensities) / len(intensities), 2) if intensities else 3,
            "top_emotions": top_emotions,
            "total_analyzed": total,
        }
