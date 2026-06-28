from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional

class EarthquakeModel(BaseModel):
    event_id: str
    magnitude: Optional[float] = None
    location: str
    latitude: float
    longitude: float
    depth: float
    event_time: datetime

    class Config:
        populate_by_name = True