# Project File Structure - Organized by Functionality

## 🌐 **WEBSITE / FRONTEND FILES**

### Hospital Homepage
- `static/hospital-home.html` - Amrut Hospital homepage HTML
- `static/hospital-styles.css` - Hospital homepage styling

### AI Assistant Interface  
- `static/index.html` - Medical AI Assistant UI (main interface)
- `static/styles.css` - AI Assistant styling
- `static/script.js` - Main JavaScript (tabs, queries, documents, stats)
- `static/patients.js` - Patient management JavaScript (CRUD, appointments)

**Purpose:** All user-facing interface files for both hospital website and AI assistant

---

## 🤖 **AI / RAG SYSTEM FILES**

### Agent System
- `src/agents/orchestrator.py` - Main orchestrator coordinating all agents (LangGraph)
- `src/agents/rag_agent.py` - RAG agent (retrieval + generation using Gemini 3.7)

### AI Services
- `src/services/embeddings.py` - Google Gemini embeddings service (converts text to vectors)
- `src/services/vector_store.py` - Qdrant vector database operations (store/search vectors)

### Document Processing
- `src/services/document_processor.py` - Docling integration (PDF/DOCX → text → chunks)

### Safety & Validation
- `src/guardrails/input_guard.py` - Input validation, PII detection, harmful content check
- `src/guardrails/output_guard.py` - Output safety, medical disclaimer injection

**Purpose:** All AI-powered features - document analysis, question answering, embeddings, vector search

---

## 🏥 **PATIENT MANAGEMENT SYSTEM FILES**

### Patient Service
- `src/services/patient_service.py` - Patient CRUD operations, in-memory + JSON storage
- `src/models/patient_schemas.py` - Pydantic models for patients, appointments, prescriptions, vital signs

### Data Storage
- `data/patients/patients_data.json` - JSON database storing all patient data

**Purpose:** Complete patient management - create/read/update patients, medical records, appointments, prescriptions

---

## 🔌 **API / BACKEND FILES**

### Main Application
- `src/main.py` - FastAPI app with all API endpoints (20+ routes)
- `run.py` - Application launcher script

### API Models
- `src/models/schemas.py` - Pydantic schemas for API requests/responses (queries, documents, health)

**Purpose:** REST API server handling all HTTP requests from frontend

---

## ⚙️ **CONFIGURATION FILES**

### Environment & Settings
- `.env` - Environment variables (API keys, secrets) **DON'T COMMIT!**
- `.env.example` - Template for .env file
- `src/config.py` - Application configuration loader

### Docker
- `docker-compose.yml` - Docker services (Qdrant, Redis, PostgreSQL)
- `Dockerfile` - Docker image build instructions

### Dependencies
- `requirements.txt` - Python package dependencies

### Git
- `.gitignore` - Files to exclude from Git

**Purpose:** System configuration, environment setup, deployment

---

## 🛠️ **UTILITY / HELPER FILES**

### Utilities
- `src/utils/logger.py` - Logging configuration (console + file logging)
- `src/utils/helpers.py` - Helper functions (ID generation, text chunking)

**Purpose:** Reusable utility functions used across the project

---

## 📂 **DATA STORAGE DIRECTORIES**

### Document Storage
- `data/documents/` - Uploaded medical documents (PDFs, TXT, DOCX)

### Patient Data
- `data/patients/` - Patient JSON database files

**Purpose:** Persistent data storage for uploaded files and patient records

---

## 📚 **DOCUMENTATION FILES** (Guide folder)

