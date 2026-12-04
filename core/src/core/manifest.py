"""Write and check manifest.json, the file that describes a model to the app."""

import json
import re
from dataclasses import asdict, fields
from pathlib import Path

from core.emotions import EMOTIONS
from core.features import FeatureConfig

MANIFEST_FILE = "manifest.json"
REQUIRED_FIELDS = ("display_name", "languages", "corpora", "arch", "labels", "features")
TRAINING_KINDS = (
    "scratch",
    "transfer",
)  # trained from scratch, or from a pretrained network
SHARES = ("uar", "accuracy", "macro_f1")  # test results from 0 to 1


def write_manifest(
    model_dir: Path,
    *,
    display_name: str,
    languages: list[str],
    corpora: list[str],
    arch: str,
    labels: list[str],
    features: FeatureConfig,
    uar: float | None = None,
    training: str | None = None,
    accuracy: float | None = None,
    macro_f1: float | None = None,
    confusion: list[list[int]] | None = None,
    evaluation: str | None = None,
    test_speakers: int | None = None,
    **extra,
) -> None:
    """Check the model's details and write them to model_dir/manifest.json.

    The test results (uar to test_speakers) are optional; the app shows those given.
    Any extra keyword arguments, such as seed=0, are saved as they are. The app
    ignores them, but they keep useful notes next to the model.
    """
    manifest = {
        "display_name": display_name,
        "languages": languages,
        "corpora": corpora,
        "arch": arch,
        "labels": labels,
        "features": asdict(features),
    }
    results = {
        "uar": uar,
        "training": training,
        "accuracy": accuracy,
        "macro_f1": macro_f1,
        "confusion": confusion,
        "evaluation": evaluation,
        "test_speakers": test_speakers,
    }
    manifest.update(
        {name: value for name, value in results.items() if value is not None}
    )
    manifest.update(extra)

    check_manifest(manifest, model_dir.name)
    model_dir.mkdir(parents=True, exist_ok=True)
    (model_dir / MANIFEST_FILE).write_text(json.dumps(manifest, indent=2) + "\n")


def check_manifest(manifest: dict, folder_name: str) -> None:
    """Raise ValueError if a manifest, or its folder's name, breaks the rules."""
    if not re.fullmatch(r"[a-z0-9-]+", folder_name):
        raise ValueError(
            f"Folder name {folder_name!r}: use lowercase letters, digits and dashes."
        )

    missing = [field for field in REQUIRED_FIELDS if field not in manifest]
    if missing:
        raise ValueError(f"Missing fields: {', '.join(missing)}.")

    languages = manifest["languages"]
    if not isinstance(languages, list) or not languages:
        raise ValueError(f'languages must be a list, e.g. ["en"], not {languages!r}.')

    labels = manifest["labels"]
    if not isinstance(labels, list) or not labels:
        raise ValueError(f'labels must be a list, e.g. ["anger"], not {labels!r}.')
    unknown = [label for label in labels if label not in EMOTIONS]
    if unknown:
        raise ValueError(f"Unknown labels {unknown}. Use only: {', '.join(EMOTIONS)}.")
    if len(set(labels)) != len(labels):
        raise ValueError(f"A label appears more than once: {labels}.")

    features = manifest["features"]
    if (
        not isinstance(features, dict)
        or "mean" not in features
        or "std" not in features
    ):
        raise ValueError(
            "features must be an object with the mean and std of the training data."
        )
    std = features["std"]
    if not isinstance(std, int | float) or std <= 0:  # the input is divided by it
        raise ValueError(f"features std must be a positive number, not {std!r}.")
    settings = [field.name for field in fields(FeatureConfig)]
    unknown_settings = [key for key in features if key not in settings]
    if unknown_settings:
        raise ValueError(f"Unknown settings in features: {unknown_settings}.")
    check_results(manifest)


def check_results(manifest: dict) -> None:
    """Raise ValueError if one of the optional test results is malformed."""
    training = manifest.get("training")
    if training is not None and training not in TRAINING_KINDS:
        raise ValueError(f'training must be "scratch" or "transfer", not {training!r}.')

    for name in SHARES:
        value = manifest.get(name)
        if value is not None and not (
            isinstance(value, int | float) and 0 <= value <= 1
        ):
            raise ValueError(f"{name} must be a number from 0 to 1, not {value!r}.")

    n = len(manifest["labels"])
    confusion = manifest.get("confusion")
    if confusion is not None and not is_confusion_matrix(confusion, n):
        raise ValueError(
            f"confusion must be {n} rows of {n} counts: one row per true label and "
            "one column per predicted label, in the order of labels."
        )

    evaluation = manifest.get("evaluation")
    if evaluation is not None and not (isinstance(evaluation, str) and evaluation):
        raise ValueError(f"evaluation must be text, not {evaluation!r}.")

    speakers = manifest.get("test_speakers")
    if speakers is not None and not (isinstance(speakers, int) and speakers > 0):
        raise ValueError(
            f"test_speakers must be a whole number above 0, not {speakers!r}."
        )


def is_confusion_matrix(confusion: object, n: int) -> bool:
    """True if confusion is n rows of n whole numbers, none below 0."""
    return (
        isinstance(confusion, list)
        and len(confusion) == n
        and all(isinstance(row, list) and len(row) == n for row in confusion)
        and all(
            isinstance(count, int) and count >= 0 for row in confusion for count in row
        )
    )
