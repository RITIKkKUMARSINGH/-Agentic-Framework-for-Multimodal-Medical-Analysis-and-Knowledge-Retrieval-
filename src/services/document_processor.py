"""Document processing service using Docling."""

import os
from pathlib import Path
from typing import List, Dict, Any
from docling.document_converter import DocumentConverter
from src.config import settings
from src.utils.logger import logger
from src.utils.helpers import chunk_text, generate_id


class DocumentProcessor:
    """Process documents and extract text for RAG."""
    
    def __init__(self):
        """Initialize document processor."""
        self.converter = DocumentConverter()
        self.upload_dir = Path(settings.UPLOAD_DIR)
        self.upload_dir.mkdir(parents=True, exist_ok=True)
        logger.info("Initialized DocumentProcessor")
    
    def process_document(self, file_path: str, document_id: str) -> Dict[str, Any]:
        """Process a document and extract text chunks."""
        try:
            logger.info(f"Processing document: {file_path}")
            
            # Convert document to markdown
            result = self.converter.convert(file_path)
            
            # Extract text content
            full_text = result.document.export_to_markdown()
            
            if not full_text or len(full_text.strip()) < 10:
                logger.warning(f"Document appears to be empty or too short: {file_path}")
                return {
                    "document_id": document_id,
                    "full_text": full_text,
                    "chunks": [],
                    "metadata": {"error": "Document empty or unreadable"}
                }
            
            # Chunk the text
            chunks = chunk_text(
                full_text,
                chunk_size=settings.CHUNK_SIZE,
                overlap=settings.CHUNK_OVERLAP
            )
            
            # Prepare chunk metadata
            chunk_data = []
            for idx, chunk in enumerate(chunks):
                chunk_data.append({
                    "chunk_id": generate_id("chunk"),
                    "chunk_index": idx,
                    "text": chunk,
                    "document_id": document_id,
                    "document_name": os.path.basename(file_path)
                })
            
            logger.info(f"Processed document into {len(chunks)} chunks")
            
            return {
                "document_id": document_id,
                "full_text": full_text,
                "chunks": chunk_data,
                "metadata": {
                    "total_chunks": len(chunks),
                    "text_length": len(full_text)
                }
            }
        
        except Exception as e:
            logger.error(f"Error processing document: {e}")
            return {
                "document_id": document_id,
                "full_text": "",
                "chunks": [],
                "metadata": {"error": str(e)}
            }
    
    def save_uploaded_file(self, file_content: bytes, filename: str) -> str:
        """Save uploaded file to disk."""
        try:
            file_path = self.upload_dir / filename
            
            # Handle duplicate filenames
            counter = 1
            original_path = file_path
            while file_path.exists():
                file_path = original_path.parent / f"{original_path.stem}_{counter}{original_path.suffix}"
                counter += 1
            
            with open(file_path, "wb") as f:
                f.write(file_content)
            
            logger.info(f"Saved file: {file_path}")
            return str(file_path)
        
        except Exception as e:
            logger.error(f"Error saving file: {e}")
            raise
    
    def list_documents(self) -> List[Dict[str, Any]]:
        """List all uploaded documents."""
        try:
            documents = []
            for file_path in self.upload_dir.iterdir():
                if file_path.is_file():
                    documents.append({
                        "filename": file_path.name,
                        "size": file_path.stat().st_size,
                        "modified": file_path.stat().st_mtime
                    })
            return documents
        except Exception as e:
            logger.error(f"Error listing documents: {e}")
            return []


# Global instance
document_processor = DocumentProcessor()
