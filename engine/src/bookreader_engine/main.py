"""Expose a health check for the Flutter client."""

import uvicorn
from fastapi import FastAPI

from .config import Settings


def create_app(settings: Settings | None = None) -> FastAPI:
    """Create the service with the selected engine settings."""
    config = settings if settings is not None else Settings.from_env()
    app = FastAPI(title="Personal Book Reader Engine")

    @app.get("/health")
    def health() -> dict[str, str]:
        """Report that the service is responding and show its configured mode."""
        return {"status": "ok", "mode": config.mode}

    return app


def run() -> None:
    """Start the server using the configured host and port."""
    config = Settings.from_env()
    uvicorn.run(create_app(config), host=config.host, port=config.port)
