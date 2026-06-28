from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timezone
import logging

logger = logging.getLogger(__name__)

default_args = {
    "owner": "seismic",
    "retries": 1,
}

def read_events(**context):
    import asyncio
    from motor.motor_asyncio import AsyncIOMotorClient
    import os

    mongo_uri = os.getenv("MONGO_URI", "mongodb://mongo:27017")
    mongo_db = os.getenv("MONGO_DB", "seismic_db")

    async def _read():
        client = AsyncIOMotorClient(mongo_uri)
        db = client[mongo_db]
        now = datetime.now(tz=timezone.utc)
        window_start = now.replace(minute=0, second=0, microsecond=0)
        cursor = db["earthquakes"].find(
            {"event_time": {"$gte": window_start}},
            {"_id": 0}
        )
        events = await cursor.to_list(length=None)
        client.close()
        return events

    events = asyncio.run(_read())
    context["ti"].xcom_push(key="events", value=events)
    logger.info(f"Leídos {len(events)} eventos para el reporte")

def generate_report(**context):
    events = context["ti"].xcom_pull(key="events", task_ids="read_events")

    if not events:
        logger.info("Sin eventos para generar reporte")
        context["ti"].xcom_push(key="report", value=None)
        return

    magnitudes = [e["magnitude"] for e in events if e.get("magnitude") is not None]

    # Top locations
    location_count = {}
    for e in events:
        loc = e.get("location", "Unknown")
        location_count[loc] = location_count.get(loc, 0) + 1
    top_locations = sorted(location_count, key=location_count.get, reverse=True)[:3]

    report = {
        "report_date": datetime.now(tz=timezone.utc).isoformat(),
        "total_events": len(events),
        "average_magnitude": round(sum(magnitudes) / len(magnitudes), 2) if magnitudes else 0.0,
        "max_magnitude": round(max(magnitudes), 2) if magnitudes else 0.0,
        "top_locations": top_locations
    }

    context["ti"].xcom_push(key="report", value=report)
    logger.info(f"Reporte generado: {report}")

def persist_report(**context):
    import asyncio
    from motor.motor_asyncio import AsyncIOMotorClient
    import os

    report = context["ti"].xcom_pull(key="report", task_ids="generate_report")
    if not report:
        logger.info("Sin reporte para persistir")
        return

    mongo_uri = os.getenv("MONGO_URI", "mongodb://mongo:27017")
    mongo_db = os.getenv("MONGO_DB", "seismic_db")

    async def _persist():
        client = AsyncIOMotorClient(mongo_uri)
        db = client[mongo_db]
        await db["hourly_reports"].update_one(
            {"report_date": report["report_date"]},
            {"$set": report},
            upsert=True
        )
        client.close()

    asyncio.run(_persist())
    logger.info("Reporte persistido en MongoDB")

with DAG(
    dag_id="hourly_seismic_report",
    default_args=default_args,
    description="Genera reporte horario de eventos sísmicos",
    schedule="@hourly",
    start_date=datetime(2026, 6, 1),
    catchup=False,
    tags=["seismic"]
) as dag:

    t1 = PythonOperator(
        task_id="read_events",
        python_callable=read_events
    )

    t2 = PythonOperator(
        task_id="generate_report",
        python_callable=generate_report
    )

    t3 = PythonOperator(
        task_id="persist_report",
        python_callable=persist_report
    )

    t1 >> t2 >> t3