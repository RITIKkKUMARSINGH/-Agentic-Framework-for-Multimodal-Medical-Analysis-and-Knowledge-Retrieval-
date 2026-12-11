// Medical AI Assistant - Frontend JavaScript

const API_BASE = 'http://localhost:8000';
let queryCount = 0;

// Helper function for escaping HTML
function escapeHtml(text) {
    if (!text) return '';
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
    initializeTabs();
    initializeFileUpload();
    checkSystemHealth();
    loadStatistics();
    
    // Enter key to send message
    document.getElementById('queryInput').addEventListener('keydown', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendQuery();
        }
    });
});

// Tab Navigation
function initializeTabs() {
    const navBtns = document.querySelectorAll('.nav-btn');
    
    navBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            // Remove active class from all
            navBtns.forEach(b => b.classList.remove('active'));
            document.querySelectorAll('.tab-content').forEach(tab => tab.classList.remove('active'));
            
            // Add active class to clicked
            btn.classList.add('active');
            const tabId = btn.dataset.tab + 'Tab';
            document.getElementById(tabId).classList.add('active');
            
            // Load data for specific tabs
            if (btn.dataset.tab === 'documents') {
                loadDocuments();
            } else if (btn.dataset.tab === 'stats') {
                loadStatistics();
            } else if (btn.dataset.tab === 'patients') {
                loadPatients();
            } else if (btn.dataset.tab === 'appointments') {
                loadAppointments();
            }
        });
    });
}

// Send Query
async function sendQuery() {
    const input = document.getElementById('queryInput');
    const query = input.value.trim();
    
    if (!query) return;
    
    // Add user message
    addMessage('user', query);
    input.value = '';
    
    // Disable send button
    const sendBtn = document.getElementById('sendBtn');
    sendBtn.disabled = true;
    sendBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i><span>Processing...</span>';
    
    try {
        const response = await fetch(`${API_BASE}/api/v1/query/text`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                query: query,
                user_id: 'hospital_user'
            })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            addMessage('assistant', data.answer, data.sources, data.confidence_score, data.processing_time_ms);
            queryCount++;
        } else {
            addMessage('assistant', 'Sorry, I encountered an error processing your request. Please try again.', [], 0);
        }
    } catch (error) {
        console.error('Error:', error);
        addMessage('assistant', 'Sorry, I could not connect to the server. Please check if the backend is running.', [], 0);
    } finally {
        sendBtn.disabled = false;
        sendBtn.innerHTML = '<i class="fas fa-paper-plane"></i><span>Send</span>';
    }
}

// Add Message to Chat
function addMessage(role, content, sources = [], confidence = 0, processingTime = 0) {
    const messagesContainer = document.getElementById('chatMessages');
    
    // Remove welcome message if exists
    const welcomeMsg = messagesContainer.querySelector('.welcome-message');
    if (welcomeMsg) {
        welcomeMsg.remove();
    }
    
    const messageDiv = document.createElement('div');
    messageDiv.className = `message message-${role}`;
    
    if (role === 'user') {
        messageDiv.innerHTML = `
            <div class="message-content">
                ${escapeHtml(content)}
            </div>
        `;
    } else {
        const confidenceClass = confidence > 0.7 ? 'confidence-high' : confidence > 0.5 ? 'confidence-medium' : 'confidence-low';
        const confidenceText = confidence > 0.7 ? 'High Confidence' : confidence > 0.5 ? 'Medium Confidence' : 'Low Confidence';
        
        let sourcesHtml = '';
        if (sources && sources.length > 0) {
            sourcesHtml = `
                <div class="message-sources">
                    <h4><i class="fas fa-book-medical"></i> Sources (${sources.length}):</h4>
                    ${sources.map((source, idx) => `
                        <div class="source-item">
                            <strong>Source ${idx + 1}:</strong> ${escapeHtml(source.document_name)} 
                            <span style="color: #6c757d;">(Relevance: ${(source.relevance_score * 100).toFixed(1)}%)</span>
                        </div>
                    `).join('')}
                </div>
            `;
        }
        
        messageDiv.innerHTML = `
            <div class="message-meta">
                <span><i class="fas fa-robot"></i> AI Assistant</span>
                ${confidence > 0 ? `<span class="confidence-badge ${confidenceClass}">
                    <i class="fas fa-chart-line"></i> ${confidenceText}
                </span>` : ''}
                ${processingTime > 0 ? `<span><i class="fas fa-clock"></i> ${processingTime}ms</span>` : ''}
            </div>
            <div class="message-content">
                ${formatText(content)}
                ${sourcesHtml}
                ${content.includes('⚕️') ? '' : '<div class="disclaimer"><i class="fas fa-exclamation-triangle"></i> <strong>Disclaimer:</strong> This information is for educational purposes only. Always consult a qualified healthcare professional for medical advice.</div>'}
            </div>
        `;
    }
    
    messagesContainer.appendChild(messageDiv);
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
}

