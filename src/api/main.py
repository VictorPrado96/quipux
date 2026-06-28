from fastapi import FastAPI
from src.api.routes.earthquakes import router as earthquakes_router
from src.api.routes.metrics import router as metrics_router
from src.api.routes.reports import router as reports_router

def create_app() -> FastAPI:
    app = FastAPI(
        title="Seismic Monitor API",
        description="API para monitoreo de eventos sísmicos USGS",
        version="1.0.0"
    )

    app.include_router(earthquakes_router, tags=["Earthquakes"])
    app.include_router(metrics_router, tags=["Metrics"])
    app.include_router(reports_router, tags=["Reports"])

    return app