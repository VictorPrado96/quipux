import httpx
import logging
from src.config.settings import settings

logger = logging.getLogger(__name__)

class USGSClient:
    def __init__(self):
        self.url = settings.USGS_API_URL

    async def fetch_earthquakes(self) -> list:
        try:
            async with httpx.AsyncClient(timeout=30) as client:
                response = await client.get(self.url)
                response.raise_for_status()
                data = response.json()
                features = data.get("features", [])
                logger.info(f"USGS retornó {len(features)} eventos")
                return features
        except httpx.HTTPError as e:
            logger.error(f"Error HTTP consultando USGS: {e}")
            return []
        except Exception as e:
            logger.error(f"Error inesperado consultando USGS: {e}")
            return []

usgs_client = USGSClient()