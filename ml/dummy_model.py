"""Dummy models: untrained CNNs, so the app can run before real models exist.

Their predictions are random. There are two, with different languages and emotions,
so the parts of the app that compare models can be tried. Each is also a short,
complete example of a model folder for the app: model.pt2 and manifest.json.

With --made-up-results, their manifests also get invented test results, so the
Evaluation page and the trust notes can be tried. They say they are made up.

Run: uv run python ml/dummy_model.py [--made-up-results]
"""

import argparse
import random
from dataclasses import dataclass
from pathlib import Path

import torch
from torch import nn

from core.features import FeatureConfig, preprocess
from core.manifest import write_manifest

# Found from this file's location, so the script works from any folder.
WEIGHTS_DIR = Path(__file__).resolve().parents[1] / "backend" / "weights"

# The pretend test set for made-up results: 8 speakers, 5 clips of each emotion each.
TEST_SPEAKERS = 8
CLIPS_PER_EMOTION = 40


@dataclass(frozen=True)
class Dummy:
    """One dummy model's folder name and details."""

    folder: str
    display_name: str
    languages: list[str]
    labels: list[str]
    seed: int  # each dummy gets its own random weights, so they disagree
    training: str  # pretend, so the app shows both kinds; neither was trained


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
        training="scratch",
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
        training="transfer",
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


def made_up_confusion(n_labels: int, seed: int) -> list[list[int]]:
    """Invented test counts that look like a real model's. Row: emotion spoken; column: said.

    Between 35 % and 75 % of each emotion's clips are right; the rest go to other
    emotions at random.
    """
    rng = random.Random(seed)  # the same counts every time
    confusion = []
    for spoken in range(n_labels):
        row = [0] * n_labels
        right = round(CLIPS_PER_EMOTION * rng.uniform(0.35, 0.75))
        row[spoken] = right
        others = [label for label in range(n_labels) if label != spoken]
        for said in rng.choices(others, k=CLIPS_PER_EMOTION - right):
            row[said] += 1
        confusion.append(row)
    return confusion


def scores(confusion: list[list[int]]) -> dict[str, float]:
    """UAR, accuracy and macro-F1, worked out from a confusion matrix."""
    n = len(confusion)
    right = [confusion[i][i] for i in range(n)]
    spoken = [sum(row) for row in confusion]  # clips of each emotion
    said = [
        sum(row[i] for row in confusion) for i in range(n)
    ]  # answers of each emotion
    recalls = [r / s for r, s in zip(right, spoken)]
    precisions = [r / s if s else 0.0 for r, s in zip(right, said)]
    f1s = [2 * p * r / (p + r) if p + r else 0.0 for p, r in zip(precisions, recalls)]
    return {
        "uar": round(sum(recalls) / n, 3),
        "accuracy": round(sum(right) / sum(spoken), 3),
        "macro_f1": round(sum(f1s) / n, 3),
    }


def made_up_results(dummy: Dummy) -> dict:
    """Test results for the manifest, invented and labelled so."""
    confusion = made_up_confusion(len(dummy.labels), dummy.seed)
    return {
        "confusion": confusion,
        "evaluation": "Made-up results, for trying the app: this model is untrained.",
        "test_speakers": TEST_SPEAKERS,
        **scores(confusion),
    }


def save_dummy(dummy: Dummy, with_results: bool) -> Path:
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
        training=dummy.training,
        **(made_up_results(dummy) if with_results else {}),
    )
    return model_dir


def main() -> None:
    parser = argparse.ArgumentParser(description="Make the dummy models.")
    parser.add_argument(
        "--made-up-results",
        action="store_true",
        help="add invented test results, to try the Evaluation page",
    )
    args = parser.parse_args()
    for dummy in DUMMIES:
        print(f"Saved {save_dummy(dummy, args.made_up_results)}")


if __name__ == "__main__":
    main()
