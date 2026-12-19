"""Check the CREMA-D and RAVDESS speaker splits against the rules in docs/pipeline.md."""

import csv
from collections import Counter
from pathlib import Path

import pytest

SPLITS_DIR = Path(__file__).resolve().parents[1] / "splits"
# One row per speaker; split files of other corpora may use other columns.
SPLIT_FILES = [SPLITS_DIR / "cremad.csv", SPLITS_DIR / "ravdess.csv"]
FIXED_PARTS = {"train", "val", "test"}


def read_rows(path: Path) -> list[dict[str, str]]:
    with open(path, newline="") as file:
        return list(csv.DictReader(file))


@pytest.mark.parametrize("path", SPLIT_FILES, ids=[path.stem for path in SPLIT_FILES])
def test_every_split_file_follows_the_rules(path):
    rows = read_rows(path)
    speakers = [row["speaker"] for row in rows]
    # A speaker on two rows could end up in two splits.
    assert len(speakers) == len(set(speakers)), "a speaker is listed more than once"

    parts = {row["split"] for row in rows}
    if len(rows) >= 30:  # a fixed train/val/test split by speaker
        assert parts == FIXED_PARTS
    else:  # leave-speakers-out cross-validation: folds numbered from 1
        folds = sorted(int(part) for part in parts)
        assert folds == list(range(1, len(folds) + 1))
        assert len(folds) >= 2


def test_cremad_split_has_64_train_9_val_and_18_test_speakers():
    rows = read_rows(SPLITS_DIR / "cremad.csv")
    assert Counter(row["split"] for row in rows) == {"train": 64, "val": 9, "test": 18}
    test_sexes = Counter(row["sex"] for row in rows if row["split"] == "test")
    assert test_sexes == {"female": 9, "male": 9}


def test_ravdess_folds_have_2_female_and_2_male_actors_each():
    rows = read_rows(SPLITS_DIR / "ravdess.csv")
    folds = Counter((row["split"], row["sex"]) for row in rows)
    assert folds == {
        (str(fold), sex): 2 for fold in range(1, 7) for sex in ("female", "male")
    }
