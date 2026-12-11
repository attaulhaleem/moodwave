"""Make the SEMOUR+ split file: every clip with its speaker, gender, emotion and fold.

SEMOUR+ has only 24 Urdu speakers, so models are tested by cross-validation: each
fold's 4 speakers are tested once, by a model trained without them.

Run: uv run python ml/semourplus_split.py [--data-dir data/semourplus]
"""

import argparse
import csv
from pathlib import Path

# Found from this file's location, so the script works from any folder.
ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DATA_DIR = ROOT / "data" / "semourplus"
SPLIT_FILE = ROOT / "ml" / "splits" / "semourplus.csv"

N_FOLDS = 6  # 4 speakers per fold

SPEAKERS = list(range(1, 25))  # folders Actor_1 to Actor_24
WOMEN = set(range(5, 14))  # actors 5 to 13; the other 15 are men

# SEMOUR+ emotion folders, and the project's name for each emotion.
EMOTION_FOLDERS = {
    "Anger": "anger",
    "Boredom": "boredom",
    "Disgust": "disgust",
    "Fearful": "fear",
    "Happiness": "happiness",
    "Neutral": "neutral",
    "Sadness": "sadness",
    "Surprise": "surprise",
}


def fold_of(speaker: int) -> int:
    """The speaker's fold: speakers 1, 7, 13 and 19 are in fold 1, and so on."""
    # The women (5-13) and the experienced actors (1-8) have consecutive numbers,
    # so dealing the speakers out in turn puts 1 or 2 of each in every fold.
    return (speaker - 1) % N_FOLDS + 1


def find_clips(data_dir: Path) -> list[dict]:
    """One row per clip, with its path relative to data_dir."""
    rows = []
    for speaker in SPEAKERS:
        for folder, emotion in EMOTION_FOLDERS.items():
            clip_dir = data_dir / f"Actor_{speaker}" / folder
            clips = sorted(clip_dir.glob("*.wav"))
            if not clips:
                raise SystemExit(f"No WAV files in {clip_dir}.")
            for clip in clips:
                rows.append(
                    {
                        "path": clip.relative_to(data_dir).as_posix(),
                        "speaker": speaker,
                        "gender": "female" if speaker in WOMEN else "male",
                        "emotion": emotion,
                        "fold": fold_of(speaker),
                    }
                )
    return rows


def print_summary(rows: list[dict]) -> None:
    """Show each fold's speakers and clip count, to check the split is balanced."""
    for fold in range(1, N_FOLDS + 1):
        fold_rows = [row for row in rows if row["fold"] == fold]
        speakers = sorted({row["speaker"] for row in fold_rows})
        women = [s for s in speakers if s in WOMEN]
        n_clips = len(fold_rows)
        print(f"Fold {fold}: speakers {speakers}, women {women}, {n_clips} clips")


def main() -> None:
    parser = argparse.ArgumentParser(description="Make the SEMOUR+ split file.")
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=DEFAULT_DATA_DIR,
        help="the folder holding Actor_1 to Actor_24",
    )
    args = parser.parse_args()
    if not args.data_dir.is_dir():
        raise SystemExit(f"{args.data_dir} not found. Download SEMOUR+ first.")

    rows = find_clips(args.data_dir)
    SPLIT_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(SPLIT_FILE, "w", newline="", encoding="utf-8") as file:
        columns = ["path", "speaker", "gender", "emotion", "fold"]
        writer = csv.DictWriter(file, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)

    print(f"Wrote {SPLIT_FILE.relative_to(ROOT)}: {len(rows)} clips")
    print_summary(rows)


if __name__ == "__main__":
    main()
