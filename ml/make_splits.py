"""Make the speaker splits in ml/splits/: one CSV per corpus, used by every model.

The rules are in docs/pipeline.md (section 2). The files are committed, so everyone tests
on the same speakers; running this again writes the same files.

- CREMA-D has 91 speakers, so it gets a fixed split by speaker: 64 train, 9 val, 18 test.
  Each part is spread over both sexes and the whole age range.
- RAVDESS has 24 speakers, so it gets 6 cross-validation folds of 4 actors: 2 female and
  2 male in each.

Run: uv run python ml/make_splits.py
"""

import csv
import random

from corpora import SPLITS_DIR, speaker_ages, speaker_sexes

SEED = 0  # the same splits every time

# CREMA-D: how many speakers of each sex go to test and val; the rest train.
CREMAD_TEST = {"female": 9, "male": 9}
CREMAD_VAL = {"female": 4, "male": 5}

RAVDESS_FOLDS = 6


def spread_pick(speakers: list[str], n: int, rng: random.Random) -> list[str]:
    """Pick n speakers evenly spaced along the list, starting at a random offset.

    With the list sorted by age, the picked speakers cover the whole age range.
    """
    step = len(speakers) / n
    offset = rng.uniform(0, step)
    return [speakers[int(offset + i * step)] for i in range(n)]


def cremad_split() -> dict[str, str]:
    """Train, val or test for each CREMA-D speaker."""
    rng = random.Random(SEED)
    sexes = speaker_sexes("cremad")
    ages = speaker_ages()
    split = {}
    for sex in ("female", "male"):
        # Sorted by age, then id, so the picks follow the age range.
        left = sorted(
            (speaker for speaker in sexes if sexes[speaker] == sex),
            key=lambda speaker: (ages[speaker], speaker),
        )
        for part, counts in (("test", CREMAD_TEST), ("val", CREMAD_VAL)):
            for speaker in spread_pick(left, counts[sex], rng):
                split[speaker] = part
            left = [speaker for speaker in left if speaker not in split]
        for speaker in left:
            split[speaker] = "train"
    return split


def ravdess_split() -> dict[str, str]:
    """The cross-validation fold ("1" to "6") of each RAVDESS actor."""
    rng = random.Random(SEED)
    sexes = speaker_sexes("ravdess")
    split = {}
    for sex in ("female", "male"):
        actors = sorted(actor for actor in sexes if sexes[actor] == sex)
        rng.shuffle(actors)
        per_fold = len(actors) // RAVDESS_FOLDS  # 2 of each sex per fold
        for i, actor in enumerate(actors):
            split[actor] = str(i // per_fold + 1)
    return split


def write_split(corpus: str, split: dict[str, str]) -> None:
    """Write ml/splits/<corpus>.csv: one row per speaker, sorted by speaker id."""
    sexes = speaker_sexes(corpus)
    SPLITS_DIR.mkdir(exist_ok=True)
    with open(SPLITS_DIR / f"{corpus}.csv", "w", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["speaker", "sex", "split"])
        for speaker in sorted(split):
            writer.writerow([speaker, sexes[speaker], split[speaker]])


def main() -> None:
    for corpus, split in (("cremad", cremad_split()), ("ravdess", ravdess_split())):
        write_split(corpus, split)
        print(f"Wrote {SPLITS_DIR / corpus}.csv: {len(split)} speakers")


if __name__ == "__main__":
    main()
