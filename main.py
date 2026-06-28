import asyncio
import uvicorn
import logging
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from src.config.logging import setup_logging
from src.config.settings import settings
from src.database.mongodb import mongodb
from src.database.indexes import create_indexes
from src.services.ingestion_service import ingest_earthquakes
from src.services.processing_service import update_metrics
from src.api.main import create_app

setup_logging()
logger = logging.getLogger(__name__)

app = create_app()

@app.on_event("startup")
async def startup():
    await mongodb.connect()
    await create_indexes()
    
    scheduler = AsyncIOScheduler()
    scheduler.add_job(
        run_pipeline,
        "interval",
        minutes=settings.FETCH_INTERVAL_MINUTES
    )
    scheduler.start()
    logger.info("Scheduler iniciado")
    
    # Ejecutar una vez al arrancar
    await run_pipeline()

@app.on_event("shutdown")
async def shutdown():
    await mongodb.disconnect()

async def run_pipeline():
    await ingest_earthquakes()
    await update_metrics()

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=False
    )