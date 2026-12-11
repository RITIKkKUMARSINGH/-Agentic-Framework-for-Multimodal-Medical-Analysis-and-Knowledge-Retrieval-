"""Pydantic models for patient management."""

from pydantic import BaseModel, Field, EmailStr
from typing import Optional, List
from datetime import datetime, date
from enum import Enum


class Gender(str, Enum):
    """Patient gender."""
    MALE = "male"
    FEMALE = "female"
    OTHER = "other"


class BloodGroup(str, Enum):
    """Blood group types."""
    A_POSITIVE = "A+"
    A_NEGATIVE = "A-"
    B_POSITIVE = "B+"
    B_NEGATIVE = "B-"
    AB_POSITIVE = "AB+"
    AB_NEGATIVE = "AB-"
    O_POSITIVE = "O+"
    O_NEGATIVE = "O-"


class AppointmentStatus(str, Enum):
    """Appointment status."""
    SCHEDULED = "scheduled"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    NO_SHOW = "no_show"


class PatientCreate(BaseModel):
    """Create patient request."""
    first_name: str = Field(..., min_length=1, max_length=100)
    last_name: str = Field(..., min_length=1, max_length=100)
    date_of_birth: date
    gender: Gender
    blood_group: Optional[BloodGroup] = None
    phone: str = Field(..., pattern=r'^\+?1?\d{9,15}$')
    email: Optional[EmailStr] = None
    address: Optional[str] = None
    emergency_contact_name: Optional[str] = None
    emergency_contact_phone: Optional[str] = None
    medical_history: Optional[str] = None
    allergies: Optional[str] = None
    current_medications: Optional[str] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "first_name": "John",
                "last_name": "Doe",
                "date_of_birth": "1990-05-15",
                "gender": "male",
                "blood_group": "O+",
                "phone": "+1234567890",
                "email": "john.doe@example.com",
                "address": "123 Medical St, Healthcare City",
                "emergency_contact_name": "Jane Doe",
                "emergency_contact_phone": "+1234567891",
                "allergies": "Penicillin"
            }
        }


class PatientUpdate(BaseModel):
    """Update patient request."""
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[EmailStr] = None
    address: Optional[str] = None
    emergency_contact_name: Optional[str] = None
    emergency_contact_phone: Optional[str] = None
    medical_history: Optional[str] = None
    allergies: Optional[str] = None
    current_medications: Optional[str] = None


class PatientResponse(BaseModel):
    """Patient response."""
    patient_id: str
    first_name: str
    last_name: str
    date_of_birth: date
    age: int
    gender: Gender
    blood_group: Optional[BloodGroup]
    phone: str
    email: Optional[str]
    address: Optional[str]
    emergency_contact_name: Optional[str]
    emergency_contact_phone: Optional[str]
    medical_history: Optional[str]
    allergies: Optional[str]
    current_medications: Optional[str]
    created_at: datetime
    updated_at: datetime


class MedicalRecordCreate(BaseModel):
    """Create medical record."""
    patient_id: str
    diagnosis: str
    symptoms: str
    treatment: str
    prescription: Optional[str] = None
    doctor_notes: Optional[str] = None
    follow_up_date: Optional[date] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "patient_id": "patient_123",
                "diagnosis": "Type 2 Diabetes Mellitus",
                "symptoms": "Increased thirst, frequent urination, fatigue",
                "treatment": "Lifestyle modifications, Metformin 500mg",
                "prescription": "Metformin 500mg twice daily",
                "doctor_notes": "Patient shows good response to treatment",
                "follow_up_date": "2024-03-15"
            }
        }


class MedicalRecordResponse(BaseModel):
    """Medical record response."""
    record_id: str
    patient_id: str
    diagnosis: str
    symptoms: str
    treatment: str
    prescription: Optional[str]
    doctor_notes: Optional[str]
    follow_up_date: Optional[date]
    created_at: datetime
    created_by: str


class AppointmentCreate(BaseModel):
    """Create appointment."""
    patient_id: str
    appointment_date: datetime
    appointment_type: str = Field(..., description="e.g., Consultation, Follow-up, Emergency")
    doctor_name: str
    department: str
    reason: Optional[str] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "patient_id": "patient_123",
                "appointment_date": "2024-02-20T10:00:00",
                "appointment_type": "Consultation",
                "doctor_name": "Dr. Smith",
                "department": "Cardiology",
                "reason": "Chest pain evaluation"
            }
        }


class AppointmentResponse(BaseModel):
    """Appointment response."""
    appointment_id: str
    patient_id: str
    patient_name: str
    appointment_date: datetime
    appointment_type: str
    doctor_name: str
    department: str
    reason: Optional[str]
    status: AppointmentStatus
    created_at: datetime


class PrescriptionCreate(BaseModel):
    """Create prescription."""
    patient_id: str
    medication_name: str
    dosage: str
    frequency: str
    duration: str
    instructions: Optional[str] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "patient_id": "patient_123",
                "medication_name": "Metformin",
                "dosage": "500mg",
                "frequency": "Twice daily",
                "duration": "30 days",
                "instructions": "Take with meals"
            }
        }


class PrescriptionResponse(BaseModel):
    """Prescription response."""
    prescription_id: str
    patient_id: str
    medication_name: str
    dosage: str
    frequency: str
    duration: str
    instructions: Optional[str]
    prescribed_by: str
    prescribed_at: datetime


class VitalSignsCreate(BaseModel):
    """Create vital signs record."""
    patient_id: str
    blood_pressure_systolic: Optional[int] = Field(None, ge=70, le=200)
    blood_pressure_diastolic: Optional[int] = Field(None, ge=40, le=130)
    heart_rate: Optional[int] = Field(None, ge=40, le=200)
    temperature: Optional[float] = Field(None, ge=35.0, le=42.0)
    respiratory_rate: Optional[int] = Field(None, ge=10, le=40)
    oxygen_saturation: Optional[int] = Field(None, ge=70, le=100)
    weight: Optional[float] = Field(None, ge=0, description="Weight in kg")
    height: Optional[float] = Field(None, ge=0, description="Height in cm")
    notes: Optional[str] = None


class VitalSignsResponse(BaseModel):
    """Vital signs response."""
    vitals_id: str
    patient_id: str
    blood_pressure: Optional[str]
    heart_rate: Optional[int]
    temperature: Optional[float]
    respiratory_rate: Optional[int]
    oxygen_saturation: Optional[int]
    bmi: Optional[float]
    notes: Optional[str]
    recorded_at: datetime
    recorded_by: str
