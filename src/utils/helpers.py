"""Utility helper functions."""

import hashlib
import uuid
from datetime import datetime
from typing import List


def generate_id(prefix: str = "") -> str:
    """Generate unique ID."""
    unique_id = str(uuid.uuid4())
    return f"{prefix}_{unique_id}" if prefix else unique_id


def generate_document_id(filename: str) -> str:
    """Generate document ID from filename."""
    timestamp = datetime.now().isoformat()
    content = f"{filename}_{timestamp}"
    hash_obj = hashlib.md5(content.encode())
    return f"doc_{hash_obj.hexdigest()[:12]}"


def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> List[str]:
    """Split text into overlapping chunks."""
    if not text:
        return []
    
    words = text.split()
    chunks = []
    
    for i in range(0, len(words), chunk_size - overlap):
        chunk = " ".join(words[i:i + chunk_size])
        if chunk:
            chunks.append(chunk)
    
    return chunks


def calculate_confidence(scores: List[float]) -> float:
    """Calculate confidence score from retrieval scores."""
    if not scores:
        return 0.0
    
    # Average of top scores
    return sum(scores) / len(scores)


def format_medical_disclaimer() -> str:
    """Return standard medical disclaimer."""
    return (
        "\n\n⚕️ **Medical Disclaimer:** This information is for educational purposes only "
        "and should not be considered medical advice. Always consult a qualified healthcare "
        "professional for diagnosis and treatment."
    )
