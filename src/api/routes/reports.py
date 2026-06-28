from fastapi import APIRouter, Query
from typing import Optional
from datetime import datetime
from src.database.mongodb import mongodb

router = APIRouter()

@router.get("/reports")
async def get_reports(
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100)
):
    collection = mongodb.get_collection("hourly_reports")
    filters = {}

    if start_date or end_date:
        filters["report_date"] = {}
        if start_date:
            filters["report_date"]["$gte"] = start_date
        if end_date:
            filters["report_date"]["$lte"] = end_date

    skip = (page - 1) * page_size
    total = await collection.count_documents(filters)
    cursor = collection.find(filters, {"_id": 0}).sort("report_date", -1).skip(skip).limit(page_size)
    items = await cursor.to_list(length=page_size)

    return {
        "total": total,
        "page": page,
        "page_size": page_size,
        "data": items
    }