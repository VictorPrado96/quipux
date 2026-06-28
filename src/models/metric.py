from pydantic import BaseModel
from typing import Dict

class MetricModel(BaseModel):
    window: str  # formato: "2026-06-17T10"
    earthquake_count: int = 0
    avg_magnitude: float = 0.0
    max_magnitude: float = 0.0
    magnitude_distribution: Dict[str, int] = {
        "0-1": 0,
        "1-2": 0,
        "2-3": 0,
        "3-4": 0,
        "4-5": 0,
        "5+": 0
    }