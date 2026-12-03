"""Test helpers shared by the backend tests. pytest finds this file by its name."""

import pytest
import torch
from torch import nn

from backend.models import MODEL_FILE
from core.features import FeatureConfig, preprocess
from core.manifest import write_manifest


class TinyModel(nn.Module):
    """The smallest model that takes a spectrogram and returns n_outputs numbers."""

    def __init__(self, n_outputs: int):
        super().__init__()
        self.linear = nn.Linear(64, n_outputs)

    def forward(self, spectrogram: torch.Tensor) -> torch.Tensor:
        per_band = spectrogram.mean(dim=3).flatten(1)  # [1, 64]: average over time
        return self.linear(per_band)


def _save_model(model_dir, labels, n_outputs, languages=("en",), **notes):
    """Save a model folder the way a training script does, with any extra notes."""
    config = FeatureConfig(mean=-50.0, std=25.0)
    example = preprocess(torch.zeros(config.sample_rate), config)
    model = TinyModel(n_outputs).eval()

    model_dir.mkdir(parents=True)
    torch.export.save(torch.export.export(model, (example,)), model_dir / MODEL_FILE)
    write_manifest(
        model_dir,
        display_name="Test model",
        languages=list(languages),
        corpora=["ravdess"],
        arch="CNN",
        labels=labels,
        features=config,
        **notes,
    )


@pytest.fixture
def save_model():
    """Give a test the save_model(model_dir, labels, n_outputs, ...) function."""
    return _save_model
