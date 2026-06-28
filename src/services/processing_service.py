import logging
from datetime import datetime, timezone
from src.database.mongodb import mongodb

logger = logging.getLogger(__name__)

def get_magnitude_range(mag: float) -> str:
    if mag < 1: return "0-1"
    elif mag < 2: return "1-2"
    elif mag < 3: return "2-3"
    elif mag < 4: return "3-4"
    elif mag < 5: return "4-5"
    else: return "5+"

async def update_metrics():
    try:
        collection = mongodb.get_collection("earthquakes")
        metrics_col = mongodb.get_collection("metrics")

        now = datetime.now(tz=timezone.utc)
        window = now.strftime("%Y-%m-%dT%H")

        # Traer eventos de la ventana actual
        window_start = now.replace(minute=0, second=0, microsecond=0)
        cursor = collection.find({"event_time": {"$gte": window_start}})
        events = await cursor.to_list(length=None)

        if not events:
            logger.info(f"Sin eventos en ventana {window}")
            return

        magnitudes = [e["magnitude"] for e in events if e.get("magnitude") is not None]
        count = len(events)
        avg_mag = round(sum(magnitudes) / len(magnitudes), 2) if magnitudes else 0.0
        max_mag = round(max(magnitudes), 2) if magnitudes else 0.0

        distribution = {"0-1": 0, "1-2": 0, "2-3": 0, "3-4": 0, "4-5": 0, "5+": 0}
        for mag in magnitudes:
            distribution[get_magnitude_range(mag)] += 1

        await metrics_col.update_one(
            {"window": window},
            {"$set": {
                "window": window,
                "earthquake_count": count,
                "avg_magnitude": avg_mag,
                "max_magnitude": max_mag,
                "magnitude_distribution": distribution
            }},
            upsert=True
        )

        logger.info(f"Métricas actualizadas para ventana {window}: {count} eventos")

    except Exception as e:
        logger.error(f"Error actualizando métricas: {e}")