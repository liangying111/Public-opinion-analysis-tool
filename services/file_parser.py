import pandas as pd
from typing import List, Dict


def parse_file(file_path: str) -> List[Dict]:
    if file_path.endswith(".csv"):
        df = pd.read_csv(file_path)
    elif file_path.endswith((".xlsx", ".xls")):
        df = pd.read_excel(file_path)
    else:
        raise ValueError(f"不支持的文件格式: {file_path}")

    df.columns = [c.strip().lower() for c in df.columns]
    records = df.to_dict(orient="records")
    return records
