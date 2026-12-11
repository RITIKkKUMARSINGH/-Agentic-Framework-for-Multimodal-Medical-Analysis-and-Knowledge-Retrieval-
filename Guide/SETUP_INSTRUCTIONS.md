# Complete Setup Instructions
## Medical AI Assistant - Step-by-Step Guide

---

## System Requirements

✅ **Your System:**
- Windows Operating System
- Python 3.11.5 (Anaconda) - ✅ Installed
- Docker Desktop - ✅ Installed and Running
- Git (for version control) - Check with `git --version`

---

## IMPORTANT: Python Environment

Your system has **two Python installations**:

1. **System Python 3.9.0** - Located at `C:\Users\Dell\AppData\Local\Programs\Python\Python39\`
   - ⚠️ Too old (project requires 3.10+)
   - ❌ Do not use this

2. **Anaconda Python 3.11.5** - Located at `C:\Users\Dell\anaconda3\`
   - ✅ Correct version
   - ✅ Use this for the project

---

## Setup Process

### Step 1: Install Dependencies in Anaconda

Open **Anaconda Prompt** (not regular Command Prompt) and run:

```bash
# Navigate to project directory
cd "C:\Users\Dell\Desktop\Major 3"

# Install all dependencies
pip install -r requirements.txt
```

This will install:
- FastAPI, Uvicorn (web framework)
- LangChain, LangGraph (AI agents)
- OpenAI (LLM and embeddings)
- Qdrant client (vector database)
- Docling (document processing)
- And all other dependencies (~50 packages)

**Expected time:** 5-10 minutes

### Step 2: Configure Environment Variables

```bash
# Copy the example .env file
copy .env.example .env

# Edit .env file
notepad .env
```

**In the .env file, update:**

```env
OPENAI_API_KEY=sk-your-actual-openai-api-key-here
```

Get your API key from: https://platform.openai.com/api-keys

**Important:**
- Remove the example key
- Paste your actual key
- Save the file
- Close Notepad

### Step 3: Verify Docker Services

Open Command Prompt or PowerShell:

```bash
# Check Docker is running
docker --version
docker ps

# Start the project services
cd "C:\Users\Dell\Desktop\Major 3"
docker-compose up -d
```

**You should see:**
- ✅ medical-ai-qdrant (running)
- ✅ medical-ai-redis (running)
- ✅ medical-ai-postgres (running)

```bash
# Verify services
docker-compose ps
```

All services should show "Up" status.

### Step 4: Start the Application

**Option 1: Using Anaconda Prompt (Recommended)**

```bash
# Navigate to project
cd "C:\Users\Dell\Desktop\Major 3"

# Start application
python run.py
```

**Option 2: Using Modified Batch Script**

Create a new file called `start_with_anaconda.bat`:

```batch
@echo off
echo ============================================
echo Medical AI Assistant - System Startup
echo ============================================
echo.

REM Use Anaconda Python
set PYTHON=C:\Users\Dell\anaconda3\python.exe

REM Check if .env exists
if not exist ".env" (
    echo [ERROR] .env file not found!
    echo Please copy .env.example to .env and configure your OpenAI API key.
    pause
    exit /b 1
)

REM Check Docker services
echo [1/2] Checking Docker services...
docker ps | findstr "medical-ai-qdrant" >nul
if errorlevel 1 (
    echo Starting Docker services...
    docker-compose up -d
    echo Waiting for services...
    timeout /t 10 /nobreak >nul
)

REM Start application
echo [2/2] Starting Medical AI Assistant...
echo.
echo ============================================
echo   Web UI:  http://localhost:8000
echo   API Docs: http://localhost:8000/docs
echo   Qdrant:  http://localhost:6333/dashboard
echo ============================================
echo.
echo Press CTRL+C to stop
echo.

