"""A dummy model: an untrained CNN, so the app can run before real models exist.

Its predictions are random. It is also the shortest complete example of a model
folder for the app: model.pt2 and manifest.json.

Run: uv run python ml/dummy_model.py
"""

from pathlib import Path

import torch
from torch import nn

from core.features import FeatureConfig, preprocess
from core.manifest import write_manifest

# Found from this file's location, so the script works from any folder.
REPO_DIR = Path(__file__).resolve().parents[1]
MODEL_DIR = REPO_DIR / "backend" / "weights" / "en-dummy-model-v0"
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


def main() -> None:
    torch.manual_seed(0)  # the same random weights every time
    model = DummyCNN(len(LABELS)).eval()

    # Rough guesses that keep the model's inputs small; nothing was trained.
    config = FeatureConfig(mean=-50.0, std=25.0)

    # Export the model using an example input shaped like preprocess output.
    example = preprocess(torch.zeros(config.sample_rate), config)  # [1, 1, 64, 301]
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    torch.export.save(torch.export.export(model, (example,)), MODEL_DIR / "model.pt2")

    write_manifest(
        MODEL_DIR,
        display_name="Dummy model (untrained, random predictions)",
        languages=["en"],
        corpora=[],
        arch="CNN",
        labels=LABELS,
        features=config,
        training="scratch",  # untrained, so it has no test results to report
    )

    print(f"Saved {MODEL_DIR}")


if __name__ == "__main__":
    main()
