"""The English corpora: where each clip is, who speaks in it and which emotion it shows.

Download each corpus into data/<id>/ (see CONTRIBUTING.md), keeping its own layout:

- data/cremad/: the AudioWAV folder and VideoDemographics.csv from
  https://github.com/CheyneyComputerScience/CREMA-D (Open Database License)
- data/ravdess/: the Actor_01 to Actor_24 folders of Audio_Speech_Actors_01-24.zip from
  https://zenodo.org/records/1188976 (CC BY-NC-SA 4.0)

Emotions are mapped onto the labels in core.emotions.
"""

import csv
from dataclasses import dataclass
from pathlib import Path

# Found from this file's location, so the scripts work from any folder.
DATA_DIR = Path(__file__).resolve().parents[1] / "data"
SPLITS_DIR = Path(__file__).resolve().parent / "splits"

# CREMA-D file names: actor, sentence, emotion, level, e.g. 1001_DFA_ANG_XX.wav.
CREMAD_EMOTIONS = {
    "NEU": "neutral",
    "HAP": "happiness",
    "SAD": "sadness",
    "ANG": "anger",
    "FEA": "fear",
    "DIS": "disgust",
}

# RAVDESS file names are seven numbers: modality, vocal channel, emotion, intensity,
# statement, repetition, actor, e.g. 03-01-05-01-02-01-12.wav (audio only, speech).
RAVDESS_EMOTIONS = {
    "01": "neutral",
    "02": "calm",
    "03": "happiness",
    "04": "sadness",
    "05": "anger",
    "06": "fear",
    "07": "disgust",
    "08": "surprise",
}

# Clips left out, found by reading every file and comparing their checksums.
SKIPPED = {
    "1076_MTI_SAD_XX",  # silent: every sample is 0
    # Three pairs of identical files, each under two emotions: neither label is safe.
    "1006_TIE_HAP_XX",
    "1006_TIE_NEU_XX",
    "1013_WSI_DIS_XX",
    "1013_WSI_SAD_XX",
    "1017_IWW_ANG_XX",
    "1017_IWW_FEA_XX",
    "03-01-03-01-02-02-07",  # identical to 03-01-03-01-02-01-07
}


@dataclass(frozen=True)
class Clip:
    """One recording and what we know about it."""

    path: Path
    corpus: str  # corpus id, e.g. "cremad"
    speaker: str  # speaker id as in the corpus's file names, e.g. "1001" or "12"
    label: str  # emotion, one of core.emotions.EMOTIONS


def cremad_clips(data_dir: Path = DATA_DIR) -> list[Clip]:
    """Every CREMA-D clip but the SKIPPED ones, sorted by file name."""
    clips = []
    for path in sorted((data_dir / "cremad" / "AudioWAV").glob("*.wav")):
        if path.stem in SKIPPED:
            continue
        actor, _sentence, emotion, _level = path.stem.split("_")
        clips.append(Clip(path, "cremad", actor, CREMAD_EMOTIONS[emotion]))
    return clips


def ravdess_clips(data_dir: Path = DATA_DIR) -> list[Clip]:
    """Every RAVDESS speech clip (audio only) but the SKIPPED ones, by file name."""
    clips = []
    for path in sorted((data_dir / "ravdess").glob("Actor_*/*.wav")):
        if path.stem in SKIPPED:
            continue
        modality, channel, emotion, _, _, _, actor = path.stem.split("-")
        if modality == "03" and channel == "01":  # audio only, speech (not song)
            clips.append(Clip(path, "ravdess", actor, RAVDESS_EMOTIONS[emotion]))
    return clips


def corpus_clips(corpus: str, data_dir: Path = DATA_DIR) -> list[Clip]:
    """Every clip of one corpus, by its id."""
    readers = {"cremad": cremad_clips, "ravdess": ravdess_clips}
    return readers[corpus](data_dir)


def speaker_sexes(corpus: str, data_dir: Path = DATA_DIR) -> dict[str, str]:
    """Each speaker's sex ("female" or "male"), by speaker id."""
    if corpus == "cremad":
        with open(data_dir / "cremad" / "VideoDemographics.csv", newline="") as file:
            return {row["ActorID"]: row["Sex"].lower() for row in csv.DictReader(file)}
    if corpus == "ravdess":
        # RAVDESS actors with odd numbers are male, even numbers female.
        return {
            f"{actor:02d}": "male" if actor % 2 else "female" for actor in range(1, 25)
        }
    raise ValueError(f"Unknown corpus {corpus!r}.")


def speaker_ages(data_dir: Path = DATA_DIR) -> dict[str, int]:
    """Each CREMA-D speaker's age, by speaker id. RAVDESS doesn't give ages."""
    with open(data_dir / "cremad" / "VideoDemographics.csv", newline="") as file:
        return {row["ActorID"]: int(row["Age"]) for row in csv.DictReader(file)}


def read_split(corpus: str, splits_dir: Path = SPLITS_DIR) -> dict[str, str]:
    """The split of each speaker, from ml/splits/<corpus>.csv, by speaker id.

    The split is "train", "val" or "test"; for a corpus with fewer than 30 speakers it is
    the number of the speaker's cross-validation fold instead, e.g. "1".
    """
    with open(splits_dir / f"{corpus}.csv", newline="") as file:
        return {row["speaker"]: row["split"] for row in csv.DictReader(file)}
