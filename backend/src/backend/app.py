"""The web API: serves the models in backend/weights/ to the frontend."""

import io
import logging
import os
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated

import soundfile
import torch
import uvicorn
from fastapi import FastAPI, Form, HTTPException, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from backend.models import WEIGHTS_DIR, Model, load_models, predict
from core.features import load_audio

# Pages allowed to call the API from a browser: npm run dev and npm run preview.
# CORS_ORIGINS (comma-separated) replaces this list; it doesn't add to it.
DEFAULT_ORIGINS = "http://localhost:5173,http://localhost:4173"

MAX_DURATION_S = 10  # the longest recording the frontend sends
MAX_UPLOAD_BYTES = 5_000_000  # 10 s of 48 kHz stereo 32-bit audio is under 4 MB


class Prediction(BaseModel):
    """One model's answer. Listed here so the API docs page shows its fields."""

    id: str  # the model's id, as in GET /models
    labels: list[str]
    probabilities: list[float]  # one per label, in the same order; they sum to 1
    top_label: str
    spectrogram: list[list[float]]  # the model's input: [n_mels][frames]


def choose_models(
    models: dict[str, Model], model_ids: list[str] | None, language: str | None
) -> list[Model]:
    """Pick the models for a prediction: by id, by language, or all of them."""
    # weights/ is empty, wasn't downloaded, or every model in it failed to load.
    if not models:
        raise HTTPException(503, "No models are loaded.")

    if model_ids and language:
        raise HTTPException(422, "Give model_ids or language, not both.")

    if model_ids:
        unknown = [model_id for model_id in model_ids if model_id not in models]
        if unknown:
            raise HTTPException(404, f"Unknown model ids: {', '.join(unknown)}.")
        return [models[model_id] for model_id in model_ids]

    if language:
        chosen = [
            model
            for model in models.values()
            if language in model.manifest["languages"]
        ]
        if not chosen:
            raise HTTPException(404, f"No model supports the language {language!r}.")
        return chosen

    return list(models.values())


def read_audio(data: bytes, sample_rate: int) -> torch.Tensor:
    """Decode an uploaded audio file at sample_rate, checking it can be used."""
    try:
        duration_s = soundfile.info(io.BytesIO(data)).duration  # from the header
    except RuntimeError as error:  # not audio
        raise HTTPException(422, "Could not read the audio file.") from error

    # Checked before decoding: a small compressed file can hold hours of audio.
    if duration_s > MAX_DURATION_S:
        message = f"The audio is {duration_s:.1f} s; the limit is {MAX_DURATION_S} s."
        raise HTTPException(422, message)

    try:
        return load_audio(io.BytesIO(data), sample_rate)
    except (RuntimeError, ValueError) as error:  # unreadable, or no samples
        raise HTTPException(422, "Could not read the audio file.") from error


def create_app(weights_dir: Path = WEIGHTS_DIR) -> FastAPI:
    """Build the API. Its models are loaded from weights_dir when it starts."""

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        app.state.models = load_models(weights_dir)  # runs once, before any request
        yield

    app = FastAPI(title="Voice Emotion Recognition", lifespan=lifespan)

    # Added before CORS, so CORS wraps it and the browser can read its 413.
    @app.middleware("http")
    async def limit_upload_size(request: Request, call_next):
        """Refuse a too-large upload from its Content-Length, before receiving it."""
        length = request.headers.get("content-length", "")
        if length.isdigit() and int(length) > MAX_UPLOAD_BYTES:
            return JSONResponse({"detail": "The audio file is too large."}, 413)
        return await call_next(request)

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
        # id comes last, so a note called "id" in a manifest can't replace it.
        return [{**model.manifest, "id": model.id} for model in models]

    @app.post("/predict")
    def predict_emotion(
        request: Request,
        audio: UploadFile,
        model_ids: Annotated[list[str] | None, Form()] = None,
        language: Annotated[str | None, Form()] = None,
    ) -> list[Prediction]:
        """Predict the emotion in a recording with each chosen model."""
        models = choose_models(request.app.state.models, model_ids, language)

        # Uploads sent without a Content-Length are only checked here.
        if audio.size > MAX_UPLOAD_BYTES:
            raise HTTPException(413, "The audio file is too large.")
        # Never saved: held in memory, or in a temp file deleted after the request.
        data = audio.file.read()

        # Each model gets the audio at its own sample rate, decoded once per rate.
        waveforms = {}
        predictions = []
        for model in models:
            rate = model.config.sample_rate
            if rate not in waveforms:
                waveforms[rate] = read_audio(data, rate)
            predictions.append(predict(model, waveforms[rate]))
        return predictions

    return app


app = create_app()


def main() -> None:
    """Start the API at http://localhost:8000."""
    # Show our own log messages (e.g. skipped models) next to the server's.
    logging.basicConfig(level=logging.INFO, format="%(levelname)s:     %(message)s")
    uvicorn.run(app, host="127.0.0.1", port=8000)
