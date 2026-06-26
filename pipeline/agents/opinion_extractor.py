import json
from typing import Dict, Any, List
from .base_agent import BaseAgent
from services.llm_client import chat_json
from config import BATCH_SIZE


OPINION_PROMPT = """你是一个舆情分析专家。请从以下用户评论中提取核心观点。

分析背景：{background}

用户评论数据：
{comments}

请提取出所有核心观点，合并相似观点，并统计频次。输出JSON格式：
{{
  "opinions": [
    {{
      "opinion": "观点内容的一句话概括",
      "stance": "正面/负面/中性",
      "frequency": 出现次数（整数）,
      "keywords": ["关键词1", "关键词2"],
      "representative_quotes": ["最具代表性的原文1", "原文2"]
    }}
  ]
}}
"""


class OpinionExtractorAgent(BaseAgent):
    name = "opinion_extractor"
    description = "从评论中提取核心观点"

    async def run(self, input_data: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        cleaned_data: List[Dict] = input_data["data_cleaner"]["cleaned_data"]
        background = context.get("background", "无特定背景")

        all_opinions = []
        for i in range(0, len(cleaned_data), BATCH_SIZE):
            batch = cleaned_data[i:i + BATCH_SIZE]
            comments_text = "\n".join(
                [f"[{idx+1}] {item['content']}" for idx, item in enumerate(batch)]
            )
            prompt = OPINION_PROMPT.format(background=background, comments=comments_text)
            result = await chat_json(prompt)
            all_opinions.extend(result.get("opinions", []))

        merged = self._merge_opinions(all_opinions)
        return {"opinions": merged}

    def _merge_opinions(self, opinions: List[Dict]) -> List[Dict]:
        merged = {}
        for op in opinions:
            key = op["opinion"][:20]
            if key in merged:
                merged[key]["frequency"] += op.get("frequency", 1)
                merged[key]["representative_quotes"].extend(
                    op.get("representative_quotes", [])
                )
            else:
                merged[key] = op
        result = sorted(merged.values(), key=lambda x: x.get("frequency", 0), reverse=True)
        for item in result:
            item["representative_quotes"] = item["representative_quotes"][:3]
        return result[:20]
