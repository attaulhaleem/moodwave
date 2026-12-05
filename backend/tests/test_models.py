"""Tests for loading the models in backend/weights/."""

import json

import pytest

from backend.models import WEIGHTS_DIR, find_model_dirs, load_model, load_models
from core.manifest import MANIFEST_FILE, check_manifest

LABELS = ["neutral", "happiness", "sadness"]


# Every real model

MODEL_DIRS = find_model_dirs(WEIGHTS_DIR)


@pytest.mark.parametrize("model_dir", MODEL_DIRS, ids=lambda path: path.name)
def test_every_model_in_weights_follows_the_rules(model_dir):
    # Strict here, though the server would only leave out a malformed test result.
    manifest = json.loads((model_dir / MANIFEST_FILE).read_text())
    check_manifest(manifest, model_dir.name)  # raises an error explaining what is wrong
    load_model(model_dir)


# load_model


def test_load_model_reads_a_good_model(tmp_path, save_model):
    save_model(tmp_path / "en-test-v1", LABELS, n_outputs=3)

    model = load_model(tmp_path / "en-test-v1")

    assert model.id == "en-test-v1"
    assert model.manifest["labels"] == LABELS
    assert model.config.mean == -50.0


def test_load_model_rejects_a_model_with_the_wrong_number_of_outputs(
    tmp_path, save_model
):
    save_model(tmp_path / "en-test-v1", LABELS, n_outputs=5)

    with pytest.raises(ValueError, match="one logit per label"):
        load_model(tmp_path / "en-test-v1")


def test_load_model_leaves_out_a_malformed_test_result_and_logs_why(
    tmp_path, save_model, caplog
):
    model_dir = tmp_path / "en-test-v1"
    save_model(model_dir, LABELS, n_outputs=3, uar=0.6)
    manifest_file = model_dir / MANIFEST_FILE
    manifest = json.loads(manifest_file.read_text())
    manifest["training"] = "Adam, 50 epochs"  # a note from before training was checked
    manifest["accuracy"] = None
    manifest_file.write_text(json.dumps(manifest))

    model = load_model(model_dir)

    assert model.manifest["uar"] == 0.6
    assert "training" not in model.manifest
    assert "accuracy" not in model.manifest
    assert "Model en-test-v1: left out training." in caplog.text


# load_models


def test_load_models_skips_a_broken_model_and_logs_why(tmp_path, save_model, caplog):
    save_model(tmp_path / "en-good-v1", LABELS, n_outputs=3)
    (tmp_path / "en-broken-v1").mkdir()  # no manifest, no model

    models = load_models(tmp_path)

    assert list(models) == ["en-good-v1"]
    assert "Skipped model en-broken-v1" in caplog.text


def test_load_models_returns_nothing_when_the_folder_is_missing(tmp_path):
    assert load_models(tmp_path / "weights") == {}
