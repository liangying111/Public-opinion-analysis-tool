import pandas as pd
from typing import Dict, Any, List
from .base_agent import BaseAgent


class DataCleanerAgent(BaseAgent):
    name = "data_cleaner"
    description = "清洗和标准化原始数据"

    async def run(self, input_data: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        raw_records: List[Dict] = input_data.get("raw_data", [])

        df = pd.DataFrame(raw_records)

        df = df.drop_duplicates()
        df = df.dropna(subset=self._find_content_col(df))

        content_col = self._find_content_col(df)
        df = df[df[content_col].str.strip().str.len() > 0]

        cleaned = []
        for _, row in df.iterrows():
            record = {
                "content": str(row.get(content_col, "")),
                "time": str(row.get(self._find_time_col(df), "")),
                "source": str(row.get(self._find_source_col(df), "未知")),
                "user": str(row.get(self._find_user_col(df), "匿名")),
            }
            cleaned.append(record)

        return {
            "cleaned_data": cleaned,
            "total_raw": len(raw_records),
            "total_cleaned": len(cleaned),
            "removed": len(raw_records) - len(cleaned),
        }

    def _find_content_col(self, df: pd.DataFrame) -> str:
        candidates = ["content", "text", "comment", "body", "内容", "评论", "正文"]
        for c in candidates:
            if c in df.columns:
                return c
        return df.columns[0]

    def _find_time_col(self, df: pd.DataFrame) -> str:
        candidates = ["time", "date", "datetime", "created_at", "时间", "日期", "发布时间"]
        for c in candidates:
            if c in df.columns:
                return c
        return ""

    def _find_source_col(self, df: pd.DataFrame) -> str:
        candidates = ["source", "platform", "来源", "平台", "渠道"]
        for c in candidates:
            if c in df.columns:
                return c
        return ""

    def _find_user_col(self, df: pd.DataFrame) -> str:
        candidates = ["user", "username", "author", "用户", "作者", "昵称"]
        for c in candidates:
            if c in df.columns:
                return c
        return ""
