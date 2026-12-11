"""Pydantic models for request/response validation."""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


class QueryType(str, Enum):
    """Types of queries supported."""
    TEXT = "text"
    IMAGE = "image"
    VOICE = "voice"


class TextQueryRequest(BaseModel):
    """Request model for text queries."""
    query: str = Field(..., min_length=1, max_length=1000, description="User's medical query")
    user_id: Optional[str] = Field(None, description="User identifier")
    session_id: Optional[str] = Field(None, description="Session identifier")
    
    class Config:
        json_schema_extra = {
            "example": {
                "query": "What are the symptoms of Type 2 diabetes?",
                "user_id": "doctor123",
                "session_id": "session_456"
            }
        }


class Source(BaseModel):
    """Source document information."""
    document_id: str
    document_name: str
    page_number: Optional[int] = None
    chunk_text: str
    relevance_score: float


class TextQueryResponse(BaseModel):
    """Response model for text queries."""
    query_id: str
    query: str
    answer: str
    sources: List[Source]
    confidence_score: float
    timestamp: datetime
    processing_time_ms: int
    
    class Config:
        json_schema_extra = {
            "example": {
                "query_id": "q123",
                "query": "What are the symptoms of Type 2 diabetes?",
                "answer": "Type 2 diabetes symptoms include increased thirst, frequent urination...",
                "sources": [
                    {
                        "document_id": "doc123",
                        "document_name": "diabetes_guide.pdf",
                        "page_number": 5,
                        "chunk_text": "Type 2 diabetes is characterized by...",
                        "relevance_score": 0.92
                    }
                ],
                "confidence_score": 0.85,
                "timestamp": "2024-01-15T10:30:00",
                "processing_time_ms": 1250
            }
        }


class DocumentUploadResponse(BaseModel):
    """Response model for document upload."""
    document_id: str
    filename: str
    file_size: int
    status: str
    message: str
    chunks_created: int
    
    class Config:
        json_schema_extra = {
            "example": {
                "document_id": "doc123",
                "filename": "medical_report.pdf",
                "file_size": 245678,
                "status": "success",
                "message": "Document processed successfully",
                "chunks_created": 25
            }
        }


class DocumentListResponse(BaseModel):
    """Response model for listing documents."""
    documents: List[Dict[str, Any]]
    total_count: int


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    timestamp: datetime
    version: str
    services: Dict[str, str]
    
    class Config:
        json_schema_extra = {
            "example": {
                "status": "healthy",
                "timestamp": "2024-01-15T10:30:00",
                "version": "0.1.0",
                "services": {
                    "qdrant": "connected",
                    "openai": "connected"
                }
            }
        }


class ErrorResponse(BaseModel):
    """Error response model."""
    error: str
    detail: Optional[str] = None
    timestamp: datetime
