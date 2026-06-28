from fastapi import APIRouter, Query
from typing import Optional
from datetime import datetime
from src.database.mongodb import mongodb

router = APIRouter()

@router.get("/earthquakes")
async def get_earthquakes(
    min_magnitude: Optional[float] = Query(None, description="Magnitud mínima"),
    max_magnitude: Optional[float] = Query(None, description="Magnitud máxima"),
    start_time: Optional[datetime] = Query(None, description="Fecha inicio"),
    end_time: Optional[datetime] = Query(None, description="Fecha fin"),
    location: Optional[str] = Query(None, description="Filtro por ubicación"),
    page: int = Query(1, ge=1, description="Página"),
    page_size: int = Query(10, ge=1, le=100, description="Tamaño de página"),
    order_by: str = Query("event_time", description="Campo para ordenar"),
    order_dir: int = Query(-1, description="1 ascendente, -1 descendente")
):
    collection = mongodb.get_collection("earthquakes")
    filters = {}

    if min_magnitude is not None or max_magnitude is not None:
        filters["magnitude"] = {}
        if min_magnitude is not None:
            filters["magnitude"]["$gte"] = min_magnitude
        if max_magnitude is not None:
            filters["magnitude"]["$lte"] = max_magnitude

    if start_time or end_time:
        filters["event_time"] = {}
        if start_time:
            filters["event_time"]["$gte"] = start_time
        if end_time:
            filters["event_time"]["$lte"] = end_time

    if location:
        filters["location"] = {"$regex": location, "$options": "i"}

    skip = (page - 1) * page_size
    total = await collection.count_documents(filters)
    cursor = collection.find(filters, {"_id": 0}).sort(order_by, order_dir).skip(skip).limit(page_size)
    items = await cursor.to_list(length=page_size)

    return {
        "total": total,
        "page": page,
        "page_size": page_size,
        "data": items
    }