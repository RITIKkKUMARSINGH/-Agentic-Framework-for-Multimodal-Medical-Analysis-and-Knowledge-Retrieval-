// Patient Management JavaScript

let currentPatientId = null;

// Helper function for escaping HTML (if not already defined)
if (typeof escapeHtml === 'undefined') {
    function escapeHtml(text) {
        if (!text) return '';
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }
}

// Load Patients
async function loadPatients() {
    const grid = document.getElementById('patientsGrid');
    grid.innerHTML = '<div class="loading"><i class="fas fa-spinner fa-spin"></i><p>Loading patients...</p></div>';
    
    try {
        const response = await fetch(`${API_BASE}/api/v1/patients`);
        const patients = await response.json();
        
        if (patients.length > 0) {
            grid.innerHTML = patients.map(patient => `
                <div class="patient-card" onclick="showPatientDetail('${patient.patient_id}')">
                    <div class="patient-header">
                        <div style="display: flex; align-items: center;">
                            <div class="patient-avatar">
                                ${patient.first_name.charAt(0)}${patient.last_name.charAt(0)}
                            </div>
                            <div class="patient-info">
                                <h4>${escapeHtml(patient.first_name)} ${escapeHtml(patient.last_name)}</h4>
                                <span class="badge badge-primary">${patient.age} years</span>
                            </div>
                        </div>
                    </div>
                    <div class="patient-meta">
                        <div><i class="fas fa-venus-mars"></i> ${patient.gender.charAt(0).toUpperCase() + patient.gender.slice(1)}</div>
                        ${patient.blood_group ? `<div><i class="fas fa-tint"></i> ${patient.blood_group}</div>` : ''}
                        <div><i class="fas fa-phone"></i> ${patient.phone}</div>
                        ${patient.email ? `<div><i class="fas fa-envelope"></i> ${patient.email}</div>` : ''}
                        ${patient.allergies ? `<div><i class="fas fa-exclamation-triangle" style="color: var(--danger-color);"></i> Allergies: ${escapeHtml(patient.allergies)}</div>` : ''}
                    </div>
                </div>
            `).join('');
        } else {
            grid.innerHTML = '<div class="loading"><i class="fas fa-user-plus"></i><p>No patients yet. Add your first patient!</p></div>';
        }
    } catch (error) {
        console.error('Error loading patients:', error);
        grid.innerHTML = '<div class="loading"><i class="fas fa-exclamation-circle"></i><p>Error loading patients</p></div>';
    }
}

// Search Patients
async function searchPatients() {
    const query = document.getElementById('patientSearch').value;
    
    if (!query || query.length < 2) {
        loadPatients();
        return;
    }
    
    const grid = document.getElementById('patientsGrid');
    grid.innerHTML = '<div class="loading"><i class="fas fa-spinner fa-spin"></i><p>Searching...</p></div>';
    
    try {
        const response = await fetch(`${API_BASE}/api/v1/patients/search?q=${encodeURIComponent(query)}`);
        const patients = await response.json();
        
        if (patients.length > 0) {
            grid.innerHTML = patients.map(patient => `
                <div class="patient-card" onclick="showPatientDetail('${patient.patient_id}')">
                    <div class="patient-header">
                        <div style="display: flex; align-items: center;">
                            <div class="patient-avatar">
                                ${patient.first_name.charAt(0)}${patient.last_name.charAt(0)}
                            </div>
                            <div class="patient-info">
                                <h4>${escapeHtml(patient.first_name)} ${escapeHtml(patient.last_name)}</h4>
                                <span class="badge badge-primary">${patient.age} years</span>
                            </div>
                        </div>
                    </div>
                    <div class="patient-meta">
                        <div><i class="fas fa-venus-mars"></i> ${patient.gender.charAt(0).toUpperCase() + patient.gender.slice(1)}</div>
                        ${patient.blood_group ? `<div><i class="fas fa-tint"></i> ${patient.blood_group}</div>` : ''}
                        <div><i class="fas fa-phone"></i> ${patient.phone}</div>
                    </div>
                </div>
            `).join('');
        } else {
            grid.innerHTML = '<div class="loading"><i class="fas fa-search"></i><p>No patients found</p></div>';
        }
    } catch (error) {
        console.error('Error searching patients:', error);
    }
}

