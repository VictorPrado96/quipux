from motor.motor_asyncio import AsyncIOMotorClient
from src.config.settings import settings
import logging

logger = logging.getLogger(__name__)

class MongoDB:
    client: AsyncIOMotorClient = None
    db = None

    async def connect(self):
        try:
            self.client = AsyncIOMotorClient(settings.MONGO_URI)
            self.db = self.client[settings.MONGO_DB]
            await self.client.admin.command("ping")
            logger.info("Conexión a MongoDB exitosa")
        except Exception as e:
            logger.error(f"Error conectando a MongoDB: {e}")
            raise

    async def disconnect(self):
        if self.client:
            self.client.close()
            logger.info("Conexión a MongoDB cerrada")

    def get_collection(self, name: str):
        return self.db[name]

mongodb = MongoDB()