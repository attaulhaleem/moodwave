"""Tests for writing and checking manifests."""

import json

import pytest

from core.features import FeatureConfig
from core.manifest import MANIFEST_FILE, check_manifest, write_manifest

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