// Show Add Patient Modal
function showAddPatientModal() {
    document.getElementById('addPatientModal').style.display = 'flex';
}

// Submit Patient
async function submitPatient(event) {
    event.preventDefault();
    
    const form = event.target;
    const formData = new FormData(form);
    
    const patientData = {
        first_name: formData.get('first_name'),
        last_name: formData.get('last_name'),
        date_of_birth: formData.get('date_of_birth'),
        gender: formData.get('gender'),
        blood_group: formData.get('blood_group') || null,
        phone: formData.get('phone'),
        email: formData.get('email') || null,
        address: formData.get('address') || null,
        emergency_contact_name: formData.get('emergency_contact_name') || null,
        emergency_contact_phone: formData.get('emergency_contact_phone') || null,
        allergies: formData.get('allergies') || null,
        medical_history: formData.get('medical_history') || null
    };
    
    try {
        const response = await fetch(`${API_BASE}/api/v1/patients`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(patientData)
        });
        
        if (response.ok) {
            const result = await response.json();
            closeModal('addPatientModal');
            form.reset();
            loadPatients();
            alert('Patient added successfully!');
        } else {
            const error = await response.json();
            alert('Error: ' + (error.detail || 'Failed to add patient'));
        }
    } catch (error) {
        console.error('Error:', error);
        alert('Failed to add patient. Please try again.');
    }
}

