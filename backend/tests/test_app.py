"""Tests for the API endpoints."""

import pytest
from fastapi.testclient import TestClient

from backend.app import create_app

LABELS = ["neutral", "happiness", "sadness"]


def start_api(weights_dir):
    """Start the API on weights_dir; use it in a with block so models get loaded."""
    return TestClient(create_app(weights_dir))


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
