"""
Start the FastAPI server
"""

import os
import sys
import uvicorn
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent))

if __name__ == "__main__":
    host = os.getenv("API_HOST", "0.0.0.0")
    port = int(os.getenv("API_PORT", "8000"))
    reload_flag = os.getenv("API_RELOAD", "true").lower() == "true"

    uvicorn.run(
        "src.api.app:app",
        host=host,
        port=port,
        reload=reload_flag,
        log_level="info"
    )