// Show Patient Detail
async function showPatientDetail(patientId) {
    currentPatientId = patientId;
    const modal = document.getElementById('patientDetailModal');
    const content = document.getElementById('patientDetailContent');
    
    modal.style.display = 'flex';
    content.innerHTML = '<div class="loading"><i class="fas fa-spinner fa-spin"></i><p>Loading patient details...</p></div>';
    
    try {
        const [patientRes, recordsRes, appointmentsRes, prescriptionsRes] = await Promise.all([
            fetch(`${API_BASE}/api/v1/patients/${patientId}`),
            fetch(`${API_BASE}/api/v1/patients/${patientId}/records`),
            fetch(`${API_BASE}/api/v1/patients/${patientId}/appointments`),
            fetch(`${API_BASE}/api/v1/patients/${patientId}/prescriptions`)
        ]);
        
        const patient = await patientRes.json();
        const records = await recordsRes.json();
        const appointments = await appointmentsRes.json();
        const prescriptions = await prescriptionsRes.json();
        
        content.innerHTML = `
            <div class="detail-tabs">
                <button class="detail-tab active" onclick="switchDetailTab('info')">
                    <i class="fas fa-user"></i> Information
                </button>
                <button class="detail-tab" onclick="switchDetailTab('records')">
                    <i class="fas fa-file-medical"></i> Medical Records (${records.length})
                </button>
                <button class="detail-tab" onclick="switchDetailTab('appointments')">
                    <i class="fas fa-calendar"></i> Appointments (${appointments.length})
                </button>
                <button class="detail-tab" onclick="switchDetailTab('prescriptions')">
                    <i class="fas fa-pills"></i> Prescriptions (${prescriptions.length})
                </button>
            </div>
            
            <div class="detail-section" id="detailInfo">
                <div class="detail-info-grid">
                    <div class="detail-item">
                        <label>Full Name</label>
                        <value>${escapeHtml(patient.first_name)} ${escapeHtml(patient.last_name)}</value>
                    </div>
                    <div class="detail-item">
                        <label>Age</label>
                        <value>${patient.age} years</value>
                    </div>
                    <div class="detail-item">
                        <label>Gender</label>
                        <value>${patient.gender.charAt(0).toUpperCase() + patient.gender.slice(1)}</value>
                    </div>
                    <div class="detail-item">
                        <label>Blood Group</label>
                        <value>${patient.blood_group || 'N/A'}</value>
                    </div>
                    <div class="detail-item">
                        <label>Phone</label>
                        <value>${patient.phone}</value>
                    </div>
                    <div class="detail-item">
                        <label>Email</label>
                        <value>${patient.email || 'N/A'}</value>
                    </div>
                    ${patient.address ? `
                        <div class="detail-item" style="grid-column: 1 / -1;">
                            <label>Address</label>
                            <value>${escapeHtml(patient.address)}</value>
                        </div>
                    ` : ''}
                    ${patient.allergies ? `
                        <div class="detail-item" style="grid-column: 1 / -1;">
                            <label><i class="fas fa-exclamation-triangle" style="color: var(--danger-color);"></i> Allergies</label>
                            <value>${escapeHtml(patient.allergies)}</value>
                        </div>
                    ` : ''}
                    ${patient.medical_history ? `
                        <div class="detail-item" style="grid-column: 1 / -1;">
                            <label>Medical History</label>
                            <value>${escapeHtml(patient.medical_history)}</value>
                        </div>
                    ` : ''}
                </div>
            </div>
            
            <div class="detail-section" id="detailRecords" style="display: none;">
                ${records.length > 0 ? records.map(record => `
                    <div class="record-item">
                        <h5><i class="fas fa-stethoscope"></i> ${escapeHtml(record.diagnosis)}</h5>
                        <p><strong>Date:</strong> ${new Date(record.created_at).toLocaleDateString()}</p>
                        <p><strong>Symptoms:</strong> ${escapeHtml(record.symptoms)}</p>
                        <p><strong>Treatment:</strong> ${escapeHtml(record.treatment)}</p>
                        ${record.doctor_notes ? `<p><strong>Notes:</strong> ${escapeHtml(record.doctor_notes)}</p>` : ''}
                        <p><strong>Doctor:</strong> ${record.created_by}</p>
                    </div>
                `).join('') : '<p style="text-align: center; color: var(--text-secondary);">No medical records yet</p>'}
            </div>
            
            <div class="detail-section" id="detailAppointments" style="display: none;">
                ${appointments.length > 0 ? appointments.map(apt => `
                    <div class="appointment-card" style="display: block;">
                        <div style="display: flex; justify-content: space-between; align-items: start; margin-bottom: 10px;">
                            <div>
                                <h5>${new Date(apt.appointment_date).toLocaleDateString('en-US', { weekday: 'long', year: 'numeric', month: 'long', day: 'numeric' })}</h5>
                                <p style="font-size: 14px; color: var(--text-secondary);">${new Date(apt.appointment_date).toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' })}</p>
                            </div>
                            <span class="appointment-status status-${apt.status}">${apt.status}</span>
                        </div>
                        <p><strong>Type:</strong> ${apt.appointment_type}</p>
                        <p><strong>Doctor:</strong> ${escapeHtml(apt.doctor_name)} (${apt.department})</p>
                        ${apt.reason ? `<p><strong>Reason:</strong> ${escapeHtml(apt.reason)}</p>` : ''}
                    </div>
                `).join('') : '<p style="text-align: center; color: var(--text-secondary);">No appointments scheduled</p>'}
            </div>
            
            <div class="detail-section" id="detailPrescriptions" style="display: none;">
                ${prescriptions.length > 0 ? prescriptions.map(presc => `
                    <div class="record-item">
                        <h5><i class="fas fa-pills"></i> ${escapeHtml(presc.medication_name)}</h5>
                        <p><strong>Dosage:</strong> ${escapeHtml(presc.dosage)} - ${escapeHtml(presc.frequency)}</p>
                        <p><strong>Duration:</strong> ${escapeHtml(presc.duration)}</p>
                        ${presc.instructions ? `<p><strong>Instructions:</strong> ${escapeHtml(presc.instructions)}</p>` : ''}
                        <p><strong>Prescribed by:</strong> ${presc.prescribed_by} on ${new Date(presc.prescribed_at).toLocaleDateString()}</p>
                    </div>
                `).join('') : '<p style="text-align: center; color: var(--text-secondary);">No prescriptions</p>'}
            </div>
        `;
    } catch (error) {
        console.error('Error loading patient details:', error);
        content.innerHTML = '<div class="loading"><i class="fas fa-exclamation-circle"></i><p>Error loading patient details</p></div>';
    }
}

// Switch Detail Tab
function switchDetailTab(tab) {
    document.querySelectorAll('.detail-tab').forEach(t => t.classList.remove('active'));
    event.target.closest('.detail-tab').classList.add('active');
    
    document.querySelectorAll('.detail-section').forEach(s => s.style.display = 'none');
    
    if (tab === 'info') {
        document.getElementById('detailInfo').style.display = 'block';
    } else if (tab === 'records') {
        document.getElementById('detailRecords').style.display = 'block';
    } else if (tab === 'appointments') {
        document.getElementById('detailAppointments').style.display = 'block';
    } else if (tab === 'prescriptions') {
        document.getElementById('detailPrescriptions').style.display = 'block';
    }
}

// Load Appointments
async function loadAppointments() {
    const list = document.getElementById('appointmentsList');
    list.innerHTML = '<div class="loading"><i class="fas fa-spinner fa-spin"></i><p>Loading appointments...</p></div>';
    
    try {
        const response = await fetch(`${API_BASE}/api/v1/appointments`);
        const appointments = await response.json();
        
        if (appointments.length > 0) {
            // Sort by date
            appointments.sort((a, b) => new Date(b.appointment_date) - new Date(a.appointment_date));
            
            list.innerHTML = appointments.map(apt => {
                const date = new Date(apt.appointment_date);
                return `
                    <div class="appointment-card">
                        <div class="appointment-date">
                            <div class="day">${date.getDate()}</div>
                            <div class="month">${date.toLocaleString('default', { month: 'short' })}</div>
                        </div>
                        <div class="appointment-info">
                            <h4>${escapeHtml(apt.patient_name)}</h4>
                            <div class="appointment-details">
                                <span><i class="fas fa-clock"></i> ${date.toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' })}</span>
                                <span><i class="fas fa-user-md"></i> ${escapeHtml(apt.doctor_name)}</span>
                                <span><i class="fas fa-hospital"></i> ${apt.department}</span>
                                <span><i class="fas fa-tag"></i> ${apt.appointment_type}</span>
                            </div>
                            ${apt.reason ? `<p style="margin-top: 8px; font-size: 14px;"><strong>Reason:</strong> ${escapeHtml(apt.reason)}</p>` : ''}
                        </div>
                        <div class="appointment-status status-${apt.status}">
                            ${apt.status.replace('_', ' ')}
                        </div>
                    </div>
                `;
            }).join('');
        } else {
            list.innerHTML = '<div class="loading"><i class="fas fa-calendar-plus"></i><p>No appointments scheduled</p></div>';
        }
    } catch (error) {
        console.error('Error loading appointments:', error);
        list.innerHTML = '<div class="loading"><i class="fas fa-exclamation-circle"></i><p>Error loading appointments</p></div>';
    }
}

// Show Add Appointment Modal
async function showAddAppointmentModal() {
    const modal = document.getElementById('addAppointmentModal');
    const select = document.getElementById('appointmentPatientSelect');
    
    // Load patients for dropdown
    try {
        const response = await fetch(`${API_BASE}/api/v1/patients`);
        const patients = await response.json();
        
        select.innerHTML = '<option value="">Select Patient</option>' + 
            patients.map(p => `<option value="${p.patient_id}">${p.first_name} ${p.last_name}</option>`).join('');
    } catch (error) {
        console.error('Error loading patients:', error);
    }
    
    modal.style.display = 'flex';
}

// Submit Appointment
async function submitAppointment(event) {
    event.preventDefault();
    
    const form = event.target;
    const formData = new FormData(form);
    
    const appointmentData = {
        patient_id: formData.get('patient_id'),
        appointment_date: formData.get('appointment_date'),
        appointment_type: formData.get('appointment_type'),
        doctor_name: formData.get('doctor_name'),
        department: formData.get('department'),
        reason: formData.get('reason') || null
    };
    
    try {
        const response = await fetch(`${API_BASE}/api/v1/appointments`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(appointmentData)
        });
        
        if (response.ok) {
            closeModal('addAppointmentModal');
            form.reset();
            loadAppointments();
            alert('Appointment scheduled successfully!');
        } else {
            const error = await response.json();
            alert('Error: ' + (error.detail || 'Failed to schedule appointment'));
        }
    } catch (error) {
        console.error('Error:', error);
        alert('Failed to schedule appointment. Please try again.');
    }
}

// Close Modal
function closeModal(modalId) {
    document.getElementById(modalId).style.display = 'none';
}

// Helper function for escaping HTML
function escapeHtml(text) {
    if (!text) return '';
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}
