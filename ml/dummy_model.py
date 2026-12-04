"""Dummy models: untrained CNNs, so the app can run before real models exist.

Their predictions are random. There are two, with different languages and emotions,
so the parts of the app that compare models can be tried. Each is also a short,
complete example of a model folder for the app: model.pt2 and manifest.json.

Run: uv run python ml/dummy_model.py
"""

from dataclasses import dataclass
from pathlib import Path

import torch
from torch import nn

from core.features import FeatureConfig, preprocess
from core.manifest import write_manifest

# Found from this file's location, so the script works from any folder.
WEIGHTS_DIR = Path(__file__).resolve().parents[1] / "backend" / "weights"


@dataclass(frozen=True)
class Dummy:
    """One dummy model's folder name and details."""

    folder: str
    display_name: str
    languages: list[str]
    labels: list[str]
    seed: int  # each dummy gets its own random weights, so they disagree


DUMMIES = [
    Dummy(
        folder="en-dummy-model-v0",
        display_name="Dummy (English, untrained)",
        languages=["en"],
        labels=[
            "neutral",
            "calm",
            "happiness",
            "sadness",
            "anger",
            "fear",
            "disgust",
            "surprise",
        ],
        seed=0,
    ),
    # A second language, and an emotion the first dummy doesn't know (boredom).
    Dummy(
        folder="de-en-dummy-model-v0",
        display_name="Dummy (German + English, untrained)",
        languages=["de", "en"],
        labels=[
            "neutral",
            "happiness",
            "sadness",
            "anger",
            "fear",
            "disgust",
            "boredom",
        ],
        seed=1,
    ),
]


class DummyCNN(nn.Module):
    """A tiny CNN with random weights."""

    def __init__(self, n_labels: int):
        super().__init__()
        self.conv = nn.Conv2d(1, 8, kernel_size=3, padding=1)
        self.pool = nn.AdaptiveAvgPool2d(1)  # averages each feature map to one number
        self.classify = nn.Linear(8, n_labels)

    def forward(self, spectrogram: torch.Tensor) -> torch.Tensor:
        x = torch.relu(self.conv(spectrogram))  # [batch, 8, n_mels, frames]
        x = self.pool(x).flatten(1)  # [batch, 8]
        return self.classify(x)  # one raw score (logit) per label


def save_dummy(dummy: Dummy) -> Path:
    """Make one dummy model's folder in backend/weights/ and return its path."""
    torch.manual_seed(dummy.seed)  # the same random weights every time
    model = DummyCNN(len(dummy.labels)).eval()

    # Rough guesses that keep the model's inputs small; nothing was trained.
    config = FeatureConfig(mean=-50.0, std=25.0)

    # Export the model using an example input shaped like preprocess output.
    example = preprocess(torch.zeros(config.sample_rate), config)  # [1, 1, 64, 301]
    model_dir = WEIGHTS_DIR / dummy.folder
    model_dir.mkdir(parents=True, exist_ok=True)
    torch.export.save(torch.export.export(model, (example,)), model_dir / "model.pt2")

    write_manifest(
        model_dir,
        display_name=dummy.display_name,
        languages=dummy.languages,
        corpora=[],
        arch="CNN",
        labels=dummy.labels,
        features=config,
        training="scratch",  # untrained, so it has no test results to report
    )
    return model_dir


def main() -> None:
    for dummy in DUMMIES:
        print(f"Saved {save_dummy(dummy)}")


if __name__ == "__main__":
    main()
