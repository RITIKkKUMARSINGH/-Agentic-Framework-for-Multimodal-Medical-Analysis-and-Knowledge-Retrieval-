"""FastAPI main application."""

import time
import os
from datetime import datetime
from typing import Optional
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from contextlib import asynccontextmanager

from src.config import settings
from src.models.schemas import (
    TextQueryRequest, TextQueryResponse, DocumentUploadResponse,
    DocumentListResponse, HealthResponse, ErrorResponse
)
from src.models.patient_schemas import (
    PatientCreate, PatientResponse, PatientUpdate,
    MedicalRecordCreate, MedicalRecordResponse,
    AppointmentCreate, AppointmentResponse, AppointmentStatus,
    PrescriptionCreate, PrescriptionResponse,
    VitalSignsCreate, VitalSignsResponse
)
from src.agents.orchestrator import orchestrator
from src.services.document_processor import document_processor
from src.services.embeddings import embedding_service
from src.services.vector_store import vector_store
from src.services.patient_service import patient_service
from src.utils.logger import logger
from src.utils.helpers import generate_id, generate_document_id


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifecycle management."""
    logger.info("Starting Medical AI Assistant...")
    logger.info(f"Version: {settings.APP_VERSION}")
    yield
    logger.info("Shutting down Medical AI Assistant...")


# Initialize FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="GenAI-powered multi-agent system for medical assistance",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/", tags=["Root"])
async def root():
    """Serve the hospital homepage."""
    return FileResponse("static/hospital-home.html")


@app.get("/assistant", tags=["Root"])
async def assistant():
    """Serve the AI assistant UI."""
    return FileResponse("static/index.html")


@app.get("/health", response_model=HealthResponse, tags=["Health"])
async def health_check():
    """Health check endpoint."""
    try:
        # Check Qdrant connection
        qdrant_status = "connected"
        try:
            collection_info = vector_store.get_collection_info()
            qdrant_status = "connected"
        except Exception as e:
            logger.warning(f"Qdrant health check failed: {e}")
            qdrant_status = "disconnected"
        
        # Check Gemini API key is configured
        gemini_status = "configured" if settings.GOOGLE_API_KEY and not settings.GOOGLE_API_KEY.startswith("your-") else "not_configured"
        
        # Overall status
        overall_status = "healthy" if qdrant_status == "connected" and gemini_status == "configured" else "degraded"
        
        return HealthResponse(
            status=overall_status,
            timestamp=datetime.now(),
            version=settings.APP_VERSION,
            services={
                "qdrant": qdrant_status,
                "gemini": gemini_status
            }
        )
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        raise HTTPException(status_code=503, detail="Service unhealthy")


@app.post("/api/v1/query/text", response_model=TextQueryResponse, tags=["Query"])
async def query_text(request: TextQueryRequest):
    """Process text query."""
    try:
        start_time = time.time()
        query_id = generate_id("query")
        
        logger.info(f"Received query: {request.query[:100]}...")
        
        # Process through orchestrator
        result = orchestrator.process_query(
            query=request.query,
            user_id=request.user_id or "anonymous"
        )
        
        processing_time = int((time.time() - start_time) * 1000)
        
        response = TextQueryResponse(
            query_id=query_id,
            query=request.query,
            answer=result["answer"],
            sources=result["sources"],
            confidence_score=result["confidence_score"],
            timestamp=datetime.now(),
            processing_time_ms=processing_time
        )
        
        logger.info(f"Query processed in {processing_time}ms")
        return response
    
    except Exception as e:
        logger.error(f"Error processing query: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/documents/upload", response_model=DocumentUploadResponse, tags=["Documents"])
async def upload_document(file: UploadFile = File(...)):
    """Upload and process a medical document."""
    file_path = None
    try:
        logger.info(f"Uploading document: {file.filename}")
        
        # Validate file type
        allowed_extensions = ['.pdf', '.txt', '.docx', '.doc']
        file_ext = '.' + file.filename.split('.')[-1].lower() if '.' in file.filename else ''
        
        if file_ext not in allowed_extensions:
            raise HTTPException(
                status_code=400,
                detail=f"File type not supported. Allowed: {', '.join(allowed_extensions)}"
            )
        
        # Check file size
        content = await file.read()
        if len(content) > settings.MAX_UPLOAD_SIZE:
            raise HTTPException(
                status_code=400,
                detail=f"File too large. Maximum size: {settings.MAX_UPLOAD_SIZE / (1024*1024):.0f}MB"
            )
        
        # Generate document ID
        document_id = generate_document_id(file.filename)
        
        # Save file
        file_path = document_processor.save_uploaded_file(content, file.filename)
        
        # Process document
        processed = document_processor.process_document(file_path, document_id)
        
        if not processed["chunks"]:
            error_msg = processed.get("metadata", {}).get("error", "Could not extract text from document")
            logger.warning(f"Document processing failed: {error_msg}")
            return DocumentUploadResponse(
                document_id=document_id,
                filename=file.filename,
                file_size=len(content),
                status="failed",
                message=f"Document uploaded but processing failed: {error_msg}",
                chunks_created=0
            )
        
        # Generate embeddings for chunks
        chunk_texts = [chunk["text"] for chunk in processed["chunks"]]
        
        try:
            embeddings = embedding_service.generate_embeddings_batch(chunk_texts)
        except Exception as e:
            logger.error(f"Embedding generation failed: {e}")
            # Clean up uploaded file
            if file_path and os.path.exists(file_path):
                try:
                    os.remove(file_path)
                except:
                    pass
            raise HTTPException(
                status_code=500,
                detail=f"Failed to generate embeddings: {str(e)}"
            )
        
        # Store in vector database
        metadatas = [
            {
                "chunk_id": chunk["chunk_id"],
                "document_id": document_id,
                "document_name": file.filename,
                "chunk_index": chunk["chunk_index"]
            }
            for chunk in processed["chunks"]
        ]
        
        try:
            chunks_stored = vector_store.add_documents(
                embeddings=embeddings,
                texts=chunk_texts,
                metadatas=metadatas
            )
        except Exception as e:
            logger.error(f"Vector storage failed: {e}")
            # Clean up uploaded file
            if file_path and os.path.exists(file_path):
                try:
                    os.remove(file_path)
                except:
                    pass
            raise HTTPException(
                status_code=500,
                detail=f"Failed to store vectors: {str(e)}"
            )
        
        logger.info(f"Document processed successfully: {chunks_stored} chunks stored")
        
        return DocumentUploadResponse(
            document_id=document_id,
            filename=file.filename,
            file_size=len(content),
            status="success",
            message="Document processed and indexed successfully",
            chunks_created=chunks_stored
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error uploading document: {e}")
        # Clean up uploaded file on error
        if file_path and os.path.exists(file_path):
            try:
                os.remove(file_path)
            except:
                pass
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/documents", response_model=DocumentListResponse, tags=["Documents"])
async def list_documents():
    """List all uploaded documents."""
    try:
        documents = document_processor.list_documents()
        
        return DocumentListResponse(
            documents=documents,
            total_count=len(documents)
        )
    except Exception as e:
        logger.error(f"Error listing documents: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/api/v1/documents/{document_id}", tags=["Documents"])
async def delete_document(document_id: str):
    """Delete a document and its embeddings."""
    try:
        success = vector_store.delete_by_document_id(document_id)
        
        if success:
            return {"message": f"Document {document_id} deleted successfully"}
        else:
            raise HTTPException(status_code=404, detail="Document not found")
    except Exception as e:
        logger.error(f"Error deleting document: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/stats", tags=["Statistics"])
async def get_statistics():
    """Get system statistics."""
    try:
        collection_info = vector_store.get_collection_info()
        documents = document_processor.list_documents()
        
        # Patient statistics
        patients = patient_service.list_patients()
        appointments = patient_service.list_appointments()
        
        return {
            "total_documents": len(documents),
            "total_chunks": collection_info.get("points_count", 0),
            "vector_database": collection_info,
            "total_patients": len(patients),
            "total_appointments": len(appointments),
            "scheduled_appointments": len([a for a in appointments if a.status == AppointmentStatus.SCHEDULED])
        }
    except Exception as e:
        logger.error(f"Error getting statistics: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ==================== PATIENT MANAGEMENT ENDPOINTS ====================

@app.post("/api/v1/patients", response_model=PatientResponse, tags=["Patients"])
async def create_patient(patient: PatientCreate):
    """Create a new patient."""
    try:
        result = patient_service.create_patient(patient)
        return result
    except Exception as e:
        logger.error(f"Error creating patient: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/patients", response_model=list[PatientResponse], tags=["Patients"])
async def list_patients(skip: int = 0, limit: int = 100):
    """List all patients."""
    try:
        return patient_service.list_patients(skip=skip, limit=limit)
    except Exception as e:
        logger.error(f"Error listing patients: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/patients/search", response_model=list[PatientResponse], tags=["Patients"])
async def search_patients(q: str):
    """Search patients by name or phone."""
    try:
        return patient_service.search_patients(q)
    except Exception as e:
        logger.error(f"Error searching patients: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/patients/{patient_id}", response_model=PatientResponse, tags=["Patients"])
async def get_patient(patient_id: str):
    """Get patient by ID."""
    try:
        patient = patient_service.get_patient(patient_id)
        if not patient:
            raise HTTPException(status_code=404, detail="Patient not found")
        return patient
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting patient: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/medical-records", response_model=MedicalRecordResponse, tags=["Medical Records"])
async def create_medical_record(record: MedicalRecordCreate):
    """Create a medical record."""
    try:
        # Verify patient exists
        patient = patient_service.get_patient(record.patient_id)
        if not patient:
            raise HTTPException(status_code=404, detail="Patient not found")
        
        result = patient_service.create_medical_record(record)
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating medical record: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/patients/{patient_id}/records", response_model=list[MedicalRecordResponse], tags=["Medical Records"])
async def get_patient_records(patient_id: str):
    """Get all medical records for a patient."""
    try:
        return patient_service.get_patient_records(patient_id)
    except Exception as e:
        logger.error(f"Error getting medical records: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/appointments", response_model=AppointmentResponse, tags=["Appointments"])
async def create_appointment(appointment: AppointmentCreate):
    """Create an appointment."""
    try:
        # Verify patient exists
        patient = patient_service.get_patient(appointment.patient_id)
        if not patient:
            raise HTTPException(status_code=404, detail="Patient not found")
        
        result = patient_service.create_appointment(appointment)
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating appointment: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/appointments", response_model=list[AppointmentResponse], tags=["Appointments"])
async def list_appointments(status: Optional[AppointmentStatus] = None):
    """List all appointments, optionally filtered by status."""
    try:
        return patient_service.list_appointments(status=status)
    except Exception as e:
        logger.error(f"Error listing appointments: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/patients/{patient_id}/appointments", response_model=list[AppointmentResponse], tags=["Appointments"])
async def get_patient_appointments(patient_id: str):
    """Get all appointments for a patient."""
    try:
        return patient_service.get_patient_appointments(patient_id)
    except Exception as e:
        logger.error(f"Error getting appointments: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/prescriptions", response_model=PrescriptionResponse, tags=["Prescriptions"])
async def create_prescription(prescription: PrescriptionCreate):
    """Create a prescription."""
    try:
        # Verify patient exists
        patient = patient_service.get_patient(prescription.patient_id)
        if not patient:
            raise HTTPException(status_code=404, detail="Patient not found")
        
        result = patient_service.create_prescription(prescription)
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating prescription: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/patients/{patient_id}/prescriptions", response_model=list[PrescriptionResponse], tags=["Prescriptions"])
async def get_patient_prescriptions(patient_id: str):
    """Get all prescriptions for a patient."""
    try:
        return patient_service.get_patient_prescriptions(patient_id)
    except Exception as e:
        logger.error(f"Error getting prescriptions: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/vital-signs", response_model=VitalSignsResponse, tags=["Vital Signs"])
async def record_vital_signs(vitals: VitalSignsCreate):
    """Record vital signs."""
    try:
        # Verify patient exists
        patient = patient_service.get_patient(vitals.patient_id)
        if not patient:
            raise HTTPException(status_code=404, detail="Patient not found")
        
        result = patient_service.create_vital_signs(vitals)
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error recording vital signs: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/patients/{patient_id}/vital-signs", response_model=list[VitalSignsResponse], tags=["Vital Signs"])
async def get_patient_vitals(patient_id: str):
    """Get all vital signs for a patient."""
    try:
        return patient_service.get_patient_vitals(patient_id)
    except Exception as e:
        logger.error(f"Error getting vital signs: {e}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "src.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG
    )
