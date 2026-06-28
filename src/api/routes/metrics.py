from fastapi import APIRouter, Query
from typing import Optional
from src.database.mongodb import mongodb

router = APIRouter()

@router.get("/metrics")
async def get_metrics(
    window: Optional[str] = Query(None, description="Ventana horaria ej: 2026-06-17T10"),
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100)
):
    collection = mongodb.get_collection("metrics")
    filters = {}

    if window:
        filters["window"] = window

    skip = (page - 1) * page_size
    total = await collection.count_documents(filters)
    cursor = collection.find(filters, {"_id": 0}).sort("window", -1).skip(skip).limit(page_size)
    items = await cursor.to_list(length=page_size)

    return {
        "total": total,
        "page": page,
        "page_size": page_size,
        "data": items
    }