### Team Documentation
- `Guide/README.md` - Documentation index
- `Guide/QUICK_START.md` - Quick setup guide (5 minutes)
- `Guide/PROJECT_STATUS.md` - Implementation status (what's done)
- `Guide/HOSPITAL_HOMEPAGE_SETUP.md` - Hospital homepage details
- `Guide/SETUP_INSTRUCTIONS.md` - Detailed setup instructions
- `Guide/FILE_STRUCTURE_BY_FUNCTIONALITY.md` - This file!

### Project Info
- `README.md` - Main project readme (root level)

**Purpose:** Guides for team members to understand and set up the project

---

## 🧪 **TEST FILES**

### Unit Tests
- `tests/test_api.py` - API endpoint tests
- `tests/test_rag.py` - RAG agent tests (if exists)
- `tests/test_agents.py` - Agent orchestration tests (if exists)

**Purpose:** Automated testing of core functionality

---

## 🎨 **KIRO CONFIGURATION** (IDE specific)

- `.kiro/` - Kiro IDE configuration files

**Purpose:** IDE-specific settings (can be ignored by team members)

---

## 📋 **QUICK REFERENCE BY USE CASE**

### "I want to modify the UI"
→ Edit `static/*.html` and `static/*.css`

### "I want to change the AI model or prompts"
→ Edit `src/agents/rag_agent.py`

### "I want to add/modify API endpoints"
→ Edit `src/main.py`

### "I want to change patient management logic"
→ Edit `src/services/patient_service.py`

### "I want to modify document processing"
→ Edit `src/services/document_processor.py`

### "I want to change database/vector storage"
→ Edit `src/services/vector_store.py`

### "I want to add safety checks"
→ Edit `src/guardrails/input_guard.py` or `output_guard.py`

### "I want to change configuration"
→ Edit `.env` or `src/config.py`

---

## 🔍 **FILE COUNT SUMMARY**

**Frontend:** 5 files (HTML, CSS, JS)  
**AI/RAG System:** 7 files (agents, services, guardrails)  
**Patient Management:** 2 files (service + models)  
**API/Backend:** 2 files (main app + schemas)  
**Configuration:** 7 files (env, docker, deps, git)  
**Utilities:** 2 files (logger, helpers)  
**Documentation:** 6 files (guides)  
**Tests:** 3 files (unit tests)

**Total Core Files:** ~34 files (excluding data directories and IDE config)

---

## 💡 **BEFORE REVIEW - CHECK THESE FILES**

### For AI/ML Functionality:
1. `src/agents/rag_agent.py` - RAG logic
2. `src/services/embeddings.py` - Embedding generation
3. `src/services/vector_store.py` - Vector operations

### For API/Backend:
1. `src/main.py` - All endpoints
2. `src/services/patient_service.py` - Patient logic

### For Frontend:
1. `static/index.html` - Main UI
2. `static/script.js` - Main JavaScript
3. `static/patients.js` - Patient management JS

### For Safety/Security:
1. `src/guardrails/input_guard.py` - Input validation
2. `src/guardrails/output_guard.py` - Output safety
3. `.env` - Ensure no secrets exposed

---

## 📊 **CODE REVIEW CHECKLIST BY FUNCTIONALITY**

### Before Demo, Review:

**🤖 AI/RAG System (Core Feature)**
- [ ] `src/agents/rag_agent.py` - Verify model name, prompts, temperature
- [ ] `src/services/embeddings.py` - Check embedding model and dimensions
- [ ] `src/services/vector_store.py` - Verify Qdrant connection and operations
- [ ] `src/services/document_processor.py` - Test document upload flow

**🌐 Frontend/UI (User Experience)**
- [ ] `static/hospital-home.html` - Hospital homepage looks professional
- [ ] `static/index.html` - AI Assistant UI is functional
- [ ] `static/script.js` - All tabs and features work
- [ ] `static/patients.js` - Patient management works correctly

**🏥 Patient Management (Demo Feature)**
- [ ] `src/services/patient_service.py` - CRUD operations work
- [ ] `src/models/patient_schemas.py` - Data validation correct
- [ ] Test: Create patient → Should appear in list
- [ ] Test: Schedule appointment → Should show in appointments

**🔌 API/Backend (Integration)**
- [ ] `src/main.py` - All endpoints return correct responses
- [ ] Test: Health check → Should show services status
- [ ] Test: Stats endpoint → Should show correct counts
- [ ] Error handling works for all endpoints

**⚙️ Configuration (Deployment)**
- [ ] `.env` - API key is set and valid
- [ ] `docker-compose.yml` - All services start correctly
- [ ] `requirements.txt` - All dependencies installed

**🛡️ Safety/Security (Important)**
- [ ] `src/guardrails/input_guard.py` - Blocks harmful input
- [ ] `src/guardrails/output_guard.py` - Adds medical disclaimers
- [ ] No API keys in code (only in .env)
- [ ] .gitignore includes .env

---

## 🎯 **DEMO PREPARATION - FILE CHECKLIST**

### Day Before Demo:

1. **Test Main Flow:**
   - Run `python run.py`
   - Visit hospital homepage
   - Upload a document
   - Ask a medical question
   - Create a patient
   - Schedule appointment

2. **Verify These Files Work:**
   - `static/hospital-home.html` - Homepage loads
   - `static/index.html` - AI Assistant loads
   - `src/agents/rag_agent.py` - Queries return answers
   - `src/services/patient_service.py` - Patients save/load

3. **Check Configuration:**
   - `.env` has valid API key
   - Docker services running (`docker ps`)
   - Qdrant accessible (http://localhost:6333/dashboard)

4. **Prepare Backup:**
   - Have sample medical document ready
   - Know 2-3 good demo questions
   - Have patient data ready to enter

---

## 📝 **QUICK FILE LOCATION GUIDE**

| Need to find... | Go to... |
|----------------|----------|
| Main app entry point | `run.py` |
| All API endpoints | `src/main.py` |
| AI query logic | `src/agents/rag_agent.py` |
| Patient CRUD | `src/services/patient_service.py` |
| Document upload logic | `src/services/document_processor.py` |
| Vector database ops | `src/services/vector_store.py` |
| Frontend HTML | `static/*.html` |
| Frontend JS | `static/*.js` |
| Styling | `static/*.css` |
| Configuration | `.env` and `src/config.py` |
| API models | `src/models/*.py` |
| Logging | `src/utils/logger.py` |
| Helper functions | `src/utils/helpers.py` |

---

**Last Updated:** December 2024  
**Use this guide to quickly locate and review files by functionality before your demo!**