%PYTHON% run.py
```

Then run:
```bash
start_with_anaconda.bat
```

### Step 5: Verify System

Open a **new** Anaconda Prompt:

```bash
cd "C:\Users\Dell\Desktop\Major 3"
python verify_system.py
```

This will test:
- ✅ Health check
- ✅ Document upload
- ✅ Query processing
- ✅ Patient creation
- ✅ Statistics

---

## Access the System

Once running, open your browser:

1. **Main Interface:** http://localhost:8000
2. **API Documentation:** http://localhost:8000/docs
3. **Qdrant Dashboard:** http://localhost:6333/dashboard

---

## First-Time Usage

### Upload Sample Document

1. Open http://localhost:8000
2. Click "Upload Documents" tab
3. Click "Choose Files" or drag-drop
4. Select `sample_medical_doc.txt`
5. Wait for processing (10-20 seconds)
6. You should see "Document processed successfully"

### Ask a Question

1. Click "Ask Question" tab
2. Type: "What are the symptoms of Type 2 diabetes?"
3. Click Send
4. Wait for response (2-5 seconds)
5. You should see an AI-generated answer with sources

### Create a Patient

1. Click "Patients" tab
2. Click "Add New Patient"
3. Fill in:
   - First Name: John
   - Last Name: Doe
   - Date of Birth: 1990-01-01
   - Gender: Male
   - Phone: +1234567890
4. Click "Save Patient"
5. Patient should appear in the list

---

## Troubleshooting

### Problem: "ModuleNotFoundError"

**Solution:**
```bash
# In Anaconda Prompt
cd "C:\Users\Dell\Desktop\Major 3"
pip install -r requirements.txt
```

### Problem: "Cannot connect to Docker"

**Solution:**
1. Open Docker Desktop
2. Wait for it to fully start (green icon)
3. Run: `docker-compose up -d`
4. Wait 10 seconds
5. Try again

### Problem: "OpenAI API Error"

**Solution:**
1. Check your `.env` file has the correct API key
2. Verify key starts with `sk-`
3. Test key at: https://platform.openai.com/api-keys
4. Restart the application

### Problem: "Port 8000 already in use"

**Solution:**
```bash
# Find and kill process on port 8000
netstat -ano | findstr :8000
# Note the PID (last number)
taskkill /PID <pid> /F
```

Or change the port in `run.py`:
```python
uvicorn.run("src.main:app", host="0.0.0.0", port=8001, ...)
```

### Problem: "No documents found" when querying

**Solution:**
1. Upload documents first
2. Wait 10-15 seconds after upload
3. Check Qdrant dashboard: http://localhost:6333/dashboard
4. Verify collection "medical_documents" has points
5. Try query again

---

## Running Tests

### Unit Tests

```bash
# In Anaconda Prompt
cd "C:\Users\Dell\Desktop\Major 3"
pytest tests/ -v
```

### System Verification

```bash
python verify_system.py
```

### Manual API Testing

```bash
python test_client.py
```

---

## Stopping the System

1. Press `CTRL+C` in the terminal running the application
2. Stop Docker services:
   ```bash
   docker-compose down
   ```

---

## Project Structure

```
Medical AI Assistant/
├── src/                    # Source code
│   ├── main.py            # FastAPI application
│   ├── config.py          # Configuration
│   ├── agents/            # AI agents
│   ├── services/          # Business logic
│   ├── models/            # Data models
│   ├── guardrails/        # Safety checks
│   └── utils/             # Utilities
├── static/                # Web UI
├── tests/                 # Test suite
├── data/                  # Data storage
│   ├── documents/         # Uploaded documents
│   └── patients/          # Patient data
├── run.py                 # Application entry point
├── verify_system.py       # System verification
├── requirements.txt       # Dependencies
├── docker-compose.yml     # Docker services
├── .env                   # Environment config (secret)
└── *.md                   # Documentation
```

---

## Common Commands Reference

```bash
# Start system (Anaconda Prompt)
cd "C:\Users\Dell\Desktop\Major 3"
python run.py

# Verify system
python verify_system.py

# Run tests
pytest tests/ -v

# Docker management
docker-compose up -d      # Start services
docker-compose down       # Stop services
docker-compose ps         # Check status
docker-compose logs       # View logs

# Install/update dependencies
pip install -r requirements.txt
pip install --upgrade pip
```

---

## For Demonstration

### Before Demo:
1. Start Docker Desktop
2. Open Anaconda Prompt
3. Navigate to project directory
4. Run: `python run.py`
5. Wait for "Application startup complete"
6. Open browser to http://localhost:8000

### During Demo:
1. Show web interface
2. Upload sample document
3. Ask medical questions
4. Show RAG with sources
5. Create patient record
6. Schedule appointment
7. Show statistics
8. Show API documentation (/docs)

### After Demo:
1. Press CTRL+C
2. Run: `docker-compose down`

---

## Getting Help

If you're stuck:

1. **Read error messages carefully** - They usually tell you what's wrong
2. **Check logs** - Look at terminal output
3. **Verify services** - Run `docker-compose ps`
4. **Run diagnostics** - `python verify_system.py`
5. **Check documentation** - Read README.md and other .md files

---

## Success Criteria

You'll know everything is working when:

✅ `python run.py` starts without errors  
✅ Browser opens http://localhost:8000 successfully  
✅ You can upload a document  
✅ You can ask questions and get answers with sources  
✅ You can create patient records  
✅ `python verify_system.py` shows all tests passing  

---

## Next Steps

Once the system is running:

1. Read `README.md` for full documentation
2. Read `ARCHITECTURE.md` to understand the system design
3. Read `PROJECT_STATUS.md` for feature list
4. Explore the code in `src/` directory
5. Try different medical questions
6. Upload your own documents
7. Experiment with the patient management features

**Good luck with your project demonstration!** 🎉
