"""Patient management service with in-memory storage."""

from typing import List, Optional, Dict, Any
from datetime import datetime, date
import json
import os
import sys
from pathlib import Path
from src.models.patient_schemas import (
    PatientCreate, PatientResponse, MedicalRecordCreate, MedicalRecordResponse,
    AppointmentCreate, AppointmentResponse, AppointmentStatus,
    PrescriptionCreate, PrescriptionResponse, VitalSignsCreate, VitalSignsResponse
)
from src.utils.helpers import generate_id
from src.utils.logger import logger

# Import appropriate locking mechanism based on OS
if sys.platform == 'win32':
    import msvcrt
else:
    import fcntl


class PatientService:
    """Patient management service."""
    
    def __init__(self):
        """Initialize patient service with in-memory storage."""
        self.patients: Dict[str, Dict] = {}
        self.medical_records: Dict[str, Dict] = {}
        self.appointments: Dict[str, Dict] = {}
        self.prescriptions: Dict[str, Dict] = {}
        self.vital_signs: Dict[str, Dict] = {}
        
        # Storage file path
        self.data_dir = Path("data/patients")
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.data_file = self.data_dir / "patients_data.json"
        
        # Load existing data
        self._load_data()
        logger.info("Initialized PatientService")
    
    def _load_data(self):
        """Load data from file."""
        try:
            if self.data_file.exists():
                with open(self.data_file, 'r') as f:
                    data = json.load(f)
                    self.patients = data.get('patients', {})
                    self.medical_records = data.get('medical_records', {})
                    self.appointments = data.get('appointments', {})
                    self.prescriptions = data.get('prescriptions', {})
                    self.vital_signs = data.get('vital_signs', {})
                logger.info(f"Loaded {len(self.patients)} patients from storage")
        except Exception as e:
            logger.error(f"Error loading patient data: {e}")
    
    def _save_data(self):
        """Save data to file with file locking to prevent race conditions."""
        try:
            # Ensure directory exists
            self.data_dir.mkdir(parents=True, exist_ok=True)
            
            data = {
                'patients': self.patients,
                'medical_records': self.medical_records,
                'appointments': self.appointments,
                'prescriptions': self.prescriptions,
                'vital_signs': self.vital_signs
            }
            
            # Write to temporary file first
            temp_file = self.data_file.with_suffix('.tmp')
            
            with open(temp_file, 'w') as f:
                # Acquire exclusive lock (cross-platform)
                if sys.platform == 'win32':
                    msvcrt.locking(f.fileno(), msvcrt.LK_LOCK, 1)
                else:
                    fcntl.flock(f.fileno(), fcntl.LOCK_EX)
                
                try:
                    json.dump(data, f, indent=2, default=str)
                    f.flush()
                    os.fsync(f.fileno())
                finally:
                    # Release lock
                    if sys.platform == 'win32':
                        msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, 1)
                    else:
                        fcntl.flock(f.fileno(), fcntl.LOCK_UN)
            
            # Atomic rename
            temp_file.replace(self.data_file)
            
        except Exception as e:
            logger.error(f"Error saving patient data: {e}")
            # Clean up temp file if it exists
            if 'temp_file' in locals() and temp_file.exists():
                try:
                    temp_file.unlink()
                except:
                    pass
    
    def _calculate_age(self, dob: date) -> int:
        """Calculate age from date of birth."""
        today = date.today()
        return today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
    
    # Patient Management
    def create_patient(self, patient_data: PatientCreate) -> PatientResponse:
        """Create a new patient."""
        patient_id = generate_id("patient")
        
        patient = {
            "patient_id": patient_id,
            "first_name": patient_data.first_name,
            "last_name": patient_data.last_name,
            "date_of_birth": str(patient_data.date_of_birth),
            "gender": patient_data.gender,
            "blood_group": patient_data.blood_group,
            "phone": patient_data.phone,
            "email": patient_data.email,
            "address": patient_data.address,
            "emergency_contact_name": patient_data.emergency_contact_name,
            "emergency_contact_phone": patient_data.emergency_contact_phone,
            "medical_history": patient_data.medical_history,
            "allergies": patient_data.allergies,
            "current_medications": patient_data.current_medications,
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat()
        }
        
        self.patients[patient_id] = patient
        self._save_data()
        
        logger.info(f"Created patient: {patient_id}")
        
        return PatientResponse(
            patient_id=patient_id,
            age=self._calculate_age(patient_data.date_of_birth),
            created_at=datetime.now(),
            updated_at=datetime.now(),
            **{k: v for k, v in patient.items() if k not in ['patient_id', 'created_at', 'updated_at']}
        )
    
    def get_patient(self, patient_id: str) -> Optional[PatientResponse]:
        """Get patient by ID."""
        patient = self.patients.get(patient_id)
        if not patient:
            return None
        
        # Parse date_of_birth string to date object
        if isinstance(patient['date_of_birth'], str):
            dob = datetime.fromisoformat(patient['date_of_birth']).date()
        else:
            dob = patient['date_of_birth']
        
        # Create response with proper conversions
        return PatientResponse(
            patient_id=patient['patient_id'],
            first_name=patient['first_name'],
            last_name=patient['last_name'],
            date_of_birth=dob,
            age=self._calculate_age(dob),
            gender=patient['gender'],
            blood_group=patient.get('blood_group'),
            phone=patient['phone'],
            email=patient.get('email'),
            address=patient.get('address'),
            emergency_contact_name=patient.get('emergency_contact_name'),
            emergency_contact_phone=patient.get('emergency_contact_phone'),
            medical_history=patient.get('medical_history'),
            allergies=patient.get('allergies'),
            current_medications=patient.get('current_medications'),
            created_at=datetime.fromisoformat(patient['created_at']),
            updated_at=datetime.fromisoformat(patient['updated_at'])
        )
    
    def list_patients(self, skip: int = 0, limit: int = 100) -> List[PatientResponse]:
        """List all patients."""
        patients_list = list(self.patients.values())[skip:skip + limit]
        
        result = []
        for p in patients_list:
            # Parse date_of_birth string to date object
            if isinstance(p['date_of_birth'], str):
                dob = datetime.fromisoformat(p['date_of_birth']).date()
            else:
                dob = p['date_of_birth']
            
            result.append(PatientResponse(
                patient_id=p['patient_id'],
                first_name=p['first_name'],
                last_name=p['last_name'],
                date_of_birth=dob,
                age=self._calculate_age(dob),
                gender=p['gender'],
                blood_group=p.get('blood_group'),
                phone=p['phone'],
                email=p.get('email'),
                address=p.get('address'),
                emergency_contact_name=p.get('emergency_contact_name'),
                emergency_contact_phone=p.get('emergency_contact_phone'),
                medical_history=p.get('medical_history'),
                allergies=p.get('allergies'),
                current_medications=p.get('current_medications'),
                created_at=datetime.fromisoformat(p['created_at']),
                updated_at=datetime.fromisoformat(p['updated_at'])
            ))
        
        return result
    
    def search_patients(self, query: str) -> List[PatientResponse]:
        """Search patients by name or phone."""
        query_lower = query.lower()
        results = []
        
        for p in self.patients.values():
            if (query_lower in p['first_name'].lower() or
                query_lower in p['last_name'].lower() or
                query_lower in p['phone']):
                
                # Parse date_of_birth string to date object
                if isinstance(p['date_of_birth'], str):
                    dob = datetime.fromisoformat(p['date_of_birth']).date()
                else:
                    dob = p['date_of_birth']
                
                results.append(PatientResponse(
                    patient_id=p['patient_id'],
                    first_name=p['first_name'],
                    last_name=p['last_name'],
                    date_of_birth=dob,
                    age=self._calculate_age(dob),
                    gender=p['gender'],
                    blood_group=p.get('blood_group'),
                    phone=p['phone'],
                    email=p.get('email'),
                    address=p.get('address'),
                    emergency_contact_name=p.get('emergency_contact_name'),
                    emergency_contact_phone=p.get('emergency_contact_phone'),
                    medical_history=p.get('medical_history'),
                    allergies=p.get('allergies'),
                    current_medications=p.get('current_medications'),
                    created_at=datetime.fromisoformat(p['created_at']),
                    updated_at=datetime.fromisoformat(p['updated_at'])
                ))
        
        return results
    
    # Medical Records
    def create_medical_record(self, record_data: MedicalRecordCreate, doctor_id: str = "Dr. Smith") -> MedicalRecordResponse:
        """Create medical record."""
        record_id = generate_id("record")
        
        record = {
            "record_id": record_id,
            "patient_id": record_data.patient_id,
            "diagnosis": record_data.diagnosis,
            "symptoms": record_data.symptoms,
            "treatment": record_data.treatment,
            "prescription": record_data.prescription,
            "doctor_notes": record_data.doctor_notes,
            "follow_up_date": str(record_data.follow_up_date) if record_data.follow_up_date else None,
            "created_at": datetime.now().isoformat(),
            "created_by": doctor_id
        }
        
        self.medical_records[record_id] = record
        self._save_data()
        
        logger.info(f"Created medical record: {record_id}")
        
        return MedicalRecordResponse(
            created_at=datetime.now(),
            **record
        )
    
    def get_patient_records(self, patient_id: str) -> List[MedicalRecordResponse]:
        """Get all medical records for a patient."""
        records = [
            MedicalRecordResponse(
                created_at=datetime.fromisoformat(r['created_at']),
                **r
            )
            for r in self.medical_records.values()
            if r['patient_id'] == patient_id
        ]
        
        return sorted(records, key=lambda x: x.created_at, reverse=True)
    
    # Appointments
    def create_appointment(self, appointment_data: AppointmentCreate) -> AppointmentResponse:
        """Create appointment."""
        appointment_id = generate_id("appointment")
        
        patient = self.patients.get(appointment_data.patient_id)
        patient_name = f"{patient['first_name']} {patient['last_name']}" if patient else "Unknown"
        
        appointment = {
            "appointment_id": appointment_id,
            "patient_id": appointment_data.patient_id,
            "patient_name": patient_name,
            "appointment_date": appointment_data.appointment_date.isoformat(),
            "appointment_type": appointment_data.appointment_type,
            "doctor_name": appointment_data.doctor_name,
            "department": appointment_data.department,
            "reason": appointment_data.reason,
            "status": AppointmentStatus.SCHEDULED.value,
            "created_at": datetime.now().isoformat()
        }
        
        self.appointments[appointment_id] = appointment
        self._save_data()
        
        logger.info(f"Created appointment: {appointment_id}")
        
        return AppointmentResponse(
            appointment_date=appointment_data.appointment_date,
            status=AppointmentStatus.SCHEDULED,
            created_at=datetime.now(),
            **{k: v for k, v in appointment.items() if k not in ['appointment_date', 'status', 'created_at']}
        )
    
    def get_patient_appointments(self, patient_id: str) -> List[AppointmentResponse]:
        """Get all appointments for a patient."""
        appointments = [
            AppointmentResponse(
                appointment_date=datetime.fromisoformat(a['appointment_date']),
                status=AppointmentStatus(a['status']),
                created_at=datetime.fromisoformat(a['created_at']),
                **{k: v for k, v in a.items() if k not in ['appointment_date', 'status', 'created_at']}
            )
            for a in self.appointments.values()
            if a['patient_id'] == patient_id
        ]
        
        return sorted(appointments, key=lambda x: x.appointment_date, reverse=True)
    
    def list_appointments(self, status: Optional[AppointmentStatus] = None) -> List[AppointmentResponse]:
        """List all appointments, optionally filtered by status."""
        appointments = self.appointments.values()
        
        if status:
            appointments = [a for a in appointments if a['status'] == status.value]
        
        return [
            AppointmentResponse(
                appointment_date=datetime.fromisoformat(a['appointment_date']),
                status=AppointmentStatus(a['status']),
                created_at=datetime.fromisoformat(a['created_at']),
                **{k: v for k, v in a.items() if k not in ['appointment_date', 'status', 'created_at']}
            )
            for a in appointments
        ]
    
    # Prescriptions
    def create_prescription(self, prescription_data: PrescriptionCreate, doctor_id: str = "Dr. Smith") -> PrescriptionResponse:
        """Create prescription."""
        prescription_id = generate_id("prescription")
        
        prescription = {
            "prescription_id": prescription_id,
            "patient_id": prescription_data.patient_id,
            "medication_name": prescription_data.medication_name,
            "dosage": prescription_data.dosage,
            "frequency": prescription_data.frequency,
            "duration": prescription_data.duration,
            "instructions": prescription_data.instructions,
            "prescribed_by": doctor_id,
            "prescribed_at": datetime.now().isoformat()
        }
        
        self.prescriptions[prescription_id] = prescription
        self._save_data()
        
        logger.info(f"Created prescription: {prescription_id}")
        
        return PrescriptionResponse(
            prescribed_at=datetime.now(),
            **prescription
        )
    
    def get_patient_prescriptions(self, patient_id: str) -> List[PrescriptionResponse]:
        """Get all prescriptions for a patient."""
        prescriptions = [
            PrescriptionResponse(
                prescribed_at=datetime.fromisoformat(p['prescribed_at']),
                **p
            )
            for p in self.prescriptions.values()
            if p['patient_id'] == patient_id
        ]
        
        return sorted(prescriptions, key=lambda x: x.prescribed_at, reverse=True)
    
    # Vital Signs
    def create_vital_signs(self, vitals_data: VitalSignsCreate, recorded_by: str = "Nurse") -> VitalSignsResponse:
        """Record vital signs."""
        vitals_id = generate_id("vitals")
        
        # Calculate BP string
        bp = None
        if vitals_data.blood_pressure_systolic and vitals_data.blood_pressure_diastolic:
            bp = f"{vitals_data.blood_pressure_systolic}/{vitals_data.blood_pressure_diastolic}"
        
        # Calculate BMI
        bmi = None
        if vitals_data.weight and vitals_data.height:
            height_m = vitals_data.height / 100
            bmi = round(vitals_data.weight / (height_m ** 2), 2)
        
        vitals = {
            "vitals_id": vitals_id,
            "patient_id": vitals_data.patient_id,
            "blood_pressure": bp,
            "heart_rate": vitals_data.heart_rate,
            "temperature": vitals_data.temperature,
            "respiratory_rate": vitals_data.respiratory_rate,
            "oxygen_saturation": vitals_data.oxygen_saturation,
            "bmi": bmi,
            "notes": vitals_data.notes,
            "recorded_at": datetime.now().isoformat(),
            "recorded_by": recorded_by
        }
        
        self.vital_signs[vitals_id] = vitals
        self._save_data()
        
        logger.info(f"Recorded vital signs: {vitals_id}")
        
        return VitalSignsResponse(
            recorded_at=datetime.now(),
            **vitals
        )
    
    def get_patient_vitals(self, patient_id: str) -> List[VitalSignsResponse]:
        """Get all vital signs for a patient."""
        vitals = [
            VitalSignsResponse(
                recorded_at=datetime.fromisoformat(v['recorded_at']),
                **v
            )
            for v in self.vital_signs.values()
            if v['patient_id'] == patient_id
        ]
        
        return sorted(vitals, key=lambda x: x.recorded_at, reverse=True)


# Global instance
patient_service = PatientService()