// Quick Question
function askQuestion(question) {
    document.getElementById('queryInput').value = question;
    sendQuery();
}

// File Upload
function initializeFileUpload() {
    const uploadArea = document.getElementById('uploadArea');
    const fileInput = document.getElementById('fileInput');
    
    // Drag and drop
    uploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadArea.style.borderColor = 'var(--primary-color)';
        uploadArea.style.background = '#e8f4ff';
    });
    
    uploadArea.addEventListener('dragleave', () => {
        uploadArea.style.borderColor = 'var(--border-color)';
        uploadArea.style.background = '#f8f9fa';
    });
    
    uploadArea.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadArea.style.borderColor = 'var(--border-color)';
        uploadArea.style.background = '#f8f9fa';
        
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            uploadFiles(files);
        }
    });
    
    // Click to upload
    uploadArea.addEventListener('click', () => {
        fileInput.click();
    });
    
    fileInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) {
            uploadFiles(e.target.files);
        }
    });
}

// Upload Files
async function uploadFiles(files) {
    const uploadProgress = document.getElementById('uploadProgress');
    const uploadFileName = document.getElementById('uploadFileName');
    const uploadPercent = document.getElementById('uploadPercent');
    const uploadStatus = document.getElementById('uploadStatus');
    const progressFill = document.getElementById('progressFill');
    
    uploadProgress.style.display = 'block';
    
    for (let i = 0; i < files.length; i++) {
        const file = files[i];
        uploadFileName.textContent = `Uploading: ${file.name}`;
        uploadPercent.textContent = '0%';
        progressFill.style.width = '0%';
        uploadStatus.textContent = 'Processing document...';
        
        const formData = new FormData();
        formData.append('file', file);
        
        try {
            // Simulate progress
            let progress = 0;
            const progressInterval = setInterval(() => {
                progress += 10;
                if (progress <= 90) {
                    uploadPercent.textContent = `${progress}%`;
                    progressFill.style.width = `${progress}%`;
                }
            }, 200);
            
            const response = await fetch(`${API_BASE}/api/v1/documents/upload`, {
                method: 'POST',
                body: formData
            });
            
            clearInterval(progressInterval);
            
            const data = await response.json();
            
            if (response.ok) {
                uploadPercent.textContent = '100%';
                progressFill.style.width = '100%';
                uploadStatus.innerHTML = `<i class="fas fa-check-circle" style="color: var(--success-color);"></i> ${data.message} (${data.chunks_created} chunks created)`;
                
                // Add to recent uploads
                addRecentUpload(data);
                
                setTimeout(() => {
                    uploadProgress.style.display = 'none';
                }, 3000);
            } else {
                uploadStatus.innerHTML = `<i class="fas fa-times-circle" style="color: var(--danger-color);"></i> Error: ${data.detail || 'Upload failed'}`;
            }
        } catch (error) {
            console.error('Upload error:', error);
            uploadStatus.innerHTML = `<i class="fas fa-times-circle" style="color: var(--danger-color);"></i> Error: Could not connect to server`;
        }
    }
}

// Add Recent Upload
function addRecentUpload(data) {
    const recentList = document.getElementById('recentUploadsList');
    
    const uploadItem = document.createElement('div');
    uploadItem.className = 'document-card';
    uploadItem.innerHTML = `
        <div class="document-icon"><i class="fas fa-file-medical"></i></div>
        <h4>${escapeHtml(data.filename)}</h4>
        <div class="document-meta">
            <div><i class="fas fa-database"></i> ${data.chunks_created} chunks</div>
            <div><i class="fas fa-weight"></i> ${(data.file_size / 1024).toFixed(2)} KB</div>
            <div style="color: var(--success-color);"><i class="fas fa-check-circle"></i> Just now</div>
        </div>
    `;
    
    recentList.insertBefore(uploadItem, recentList.firstChild);
}

