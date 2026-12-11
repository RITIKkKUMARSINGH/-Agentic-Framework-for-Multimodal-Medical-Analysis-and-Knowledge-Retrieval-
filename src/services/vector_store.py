"""Qdrant vector store operations."""

from typing import List, Dict, Any, Optional
from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance, VectorParams, PointStruct, 
    Filter, FieldCondition, MatchValue
)
from src.config import settings
from src.utils.logger import logger


class VectorStore:
    """Qdrant vector store manager."""
    
    def __init__(self):
        """Initialize Qdrant client."""
        self.client = QdrantClient(
            host=settings.QDRANT_HOST,
            port=settings.QDRANT_PORT
        )
        self.collection_name = settings.QDRANT_COLLECTION_NAME
        self._ensure_collection()
        logger.info(f"Initialized VectorStore with collection: {self.collection_name}")
    
    def _ensure_collection(self):
        """Create collection if it doesn't exist."""
        try:
            collections = self.client.get_collections().collections
            collection_names = [col.name for col in collections]
            
            if self.collection_name not in collection_names:
                # Get embedding dimension (Gemini embedding-001 = 768)
                vector_size = 768
                
                self.client.create_collection(
                    collection_name=self.collection_name,
                    vectors_config=VectorParams(
                        size=vector_size,
                        distance=Distance.COSINE
                    )
                )
                logger.info(f"Created collection: {self.collection_name}")
            else:
                logger.info(f"Collection already exists: {self.collection_name}")
        except Exception as e:
            logger.error(f"Error ensuring collection: {e}")
            raise
    
    def add_documents(
        self,
        embeddings: List[List[float]],
        texts: List[str],
        metadatas: List[Dict[str, Any]]
    ) -> int:
        """Add documents to the vector store."""
        try:
            import uuid
            import hashlib
            
            points = []
            for idx, (embedding, text, metadata) in enumerate(zip(embeddings, texts, metadatas)):
                # Generate consistent numeric ID from chunk_id or create one
                chunk_id = metadata.get("chunk_id", f"chunk_{uuid.uuid4()}")
                
                # Convert string ID to integer for Qdrant
                # Use hash to generate consistent integer ID
                numeric_id = int(hashlib.md5(chunk_id.encode()).hexdigest()[:16], 16) % (2**63)
                
                point = PointStruct(
                    id=numeric_id,
                    vector=embedding,
                    payload={
                        "text": text,
                        "chunk_id": chunk_id,  # Store original ID in payload
                        **metadata
                    }
                )
                points.append(point)
            
            self.client.upsert(
                collection_name=self.collection_name,
                points=points
            )
            
            logger.info(f"Added {len(points)} documents to vector store")
            return len(points)
        except Exception as e:
            logger.error(f"Error adding documents: {e}")
            raise
    
    def search(
        self,
        query_embedding: List[float],
        top_k: int = 5,
        filter_conditions: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """Search for similar documents."""
        try:
            search_filter = None
            if filter_conditions:
                # Build filter (example: filter by document_id)
                if "document_id" in filter_conditions:
                    search_filter = Filter(
                        must=[
                            FieldCondition(
                                key="document_id",
                                match=MatchValue(value=filter_conditions["document_id"])
                            )
                        ]
                    )
            
            results = self.client.query_points(
                collection_name=self.collection_name,
                query=query_embedding,
                limit=top_k,
                query_filter=search_filter
            ).points
            
            formatted_results = []
            for result in results:
                formatted_results.append({
                    "id": result.id,
                    "score": result.score,
                    "text": result.payload.get("text", ""),
                    "metadata": {k: v for k, v in result.payload.items() if k != "text"}
                })
            
            logger.info(f"Found {len(formatted_results)} results")
            return formatted_results
        except Exception as e:
            logger.error(f"Error searching documents: {e}")
            raise
    
    def delete_by_document_id(self, document_id: str) -> bool:
        """Delete all chunks for a document."""
        try:
            self.client.delete(
                collection_name=self.collection_name,
                points_selector=Filter(
                    must=[
                        FieldCondition(
                            key="document_id",
                            match=MatchValue(value=document_id)
                        )
                    ]
                )
            )
            logger.info(f"Deleted chunks for document: {document_id}")
            return True
        except Exception as e:
            logger.error(f"Error deleting document: {e}")
            return False
    
    def get_collection_info(self) -> Dict[str, Any]:
        """Get collection statistics."""
        try:
            info = self.client.get_collection(self.collection_name)
            return {
                "name": self.collection_name,
                "vector_dimensions": info.config.params.vectors.size,
                "points_count": info.points_count or 0,
                "indexed_vectors_count": info.indexed_vectors_count or 0
            }
        except Exception as e:
            logger.error(f"Error getting collection info: {e}")
            return {}


# Global instance
vector_store = VectorStore()
