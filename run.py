"""Simple script to run the application."""

import uvicorn
from src.config import settings

if __name__ == "__main__":
    print(f"Starting {settings.APP_NAME} v{settings.APP_VERSION}")
    print(f"API will be available at: http://localhost:8000")
    print(f"API documentation at: http://localhost:8000/docs")
    print(f"Qdrant dashboard at: http://localhost:6333/dashboard")
    print("\nPress CTRL+C to stop the server\n")
    
    uvicorn.run(
        "src.main:app",
        host="0.0.0.0",
        port=8000,
        reload=False,  # Disabled reload to avoid multiprocessing issues
        log_level=settings.LOG_LEVEL.lower()
    )
