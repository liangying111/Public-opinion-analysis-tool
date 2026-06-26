from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class Project(BaseModel):
    id: str
    name: str
    background: str
    file_path: Optional[str] = None
    file_name: Optional[str] = None
    created_at: str = ""
    status: str = "created"  # created / analyzing / done / error
    report: Optional[dict] = None

    def __init__(self, **data):
        super().__init__(**data)
        if not self.created_at:
            self.created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
