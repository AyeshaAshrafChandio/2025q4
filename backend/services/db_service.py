from typing import Optional, List, Dict, Any
import asyncpg
from config import settings
import logging

logger = logging.getLogger(__name__)

class DatabaseService:
    def __init__(self):
        self.pool = None

    async def connect(self):
        """Establish connection to the database."""
        try:
            self.pool = await asyncpg.create_pool(
                dsn=settings.DATABASE_URL,
                min_size=1,
                max_size=10,
                command_timeout=60
            )
            logger.info("Connected to Neon Postgres database")
        except Exception as e:
            logger.error(f"Error connecting to database: {e}")
            raise

    async def disconnect(self):
        """Close the database connection."""
        if self.pool:
            await self.pool.close()

    async def store_metadata(self, metadata: Dict[str, Any]) -> Optional[str]:
        """Store document metadata in the database."""
        if not self.pool:
            raise Exception("Database not connected")

        try:
            async with self.pool.acquire() as connection:
                query = """
                INSERT INTO document_metadata (id, source_type, source_id, title, tags)
                VALUES ($1, $2, $3, $4, $5)
                ON CONFLICT (id) DO UPDATE SET
                    source_type = EXCLUDED.source_type,
                    source_id = EXCLUDED.source_id,
                    title = EXCLUDED.title,
                    tags = EXCLUDED.tags,
                    updated_at = NOW()
                RETURNING id
                """
                result = await connection.fetchval(
                    query,
                    metadata.get("id"),
                    metadata.get("source_type"),
                    metadata.get("source_id"),
                    metadata.get("title"),
                    metadata.get("tags", [])
                )
                return result
        except Exception as e:
            logger.error(f"Error storing metadata: {e}")
            return None

    async def get_metadata(self, doc_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve document metadata by ID."""
        if not self.pool:
            raise Exception("Database not connected")

        try:
            async with self.pool.acquire() as connection:
                query = "SELECT * FROM document_metadata WHERE id = $1"
                row = await connection.fetchrow(query, doc_id)
                return dict(row) if row else None
        except Exception as e:
            logger.error(f"Error retrieving metadata: {e}")
            return None

# Global instance
db_service = DatabaseService()