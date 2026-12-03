"""The web API: serves the models in backend/weights/ to the frontend."""

import logging
import os
from contextlib import asynccontextmanager
from pathlib import Path

import uvicorn
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

from backend.models import WEIGHTS_DIR, load_models

# Pages allowed to call the API from a browser: npm run dev and npm run preview.
# CORS_ORIGINS (comma-separated) replaces this list; it doesn't add to it.
DEFAULT_ORIGINS = "http://localhost:5173,http://localhost:4173"


def create_app(weights_dir: Path = WEIGHTS_DIR) -> FastAPI:
    """Build the API. Its models are loaded from weights_dir when it starts."""

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        app.state.models = load_models(weights_dir)  # runs once, before any request
        yield

    app = FastAPI(title="Voice Emotion Recognition", lifespan=lifespan)

    origins = os.environ.get("CORS_ORIGINS", DEFAULT_ORIGINS).split(",")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[origin.strip() for origin in origins],
        allow_methods=["GET", "POST"],
        allow_headers=["*"],
    )

    @app.get("/health")
    def health() -> dict:
        """Answer if the server is running."""
        return {"status": "ok"}

    @app.get("/models")
    def list_models(request: Request) -> list[dict]:
        """Every loaded model's manifest, plus its id, for the frontend's menus."""
        models = request.app.state.models.values()
        return [{"id": model.id, **model.manifest} for model in models]

    return app


app = create_app()


def main() -> None:
    """Start the API at http://localhost:8000."""
    # Show our own log messages (e.g. skipped models) next to the server's.
    logging.basicConfig(level=logging.INFO, format="%(levelname)s:     %(message)s")
    uvicorn.run(app, host="127.0.0.1", port=8000)
