"""An untrained placeholder model, for running the API before real models exist.

Run from the repository root: uv run python -m backend.placeholder
"""

import json
from dataclasses import asdict
from pathlib import Path

import torch
from torch import nn

from backend.features import FeatureConfig, preprocess

MODEL_ID = "en-placeholder-cnn-v0"
LABELS = [
    "neutral",
    "calm",
    "happiness",
    "sadness",
    "anger",
    "fear",
    "disgust",
    "surprise",
]


class PlaceholderCNN(nn.Module):
    """A tiny CNN with random weights. Its predictions mean nothing."""

    def __init__(self, n_labels: int):
        super().__init__()
        self.conv = nn.Conv2d(1, 8, kernel_size=3, padding=1)
        self.pool = nn.AdaptiveAvgPool2d(1)  # averages each feature map to one number
        self.classify = nn.Linear(8, n_labels)

    def forward(self, spectrogram: torch.Tensor) -> torch.Tensor:
        x = torch.relu(self.conv(spectrogram))  # [batch, 8, n_mels, frames]
        x = self.pool(x).flatten(1)  # [batch, 8]
        return self.classify(x)  # one raw score (logit) per label


def make_placeholder_model(weights_dir: Path) -> Path:
    """Save the placeholder's model.pt2 and manifest.json. Returns its folder."""
    torch.manual_seed(0)  # the same random weights every time
    model = PlaceholderCNN(len(LABELS)).eval()

    # Rough guesses that keep the model's inputs small; nothing was trained.
    config = FeatureConfig(mean=-50.0, std=25.0)

    # Exporting needs an example input. It has a batch of 2, because torch.export
    # can't make the batch size variable when the example has a batch of 1.
    spectrogram = preprocess(torch.zeros(config.sample_rate), config)
    example = torch.cat([spectrogram, spectrogram])
    any_batch_size = {0: torch.export.Dim("batch_size")}  # dimension 0 may vary
    program = torch.export.export(model, (example,), dynamic_shapes=(any_batch_size,))

    model_dir = weights_dir / MODEL_ID
    model_dir.mkdir(parents=True, exist_ok=True)
    torch.export.save(program, model_dir / "model.pt2")

    manifest = {
        "id": MODEL_ID,
        "language": "en",
        "corpora": [],
        "arch": "cnn",
        "display_name": "Placeholder (untrained)",
        "labels": LABELS,
        "features": asdict(config),
        "metrics": {
            "protocol": "none: untrained placeholder",
            "uar": None,
            "chance_level": 1 / len(LABELS),
            "confusion_matrix": None,
            "deployed_weights": "random weights, seed 0",
        },
        "training": {
            "seed": 0,
            "torch_version": torch.__version__,
            "git_commit": None,
            "authors": [],
        },
    }
    (model_dir / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")

    return model_dir


if __name__ == "__main__":
    model_dir = make_placeholder_model(Path("backend/weights"))
    print(f"Saved {model_dir}")
