"""Tests for loading the models in backend/weights/."""

import pytest
import torch
from torch import nn

from backend.models import (
    MODEL_FILE,
    WEIGHTS_DIR,
    find_model_dirs,
    load_model,
    load_models,
)
from core.features import FeatureConfig, preprocess
from core.manifest import write_manifest

LABELS = ["neutral", "happiness", "sadness"]


class TinyModel(nn.Module):
    """The smallest model that takes a spectrogram and returns n_outputs numbers."""

    def __init__(self, n_outputs: int):
        super().__init__()
        self.linear = nn.Linear(64, n_outputs)

    def forward(self, spectrogram: torch.Tensor) -> torch.Tensor:
        per_band = spectrogram.mean(dim=3).flatten(1)  # [1, 64]: average over time
        return self.linear(per_band)


def save_model(model_dir, labels, n_outputs):
    """Save a model folder the way a training script does."""
    config = FeatureConfig(mean=-50.0, std=25.0)
    example = preprocess(torch.zeros(config.sample_rate), config)
    model = TinyModel(n_outputs).eval()

    model_dir.mkdir(parents=True)
    torch.export.save(torch.export.export(model, (example,)), model_dir / MODEL_FILE)
    write_manifest(
        model_dir,
        display_name="Test model",
        language="en",
        corpora=["ravdess"],
        arch="CNN",
        labels=labels,
        features=config,
    )


# Every real model

MODEL_DIRS = find_model_dirs(WEIGHTS_DIR)


@pytest.mark.parametrize("model_dir", MODEL_DIRS, ids=lambda path: path.name)
def test_every_model_in_weights_follows_the_rules(model_dir):
    load_model(model_dir)  # raises an error explaining what is wrong


# load_model


def test_load_model_reads_a_good_model(tmp_path):
    save_model(tmp_path / "en-test-v1", LABELS, n_outputs=3)

    model = load_model(tmp_path / "en-test-v1")

    assert model.id == "en-test-v1"
    assert model.manifest["labels"] == LABELS
    assert model.config.mean == -50.0


def test_load_model_rejects_a_model_with_the_wrong_number_of_outputs(tmp_path):
    save_model(tmp_path / "en-test-v1", LABELS, n_outputs=5)

    with pytest.raises(ValueError, match="one logit per label"):
        load_model(tmp_path / "en-test-v1")


# load_models


def test_load_models_skips_a_broken_model_and_logs_why(tmp_path, caplog):
    save_model(tmp_path / "en-good-v1", LABELS, n_outputs=3)
    (tmp_path / "en-broken-v1").mkdir()  # no manifest, no model

    models = load_models(tmp_path)

    assert list(models) == ["en-good-v1"]
    assert "Skipped model en-broken-v1" in caplog.text


def test_load_models_returns_nothing_when_the_folder_is_missing(tmp_path):
    assert load_models(tmp_path / "weights") == {}
