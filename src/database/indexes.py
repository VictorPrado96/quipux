from src.database.mongodb import mongodb
import logging

logger = logging.getLogger(__name__)

async def create_indexes():
    try:
        # Colección earthquakes
        await mongodb.get_collection("earthquakes").create_index(
            "event_id", unique=True
        )
        await mongodb.get_collection("earthquakes").create_index("event_time")
        await mongodb.get_collection("earthquakes").create_index("magnitude")

        # Colección metrics
        await mongodb.get_collection("metrics").create_index(
            "window", unique=True
        )

        # Colección hourly_reports
        await mongodb.get_collection("hourly_reports").create_index(
            "report_date", unique=True
        )

        logger.info("Índices creados exitosamente")
    except Exception as e:
        logger.error(f"Error creando índices: {e}")
        raise
    