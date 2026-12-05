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
    check_details(manifest, folder_name)
    problems = result_problems(manifest)
    if problems:
        raise ValueError(" ".join(problems.values()))


def check_details(manifest: dict, folder_name: str) -> None:
    """Raise ValueError if the folder's name or a required field breaks the rules."""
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


def result_problems(manifest: dict) -> dict[str, str]:
    """What is wrong with each malformed optional test result, by field name.

    A result given as null counts as malformed: leave it out instead.
    """
    problems = {}

    if "training" in manifest and manifest["training"] not in TRAINING_KINDS:
        problems["training"] = (
            f'training must be "scratch" or "transfer", not {manifest["training"]!r}.'
        )

    for name in SHARES:
        if name in manifest:
            value = manifest[name]
            if not (is_number(value) and 0 <= value <= 1):
                problems[name] = f"{name} must be a number from 0 to 1, not {value!r}."

    n = len(manifest["labels"])
    if "confusion" in manifest and not is_confusion_matrix(manifest["confusion"], n):
        problems["confusion"] = (
            f"confusion must be {n} rows of {n} counts: one row per true label and "
            "one column per predicted label, in the order of labels."
        )

    if "evaluation" in manifest:
        evaluation = manifest["evaluation"]
        if not (isinstance(evaluation, str) and evaluation):
            problems["evaluation"] = f"evaluation must be text, not {evaluation!r}."

    if "test_speakers" in manifest:
        speakers = manifest["test_speakers"]
        if not (is_whole_number(speakers) and speakers > 0):
            problems["test_speakers"] = (
                f"test_speakers must be a whole number above 0, not {speakers!r}."
            )

    return problems


def is_number(value: object) -> bool:
    """True for an int or a float, but not for True or False, which Python counts as ints."""
    return isinstance(value, int | float) and not isinstance(value, bool)


def is_whole_number(value: object) -> bool:
    """True for an int, but not for True or False."""
    return isinstance(value, int) and not isinstance(value, bool)


def is_confusion_matrix(confusion: object, n: int) -> bool:
    """True if confusion is n rows of n whole numbers, none below 0."""
    return (
        isinstance(confusion, list)
        and len(confusion) == n
        and all(isinstance(row, list) and len(row) == n for row in confusion)
        and all(
            is_whole_number(count) and count >= 0 for row in confusion for count in row
        )
    )
