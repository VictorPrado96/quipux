import logging
from datetime import datetime, timezone
from src.clients.usgs_client import usgs_client
from src.database.mongodb import mongodb
from src.models.earthquake import EarthquakeModel

logger = logging.getLogger(__name__)

def parse_earthquake(feature: dict) -> EarthquakeModel | None:
    try:
        props = feature.get("properties", {})
        coords = feature.get("geometry", {}).get("coordinates", [])

        if len(coords) < 3:
            return None

        event_time_ms = props.get("time")
        if not event_time_ms:
            return None

        return EarthquakeModel(
            event_id=feature["id"],
            magnitude=props.get("mag"),
            location=props.get("place", "Unknown"),
            longitude=coords[0],
            latitude=coords[1],
            depth=coords[2],
            event_time=datetime.fromtimestamp(
                event_time_ms / 1000, tz=timezone.utc
            )
        )
    except Exception as e:
        logger.warning(f"Error parseando evento {feature.get('id')}: {e}")
        return None

async def ingest_earthquakes():
    logger.info("Iniciando ciclo de ingesta")
    features = await usgs_client.fetch_earthquakes()

    if not features:
        logger.info("No hay eventos para procesar")
        return

    collection = mongodb.get_collection("earthquakes")
    new_count = 0
    error_count = 0

    for feature in features:
        earthquake = parse_earthquake(feature)
        if not earthquake:
            error_count += 1
            continue

        try:
            await collection.update_one(
                {"event_id": earthquake.event_id},
                {"$setOnInsert": earthquake.model_dump()},
                upsert=True
            )
            new_count += 1
        except Exception as e:
            logger.error(f"Error guardando evento {earthquake.event_id}: {e}")
            error_count += 1

    logger.info(f"Ingesta completada: {new_count} procesados, {error_count} errores")