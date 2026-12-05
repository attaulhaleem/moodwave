"""Tests for the API endpoints and main(), which starts the server."""

import io
import json

import pytest
import soundfile
import torch
import uvicorn
from fastapi.testclient import TestClient

from backend.app import MAX_UPLOAD_BYTES, create_app, main
from core.manifest import MANIFEST_FILE

LABELS = ["neutral", "happiness", "sadness"]


def start_api(weights_dir):
    """Start the API on weights_dir; use it in a with block so models get loaded."""
    return TestClient(create_app(weights_dir))


def make_wav(seconds, sample_rate=16_000):
    """A WAV file like the recorder sends (mono, 16-bit), holding a 440 Hz tone."""
    time = torch.arange(int(seconds * sample_rate)) / sample_rate
    tone = 0.5 * torch.sin(2 * torch.pi * 440 * time)
    buffer = io.BytesIO()
    soundfile.write(buffer, tone.numpy(), sample_rate, format="WAV", subtype="PCM_16")
    return buffer.getvalue()


def post_audio(client, audio, **fields):
    """Send audio to POST /predict, with any extra form fields."""
    files = {"audio": ("clip.wav", audio, "audio/wav")}
    return client.post("/predict", files=files, data=fields)


def test_health_says_ok(tmp_path):
    with start_api(tmp_path) as client:
        response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_models_lists_each_manifest_with_its_id(tmp_path, save_model):
    save_model(tmp_path / "en-test-v1", LABELS, n_outputs=3)

    with start_api(tmp_path) as client:
        models = client.get("/models").json()

    assert len(models) == 1
    assert models[0]["id"] == "en-test-v1"
    assert models[0]["display_name"] == "Test model"
    assert models[0]["labels"] == LABELS


def test_models_leaves_out_a_broken_model(tmp_path, save_model):
    save_model(tmp_path / "en-good-v1", LABELS, n_outputs=3)
    save_model(tmp_path / "en-wrong-outputs-v1", LABELS, n_outputs=5)

    with start_api(tmp_path) as client:
        models = client.get("/models").json()

    assert [model["id"] for model in models] == ["en-good-v1"]


def test_models_keeps_the_folder_name_as_id_when_a_note_is_called_id(
    tmp_path, save_model
):
    save_model(tmp_path / "en-test-v1", LABELS, n_outputs=3, id="something-else")

    with start_api(tmp_path) as client:
        models = client.get("/models").json()

    assert models[0]["id"] == "en-test-v1"


def test_models_fills_in_feature_settings_the_manifest_leaves_out(tmp_path, save_model):
    model_dir = tmp_path / "en-test-v1"
    save_model(model_dir, LABELS, n_outputs=3)
    # A hand-written manifest may list only mean and std; the rest are defaults.
    manifest_file = model_dir / MANIFEST_FILE
    manifest = json.loads(manifest_file.read_text())
    manifest["features"] = {"mean": -50.0, "std": 25.0}
    manifest_file.write_text(json.dumps(manifest))

    with start_api(tmp_path) as client:
        features = client.get("/models").json()[0]["features"]

    assert features["mean"] == -50.0
    assert features["duration_s"] == 3.0  # the default


# CORS: which pages a browser lets call the API


# The frontend's npm run dev and npm run preview addresses.
@pytest.mark.parametrize("origin", ["http://localhost:5173", "http://localhost:4173"])
def test_the_local_frontend_may_call_the_api(tmp_path, origin):
    with start_api(tmp_path) as client:
        response = client.get("/health", headers={"Origin": origin})

    assert response.headers["access-control-allow-origin"] == origin


def test_other_sites_may_not_call_the_api(tmp_path):
    with start_api(tmp_path) as client:
        response = client.get("/health", headers={"Origin": "https://example.com"})

    assert "access-control-allow-origin" not in response.headers


def test_cors_origins_replaces_the_default_sites(tmp_path, monkeypatch):
    monkeypatch.setenv("CORS_ORIGINS", "https://example.com")

    with start_api(tmp_path) as client:
        listed = client.get("/health", headers={"Origin": "https://example.com"})
        default = client.get("/health", headers={"Origin": "http://localhost:5173"})

    assert listed.headers["access-control-allow-origin"] == "https://example.com"
    assert "access-control-allow-origin" not in default.headers


# POST /predict


def test_predict_returns_a_prediction_from_every_model(tmp_path, save_model):
    save_model(tmp_path / "en-a-v1", LABELS, n_outputs=3)
    save_model(tmp_path / "en-b-v1", LABELS, n_outputs=3)

    with start_api(tmp_path) as client:
        response = post_audio(client, make_wav(seconds=2))

    assert response.status_code == 200
    predictions = response.json()
    assert [prediction["id"] for prediction in predictions] == ["en-a-v1", "en-b-v1"]

    prediction = predictions[0]
    probabilities = prediction["probabilities"]
    assert prediction["labels"] == LABELS
    assert sum(probabilities) == pytest.approx(1.0)
    assert prediction["top_label"] == LABELS[probabilities.index(max(probabilities))]
    assert len(prediction["spectrogram"]) == 64  # mel bands
    assert len(prediction["spectrogram"][0]) == 301  # frames in 3 s
    assert prediction["window_s"] == pytest.approx([0.0, 2.0], abs=0.01)  # all 2 s


