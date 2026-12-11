"""Google Gemini embeddings service."""

from typing import List
import google.generativeai as genai
from src.config import settings
from src.utils.logger import logger


class EmbeddingService:
    """Service for generating embeddings using Google Gemini."""
    
    def __init__(self):
        """Initialize Gemini client."""
        genai.configure(api_key=settings.GOOGLE_API_KEY)
        # Use gemini-embedding-001 (replacement for deprecated text-embedding-004)
        self.model = "models/gemini-embedding-001"
        self.output_dimensionality = 768  # Match existing Qdrant collection
        logger.info(f"Initialized EmbeddingService with model: {self.model} (output_dim={self.output_dimensionality})")
    
    def generate_embedding(self, text: str) -> List[float]:
        """Generate embedding for a single text."""
        try:
            result = genai.embed_content(
                model=self.model,
                content=text,
                output_dimensionality=self.output_dimensionality
            )
            # Handle both dict and object response formats
            if isinstance(result, dict):
                embedding = result['embedding']
            else:
                embedding = result.embedding
            logger.debug(f"Generated embedding (dim={len(embedding)}) for text of length {len(text)}")
            return embedding
        except Exception as e:
            logger.error(f"Error generating embedding: {e}")
            raise
    
    def generate_embeddings_batch(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for multiple texts."""
        try:
            embeddings = []
            for text in texts:
                embedding = self.generate_embedding(text)
                embeddings.append(embedding)
            
            logger.info(f"Generated {len(embeddings)} embeddings")
            return embeddings
        except Exception as e:
            logger.error(f"Error generating batch embeddings: {e}")
            raise


# Global instance
embedding_service = EmbeddingService()