// Load Documents
async function loadDocuments() {
    const grid = document.getElementById('documentsGrid');
    grid.innerHTML = '<div class="loading"><i class="fas fa-spinner fa-spin"></i><p>Loading documents...</p></div>';
    
    try {
        const response = await fetch(`${API_BASE}/api/v1/documents`);
        const data = await response.json();
        
        if (data.documents && data.documents.length > 0) {
            grid.innerHTML = data.documents.map(doc => `
                <div class="document-card">
                    <div class="document-icon"><i class="fas fa-file-medical-alt"></i></div>
                    <h4>${escapeHtml(doc.filename)}</h4>
                    <div class="document-meta">
                        <div><i class="fas fa-weight"></i> ${(doc.size / 1024).toFixed(2)} KB</div>
                        <div><i class="fas fa-clock"></i> ${new Date(doc.modified * 1000).toLocaleDateString()}</div>
                    </div>
                </div>
            `).join('');
        } else {
            grid.innerHTML = '<div class="loading"><i class="fas fa-folder-open"></i><p>No documents uploaded yet</p></div>';
        }
    } catch (error) {
        console.error('Error loading documents:', error);
        grid.innerHTML = '<div class="loading"><i class="fas fa-exclamation-circle"></i><p>Error loading documents</p></div>';
    }
}

// Load Statistics
async function loadStatistics() {
    try {
        const response = await fetch(`${API_BASE}/api/v1/stats`);
        const data = await response.json();
        
        document.getElementById('statDocuments').textContent = data.total_documents || 0;
        document.getElementById('statChunks').textContent = data.total_chunks || 0;
        document.getElementById('statPatients').textContent = data.total_patients || 0;
        document.getElementById('statAppointments').textContent = data.scheduled_appointments || 0;
        document.getElementById('statQueries').textContent = queryCount;
    } catch (error) {
        console.error('Error loading statistics:', error);
    }
}

// Check System Health
async function checkSystemHealth() {
    try {
        const response = await fetch(`${API_BASE}/health`);
        const data = await response.json();
        
        const healthItems = document.getElementById('healthItems');
        
        if (data.services) {
            healthItems.innerHTML = Object.entries(data.services).map(([service, status]) => `
                <div class="health-item">
                    <span><i class="fas fa-server"></i> ${service.charAt(0).toUpperCase() + service.slice(1)}</span>
                    <span class="health-status status-${status === 'connected' || status === 'configured' ? 'connected' : 'disconnected'}">
                        <i class="fas fa-${status === 'connected' || status === 'configured' ? 'check-circle' : 'times-circle'}"></i>
                        ${status}
                    </span>
                </div>
            `).join('');
        }
        
        // Update header status
        const statusIndicator = document.getElementById('statusIndicator');
        if (data.status === 'healthy') {
            statusIndicator.innerHTML = '<span class="status-dot"></span><span>System Online</span>';
        } else {
            statusIndicator.innerHTML = '<span class="status-dot" style="background: var(--danger-color);"></span><span>System Offline</span>';
        }
    } catch (error) {
        console.error('Error checking health:', error);
        document.getElementById('statusIndicator').innerHTML = '<span class="status-dot" style="background: var(--danger-color);"></span><span>Connection Error</span>';
    }
}

// Utility Functions
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function formatText(text) {
    // Convert newlines to <br>
    text = text.replace(/\n/g, '<br>');
    
    // Format bold text
    text = text.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
    
    // Format lists
    text = text.replace(/^- (.+)$/gm, '<li>$1</li>');
    text = text.replace(/(<li>.*<\/li>)/s, '<ul>$1</ul>');
    
    return text;
}

// Refresh stats every 30 seconds
setInterval(() => {
    loadStatistics();
}, 30000);

// Check health every minute
setInterval(() => {
    checkSystemHealth();
}, 60000);