def test_predict_uses_only_the_chosen_models(tmp_path, save_model):
    save_model(tmp_path / "en-a-v1", LABELS, n_outputs=3)
    save_model(tmp_path / "en-b-v1", LABELS, n_outputs=3)

    with start_api(tmp_path) as client:
        response = post_audio(client, make_wav(seconds=2), model_ids=["en-b-v1"])

    assert [prediction["id"] for prediction in response.json()] == ["en-b-v1"]


def test_predict_by_language_uses_every_model_that_supports_it(tmp_path, save_model):
    save_model(tmp_path / "de-a-v1", LABELS, n_outputs=3, languages=["de"])
    save_model(tmp_path / "de-en-a-v1", LABELS, n_outputs=3, languages=["de", "en"])
    save_model(tmp_path / "en-a-v1", LABELS, n_outputs=3, languages=["en"])

    with start_api(tmp_path) as client:
        response = post_audio(client, make_wav(seconds=2), language="de")

    ids = [prediction["id"] for prediction in response.json()]
    assert ids == ["de-a-v1", "de-en-a-v1"]


def test_predict_rejects_a_language_no_model_supports(tmp_path, save_model):
    save_model(tmp_path / "en-a-v1", LABELS, n_outputs=3, languages=["en"])

    with start_api(tmp_path) as client:
        response = post_audio(client, make_wav(seconds=2), language="zh")

    assert response.status_code == 404
    assert "'zh'" in response.json()["detail"]


def test_predict_rejects_an_unknown_model_id(tmp_path, save_model):
    save_model(tmp_path / "en-a-v1", LABELS, n_outputs=3)

    with start_api(tmp_path) as client:
        response = post_audio(client, make_wav(seconds=2), model_ids=["en-missing-v1"])

    assert response.status_code == 404
    assert "en-missing-v1" in response.json()["detail"]


def test_predict_rejects_model_ids_and_language_together(tmp_path, save_model):
    save_model(tmp_path / "en-a-v1", LABELS, n_outputs=3)

    with start_api(tmp_path) as client:
        response = post_audio(
            client, make_wav(seconds=2), model_ids=["en-a-v1"], language="en"
        )

    assert response.status_code == 422
    assert "not both" in response.json()["detail"]


def test_predict_fails_when_no_models_are_loaded(tmp_path):
    with start_api(tmp_path) as client:
        response = post_audio(client, make_wav(seconds=2))

    assert response.status_code == 503
    assert "No models" in response.json()["detail"]


def test_predict_rejects_a_file_that_is_not_audio(tmp_path, save_model):
    save_model(tmp_path / "en-a-v1", LABELS, n_outputs=3)

    with start_api(tmp_path) as client:
        response = post_audio(client, b"not audio")

    assert response.status_code == 422
    assert "Could not read the audio" in response.json()["detail"]


def test_predict_rejects_audio_longer_than_10_s(tmp_path, save_model):
    save_model(tmp_path / "en-a-v1", LABELS, n_outputs=3)

    with start_api(tmp_path) as client:
        response = post_audio(client, make_wav(seconds=11))

    assert response.status_code == 422
    assert "the limit is 10 s" in response.json()["detail"]


def test_predict_rejects_a_file_that_is_too_large(tmp_path):
    with start_api(tmp_path) as client:
        response = post_audio(client, b"0" * (MAX_UPLOAD_BYTES + 1))

    assert response.status_code == 413


def test_predict_rejects_a_file_that_is_too_large_when_sent_as_a_stream(tmp_path):
    files = {"audio": ("clip.wav", b"0" * (MAX_UPLOAD_BYTES + 1), "audio/wav")}

    with start_api(tmp_path) as client:
        upload = client.build_request("POST", "/predict", files=files)
        # A stream doesn't state its size, so the server can't check it up front.
        response = client.post(
            "/predict",
            content=iter([upload.read()]),
            headers={"Content-Type": upload.headers["Content-Type"]},
        )

    assert "content-length" not in response.request.headers
    assert response.status_code == 413


# main: where the server listens


def record_where_main_listens(monkeypatch):
    """Make main() note its host and port in a list, instead of starting a server."""
    listened_on = []

    def fake_run(app, host, port):
        listened_on.append((host, port))

    monkeypatch.setattr(uvicorn, "run", fake_run)
    return listened_on


def test_main_listens_on_localhost_8000_by_default(monkeypatch):
    monkeypatch.delenv("HOST", raising=False)
    monkeypatch.delenv("PORT", raising=False)
    listened_on = record_where_main_listens(monkeypatch)

    main()

    assert listened_on == [("127.0.0.1", 8000)]


def test_main_listens_where_host_and_port_say(monkeypatch):
    monkeypatch.setenv("HOST", "0.0.0.0")
    monkeypatch.setenv("PORT", "10000")
    listened_on = record_where_main_listens(monkeypatch)

    main()

    assert listened_on == [("0.0.0.0", 10000)]
