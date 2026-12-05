"""Tests for writing and checking manifests."""

import json

import pytest

from core.features import FeatureConfig
from core.manifest import (
    MANIFEST_FILE,
    check_manifest,
    result_problems,
    write_manifest,
)

DETAILS = {
    "display_name": "Test model",
    "languages": ["en"],
    "corpora": ["ravdess"],
    "arch": "CNN",
    "labels": ["neutral", "happiness", "sadness"],
    "features": FeatureConfig(mean=-50.0, std=25.0),
}


def read_manifest(model_dir):
    return json.loads((model_dir / MANIFEST_FILE).read_text())


# write_manifest


def test_write_manifest_saves_the_details_and_extra_notes(tmp_path):
    model_dir = tmp_path / "en-ravdess-cnn-v1"

    write_manifest(model_dir, **DETAILS, uar=0.61, seed=0)

    manifest = read_manifest(model_dir)
    assert manifest["labels"] == ["neutral", "happiness", "sadness"]
    assert manifest["features"]["mean"] == -50.0
    assert manifest["uar"] == 0.61
    assert manifest["seed"] == 0


def test_write_manifest_leaves_out_uar_when_not_given(tmp_path):
    model_dir = tmp_path / "en-ravdess-cnn-v1"

    write_manifest(model_dir, **DETAILS)

    assert "uar" not in read_manifest(model_dir)


def test_write_manifest_rejects_unknown_labels(tmp_path):
    details = {**DETAILS, "labels": ["neutral", "happy"]}

    with pytest.raises(ValueError, match="Unknown labels"):
        write_manifest(tmp_path / "en-ravdess-cnn-v1", **details)


def test_write_manifest_rejects_a_folder_name_with_capitals(tmp_path):
    with pytest.raises(ValueError, match="Folder name"):
        write_manifest(tmp_path / "My-Model", **DETAILS)


# check_manifest


def test_check_manifest_accepts_a_hand_written_manifest():
    manifest = {**DETAILS, "features": {"mean": -50.0, "std": 25.0}, "notes": "any"}

    check_manifest(manifest, "en-test-v1")  # no error


def test_check_manifest_rejects_a_missing_field():
    manifest = {"display_name": "Test", "languages": ["en"]}

    with pytest.raises(ValueError, match="Missing fields: corpora, arch"):
        check_manifest(manifest, "en-test-v1")


def test_check_manifest_needs_languages_as_a_list():
    manifest = {**DETAILS, "languages": "en", "features": {"mean": -50.0, "std": 25.0}}

    with pytest.raises(ValueError, match="languages must be a list"):
        check_manifest(manifest, "en-test-v1")


def test_check_manifest_needs_at_least_one_label():
    manifest = {**DETAILS, "labels": [], "features": {"mean": -50.0, "std": 25.0}}

    with pytest.raises(ValueError, match="labels must be a list"):
        check_manifest(manifest, "en-test-v1")


def test_check_manifest_needs_features_as_an_object():
    manifest = {**DETAILS, "features": [-50.0, 25.0]}

    with pytest.raises(ValueError, match="features must be an object"):
        check_manifest(manifest, "en-test-v1")


def test_check_manifest_needs_a_positive_std():
    manifest = {**DETAILS, "features": {"mean": -50.0, "std": 0}}

    with pytest.raises(ValueError, match="positive number"):
        check_manifest(manifest, "en-test-v1")


def test_check_manifest_needs_the_mean_and_std():
    manifest = {**DETAILS, "features": {"mean": -50.0}}

    with pytest.raises(ValueError, match="mean and std"):
        check_manifest(manifest, "en-test-v1")


def test_check_manifest_rejects_a_misspelled_setting():
    features = {"mean": -50.0, "std": 25.0, "sample_rte": 8000}
    manifest = {**DETAILS, "features": features}

    with pytest.raises(ValueError, match="sample_rte"):
        check_manifest(manifest, "en-test-v1")


# Optional test results

MANIFEST = {**DETAILS, "features": {"mean": -50.0, "std": 25.0}}
CONFUSION = [[8, 1, 1], [2, 6, 2], [0, 3, 7]]  # 3 labels: rows true, columns predicted


def test_write_manifest_saves_the_test_results(tmp_path):
    model_dir = tmp_path / "en-ravdess-cnn-v1"

    write_manifest(
        model_dir,
        **DETAILS,
        training="transfer",
        accuracy=0.7,
        macro_f1=0.68,
        confusion=CONFUSION,
        evaluation="Leave-two-speakers-out.",
        test_speakers=4,
    )

    manifest = read_manifest(model_dir)
    assert manifest["training"] == "transfer"
    assert manifest["confusion"] == CONFUSION
    assert manifest["test_speakers"] == 4


def test_check_manifest_accepts_full_test_results():
    manifest = {**MANIFEST, "uar": 0.7, "training": "scratch", "confusion": CONFUSION}

    check_manifest(manifest, "en-test-v1")  # no error


def test_check_manifest_needs_a_known_training():
    with pytest.raises(ValueError, match="training must be"):
        check_manifest({**MANIFEST, "training": "fine-tuned"}, "en-test-v1")


def test_check_manifest_needs_shares_from_0_to_1():
    with pytest.raises(ValueError, match="uar must be a number from 0 to 1"):
        check_manifest({**MANIFEST, "uar": 61}, "en-test-v1")


def test_check_manifest_needs_one_confusion_row_and_column_per_label():
    confusion = [[8, 1], [2, 6]]

    with pytest.raises(ValueError, match="confusion must be 3 rows of 3 counts"):
        check_manifest({**MANIFEST, "confusion": confusion}, "en-test-v1")


def test_check_manifest_needs_whole_confusion_counts():
    confusion = [[8, 1, 1], [2, 6, 2], [0, 3, -1]]

    with pytest.raises(ValueError, match="confusion must be"):
        check_manifest({**MANIFEST, "confusion": confusion}, "en-test-v1")


def test_check_manifest_needs_at_least_one_test_speaker():
    with pytest.raises(ValueError, match="test_speakers must be"):
        check_manifest({**MANIFEST, "test_speakers": 0}, "en-test-v1")


def test_check_manifest_rejects_a_test_result_given_as_null():
    with pytest.raises(ValueError, match="uar must be a number from 0 to 1, not None"):
        check_manifest({**MANIFEST, "uar": None}, "en-test-v1")


@pytest.mark.parametrize(
    "result",
    [
        {"uar": True},
        {"test_speakers": True},
        {"confusion": [[True, False, False], [0, 1, 0], [0, 0, 1]]},
    ],
)
def test_check_manifest_rejects_true_and_false_as_numbers(result):
    with pytest.raises(ValueError, match="must be"):
        check_manifest({**MANIFEST, **result}, "en-test-v1")


def test_result_problems_names_each_malformed_result():
    manifest = {**MANIFEST, "uar": 0.7, "training": "Adam", "test_speakers": 0}

    assert list(result_problems(manifest)) == ["training", "test_speakers"]
