# Quick Start Guide - Medical AI Assistant

## Prerequisites

✅ **Before you begin, ensure you have:**
- Python 3.10 or higher installed
- Docker Desktop installed and running
- OpenAI API key (get from https://platform.openai.com/api-keys)

## Installation (First Time Only)

### Option 1: Automated Setup (Windows)

```bash
quickstart.bat
```

This will:
- Create virtual environment
- Install dependencies
- Copy .env.example to .env
- Prompt you to add your OpenAI API key
- Start Docker services
- Launch the application

### Option 2: Manual Setup

1. **Create virtual environment:**
   ```bash
   python -m venv venv
   venv\Scripts\activate  # Windows
   source venv/bin/activate  # Linux/Mac
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment:**
   ```bash
   copy .env.example .env  # Windows
   cp .env.example .env    # Linux/Mac
   ```
   
   Edit `.env` and add your OpenAI API key:
   ```
   OPENAI_API_KEY=sk-your-actual-key-here
   ```

4. **Start Docker services:**
   ```bash
   docker-compose up -d
   ```
   
   Wait 10 seconds for services to initialize.

5. **Start the application:**
   ```bash
   python run.py
   ```

## Running the System (After Installation)

### Option 1: Quick Start (Windows)

```bash
start_system.bat
```

### Option 2: Manual Start

1. **Activate virtual environment:**
   ```bash
   venv\Scripts\activate  # Windows
   source venv/bin/activate  # Linux/Mac
   ```

2. **Ensure Docker services are running:**
   ```bash
   docker-compose up -d
   ```

3. **Start the application:**
   ```bash
   python run.py
   ```

## Access the System

Once running, access:

- **Web UI:** http://localhost:8000
- **API Documentation:** http://localhost:8000/docs
- **Qdrant Dashboard:** http://localhost:6333/dashboard

## Testing the System

### Quick Verification

```bash
python verify_system.py
```

This will test:
- ✅ Health check
- ✅ Document upload
- ✅ Query processing
- ✅ Patient creation
- ✅ Statistics

### Manual Testing

1. **Upload a document:**
   - Open http://localhost:8000
   - Click "Upload Documents"
   - Upload `sample_medical_doc.txt`
   - Wait for processing to complete

2. **Ask a question:**
   - Go to "Ask Question" tab
   - Type: "What are the symptoms of Type 2 diabetes?"
   - Click Send
   - View the AI response with sources

3. **Create a patient:**
   - Go to "Patients" tab
   - Click "Add New Patient"
   - Fill in the form
   - Save

## Troubleshooting

### Problem: "Connection refused" error

**Solution:**
```bash
# Check if Docker is running
docker ps

# Restart Docker services
docker-compose down
docker-compose up -d
```

Wait 10-15 seconds after starting Docker services.

### Problem: "OpenAI API error"

**Solution:**
- Check your `.env` file has the correct API key
- Verify the key starts with `sk-`
- Check you have API credits at https://platform.openai.com/usage
- Restart the application after fixing

### Problem: "No documents found" in query

**Solution:**
- Upload documents first using the web UI or API
- Check Qdrant dashboard to verify vectors are stored
- Wait a few seconds after upload before querying

### Problem: Port already in use

**Solution:**
```bash
# Kill process on port 8000
netstat -ano | findstr :8000  # Find PID
taskkill /PID <pid> /F        # Kill process

# Or change port in run.py
```

## Stopping the System

1. Press `CTRL+C` in the terminal running the application
2. Stop Docker services:
   ```bash
   docker-compose down
   ```

## Next Steps

- Read `README.md` for full documentation
- Read `ARCHITECTURE.md` for system design
- Check `PROJECT_STATUS.md` for feature status
- Read `SETUP_GUIDE.md` for detailed setup

## Common Commands

```bash
# Start system
start_system.bat          # Windows automated
python run.py             # Manual start

# Test system
python verify_system.py   # Full verification
python test_client.py     # API tests
pytest tests/             # Unit tests

# Docker management
docker-compose up -d      # Start services
docker-compose down       # Stop services
docker-compose ps         # Check status
docker-compose logs       # View logs

# Environment
venv\Scripts\activate     # Activate venv (Windows)
source venv/bin/activate  # Activate venv (Linux/Mac)
pip install -r requirements.txt  # Install/update dependencies
```

## Support

If you encounter issues:

1. Check the logs in the terminal
2. Verify all prerequisites are installed
3. Ensure Docker is running
4. Check `.env` file configuration
5. Try restarting the system
6. Run `python verify_system.py` for diagnostics

## Demo Workflow

For project demonstration:

1. **Start the system:** `start_system.bat`
2. **Upload documents:** Use the web UI to upload medical documents
3. **Ask medical questions:** Demonstrate RAG functionality
4. **Patient management:** Create, search, and view patient records
5. **Schedule appointments:** Show appointment scheduling
6. **View statistics:** Display system metrics

The system is now ready for demonstration! 🎉
