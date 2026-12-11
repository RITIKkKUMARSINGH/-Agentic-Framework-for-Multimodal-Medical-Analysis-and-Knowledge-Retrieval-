"""RAG Agent for document retrieval and answer generation."""

from typing import Dict, Any, List, Optional
import google.generativeai as genai

from src.config import settings
from src.services.embeddings import embedding_service
from src.services.vector_store import vector_store
from src.utils.logger import logger
from src.models.schemas import Source


class RAGAgent:
    """Retrieval-Augmented Generation agent."""

    def __init__(self):
        """Initialize RAG agent."""
        genai.configure(api_key=settings.GOOGLE_API_KEY)
        self.model_name = "gemini-3.7-flash"
        self.generation_config = {
            "temperature": 0.3,
            "max_output_tokens": 2048,
        }
        logger.info(f"Initialized RAGAgent with {self.model_name}")

    def retrieve_and_generate(self, query: str, top_k: Optional[int] = None) -> Dict[str, Any]:
        """Retrieve relevant documents and generate answer."""
        try:
            if top_k is None:
                top_k = settings.TOP_K_RETRIEVAL

            logger.info(f"Processing query (length: {len(query)} chars)")
            query_embedding = embedding_service.generate_embedding(query)

            # Retrieve relevant documents
            results = vector_store.search(
                query_embedding=query_embedding,
                top_k=top_k
            )

            if not results:
                logger.warning("No relevant documents found")
                return {
                    "answer": "I couldn't find relevant information in the knowledge base to answer your question. "
                             "Please consult a healthcare professional for personalized medical advice.",
                    "sources": [],
                    "confidence_score": 0.0,
                    "context_used": ""
                }

            # Prepare context from retrieved documents (limit to 500 chars per chunk)
            context_parts = []
            sources = []

            for idx, result in enumerate(results):
                text = result["text"]
                # Truncate to 500 chars
                truncated = text[:500] if len(text) > 500 else text
                context_parts.append(f"[Source {idx + 1}]\n{truncated}\n")

                snippet = text[:200] + ("..." if len(text) > 200 else "")
                sources.append(Source(
                    document_id=result["metadata"].get("document_id", "unknown"),
                    document_name=result["metadata"].get("document_name", "unknown"),
                    page_number=result["metadata"].get("page_number"),
                    chunk_text=snippet,
                    relevance_score=round(result["score"], 3)
                ))

            context = "\n".join(context_parts)

            # Create prompt
            system_prompt = """You are a knowledgeable medical AI assistant. Your role is to provide accurate,
evidence-based medical information to healthcare professionals and patients.

Guidelines:
- Base your answers on the provided context from medical documents
- Be precise and cite specific information from the sources
- If the context doesn't contain enough information, acknowledge the limitations
- Use clear, professional medical language
- Always prioritize patient safety in your responses

Context from medical documents:
"""

            full_prompt = f"{system_prompt}\n{context}\n\nUser Question: {query}\n\nAnswer:"

            # Generate answer using native Gemini API
            logger.info(f"Generating with {self.model_name} (context: {len(context)} chars)")
            
            model = genai.GenerativeModel(
                model_name=self.model_name,
                generation_config=self.generation_config
            )
            
            logger.info("Calling Gemini API...")
            response = model.generate_content(full_prompt)
            answer = response.text
            logger.info(f"Response received ({len(answer)} chars)")

            confidence_score = self._calculate_confidence(results)
            logger.info(f"Confidence: {confidence_score:.2f}")

            return {
                "answer": answer,
                "sources": sources,
                "confidence_score": confidence_score,
                "context_used": context
            }

        except Exception as e:
            logger.error(f"Error in RAG agent: {e}")
            import traceback
            traceback.print_exc()
            return {
                "answer": "I encountered an error processing your question. Please try again.",
                "sources": [],
                "confidence_score": 0.0,
                "context_used": ""
            }

    def _calculate_confidence(self, results: List[Dict[str, Any]]) -> float:
        """Calculate confidence score from retrieval results."""
        if not results:
            return 0.0

        scores = [r["score"] for r in results]
        weights = [0.4, 0.3, 0.2, 0.1] + [0.0] * (len(scores) - 4)
        weights = weights[:len(scores)]

        weighted_score = sum(s * w for s, w in zip(scores, weights))
        return round(weighted_score, 3)


# Global instance
rag_agent = RAGAgent()