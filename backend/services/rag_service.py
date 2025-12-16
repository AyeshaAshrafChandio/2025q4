from typing import List, Dict, Any, Optional
from qdrant_client import QdrantClient
from qdrant_client.http import models
from config import settings
import logging

logger = logging.getLogger(__name__)

class RAGService:
    def __init__(self):
        # Initialize Qdrant client
        self.qdrant_client = QdrantClient(
            url=settings.QDRANT_URL,
            api_key=settings.QDRANT_API_KEY,
            prefer_grpc=False  # Using HTTP for simplicity
        )

        # Define collection name for document chunks
        self.collection_name = "book_content_chunks"

        # Initialize the collection if it doesn't exist
        self._initialize_collection()

    def _initialize_collection(self):
        """Initialize the Qdrant collection for storing document chunks."""
        try:
            # Check if collection exists
            self.qdrant_client.get_collection(self.collection_name)
            logger.info(f"Collection '{self.collection_name}' already exists")
        except:
            # Create collection if it doesn't exist
            self.qdrant_client.create_collection(
                collection_name=self.collection_name,
                vectors_config=models.VectorParams(size=1536, distance=models.Distance.COSINE),  # Assuming OpenAI embeddings
            )
            logger.info(f"Created collection '{self.collection_name}'")

    async def store_document_chunks(self, chunks: List[Dict[str, Any]]) -> bool:
        """Store document chunks in Qdrant."""
        try:
            points = []
            for chunk in chunks:
                point = models.PointStruct(
                    id=chunk["id"],
                    vector=chunk["embedding"],  # This should be a list of floats
                    payload={
                        "content": chunk["content"],
                        "source_document_id": chunk["source_document_id"],
                        "source_chapter_id": chunk["source_chapter_id"],
                        "chunk_index": chunk["chunk_index"]
                    }
                )
                points.append(point)

            self.qdrant_client.upsert(
                collection_name=self.collection_name,
                points=points
            )
            return True
        except Exception as e:
            logger.error(f"Error storing document chunks: {e}")
            return False

    async def search_similar_chunks(self, query_embedding: List[float], limit: int = 5) -> List[Dict[str, Any]]:
        """Search for similar document chunks based on query embedding."""
        try:
            search_results = self.qdrant_client.search(
                collection_name=self.collection_name,
                query_vector=query_embedding,
                limit=limit
            )

            results = []
            for result in search_results:
                results.append({
                    "id": result.id,
                    "content": result.payload["content"],
                    "source_document_id": result.payload["source_document_id"],
                    "source_chapter_id": result.payload["source_chapter_id"],
                    "chunk_index": result.payload["chunk_index"],
                    "relevance_score": result.score
                })

            return results
        except Exception as e:
            logger.error(f"Error searching similar chunks: {e}")
            return []

# Global instance
rag_service = RAGService()