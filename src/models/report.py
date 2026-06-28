from pydantic import BaseModel
from datetime import datetime
from typing import List

class ReportModel(BaseModel):
    report_date: datetime
    total_events: int
    average_magnitude: float
    max_magnitude: float
    top_locations: List[str]