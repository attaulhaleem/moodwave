"""Tests for loading the models in backend/weights/."""

import pytest

from backend.models import WEIGHTS_DIR, find_model_dirs, load_model, load_models

LABELS = ["neutral", "happiness", "sadness"]


# Every real model

MODEL_DIRS = find_model_dirs(WEIGHTS_DIR)


@pytest.mark.parametrize("model_dir", MODEL_DIRS, ids=lambda path: path.name)
def test_every_model_in_weights_follows_the_rules(model_dir):
    load_model(model_dir)  # raises an error explaining what is wrong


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


# load_models


def test_load_models_skips_a_broken_model_and_logs_why(tmp_path, save_model, caplog):
    save_model(tmp_path / "en-good-v1", LABELS, n_outputs=3)
    (tmp_path / "en-broken-v1").mkdir()  # no manifest, no model

    models = load_models(tmp_path)

    assert list(models) == ["en-good-v1"]
    assert "Skipped model en-broken-v1" in caplog.text


def test_load_models_returns_nothing_when_the_folder_is_missing(tmp_path):
    assert load_models(tmp_path / "weights") == {}
