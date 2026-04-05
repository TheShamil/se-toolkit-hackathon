"""Run the nutrition backend server."""

import uvicorn

from nutrition_backend.settings import settings

if __name__ == "__main__":
    uvicorn.run(
        "nutrition_backend.main:app",
        host=settings.address,
        port=settings.port,
        reload=settings.reload,
    )
