# Medical AI Assistant

A GenAI-powered multi-agent system for medical diagnosis support and healthcare research.

## Features (Current Implementation - 50%)

✅ **Core Features:**
- FastAPI backend with async support
- Document processing pipeline (Docling)
- RAG with hybrid search (Qdrant vector DB)
- Multi-agent orchestration (LangGraph)
- Basic input/output guardrails
- Docker containerization

🚧 **Planned Features:**
- Medical image analysis (PyTorch models)
- Voice interface (Eleven Labs)
- Web search fallback agent
- Human-in-the-loop review system
- Full HIPAA compliance

## Tech Stack

- **Backend:** FastAPI, Python 3.10+
- **Orchestration:** LangGraph
- **LLM:** OpenAI GPT-4
- **Vector DB:** Qdrant
- **Document Processing:** Docling
- **Embeddings:** OpenAI text-embedding-3-small
- **Deployment:** Docker, Docker Compose

## Quick Start

### Prerequisites

- Python 3.10+
- Docker & Docker Compose
- OpenAI API key

### Installation

1. Clone the repository:
```bash
git clone <repo-url>
cd medical-ai-assistant
```

2. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up environment variables:
```bash
cp .env.example .env
# Edit .env and add your OpenAI API key
```

5. Start services with Docker:
```bash
docker-compose up -d
```

6. Run the application:
```bash
python -m uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

7. Access the API:
- API: http://localhost:8000
- Docs: http://localhost:8000/docs
- Qdrant Dashboard: http://localhost:6333/dashboard

## API Endpoints

### Health Check
```bash
GET /health
```

### Query (Text)
```bash
POST /api/v1/query/text
{
  "query": "What are the symptoms of pneumonia?",
  "user_id": "user123"
}
```

### Upload Document
```bash
POST /api/v1/documents/upload
Content-Type: multipart/form-data
file: <PDF file>
```

### List Documents
```bash
GET /api/v1/documents
```

## Project Structure

```
medical-ai-assistant/
├── src/
│   ├── main.py                 # FastAPI application
│   ├── config.py               # Configuration
│   ├── agents/
│   │   ├── orchestrator.py     # LangGraph orchestrator
│   │   ├── rag_agent.py        # RAG agent
│   │   └── routing_agent.py    # Routing logic
│   ├── services/
│   │   ├── document_processor.py  # Docling integration
│   │   ├── embeddings.py          # OpenAI embeddings
│   │   └── vector_store.py        # Qdrant operations
│   ├── guardrails/
│   │   ├── input_guard.py      # Input validation
│   │   └── output_guard.py     # Output safety
│   ├── models/
│   │   └── schemas.py          # Pydantic models
│   └── utils/
│       ├── logger.py           # Logging setup
│       └── helpers.py          # Utility functions
├── tests/
│   ├── test_api.py
│   ├── test_rag.py
│   └── test_agents.py
├── data/
│   └── documents/              # Uploaded documents
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
├── .env.example
└── README.md
```

## Usage Examples

### 1. Upload Medical Documents

```python
import requests

files = {'file': open('medical_report.pdf', 'rb')}
response = requests.post('http://localhost:8000/api/v1/documents/upload', files=files)
print(response.json())
```

### 2. Ask Medical Questions

```python
import requests

query_data = {
    "query": "What are the treatment options for Type 2 diabetes?",
    "user_id": "doctor123"
}
response = requests.post('http://localhost:8000/api/v1/query/text', json=query_data)
print(response.json())
```

## Development

### Run tests:
```bash
pytest tests/ -v
```

### Format code:
```bash
black src/
isort src/
```

### Lint:
```bash
flake8 src/
```

## Environment Variables

```env
OPENAI_API_KEY=sk-...
QDRANT_HOST=localhost
QDRANT_PORT=6333
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=medical_ai
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
LOG_LEVEL=INFO
```

## Architecture

```
User Request
    ↓
FastAPI Backend
    ↓
Input Guardrails (validation, PII check)
    ↓
LangGraph Orchestrator
    ↓
Routing Agent (determine query type)
    ↓
RAG Agent
    ├── Document Retrieval (Qdrant hybrid search)
    ├── Reranking
    └── LLM Response Generation (GPT-4)
    ↓
Output Guardrails (safety check, disclaimers)
    ↓
Response to User
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

MIT License

## Disclaimer

This AI assistant provides information for educational purposes only. Always consult a qualified healthcare professional for medical advice, diagnosis, or treatment.
