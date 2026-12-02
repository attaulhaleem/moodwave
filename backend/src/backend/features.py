"""Shared audio preprocessing for training, evaluation and the API."""

from dataclasses import dataclass
from pathlib import Path
from typing import BinaryIO

import soundfile as sf
import torch
import torchaudio.functional as AF


@dataclass(frozen=True)
class FeatureConfig:
    """Preprocessing parameters for one model.

    The defaults are the standard settings shared by all models. Each trained
    model keeps a copy of the values it was trained with, and inference rebuilds
    the config from that copy, so audio is always prepared the same way the
    model saw it in training. Frozen: values cannot change once created.
    """

    # Sample rate in Hz (samples per second) that all audio is resampled to.
    # 16 kHz captures frequencies up to 8 kHz, which covers the cues of speech.
    sample_rate: int = 16_000

    # Length in seconds that every clip is cropped or padded to, so all model
    # inputs have the same shape. 3 s at 16 kHz is 48,000 samples.
    duration_s: float = 3.0

    # FFT size in samples for each spectrogram frame. It sets the frequency
    # resolution: n_fft // 2 + 1 = 201 frequency bins, 16,000 / 400 = 40 Hz apart.
    n_fft: int = 400

    # Length in samples of the slice of audio analysed for each frame.
    # 400 samples at 16 kHz is 25 ms, short enough that speech is roughly
    # steady inside it. Must not be larger than n_fft.
    win_length: int = 400

    # Step in samples between the starts of consecutive frames. 160 samples is
    # 10 ms. Frames are centred on samples 0, 160, ..., 48,000, so a 3 s clip
    # gives 301 frames: the width of the spectrogram.
    hop_length: int = 160

    # Number of mel bands the 201 frequency bins are grouped into: the height of
    # the spectrogram. The mel scale follows human hearing, with narrow bands at
    # low pitches and wider bands at high pitches.
    n_mels: int = 64

    # Silence threshold for trimming, in decibels. Audio at the start and end
    # that is more than this many dB quieter than the loudest part is cut off.
    trim_top_db: float = 40.0

    # Mean and standard deviation of the log-mel values (in dB) over the training
    # speakers. Each spectrogram is standardised as (x - mean) / std so the model
    # sees values centred on 0 with a spread of about 1. The defaults (0 and 1)
    # leave values unchanged; the training script computes the real ones.
    mean: float = 0.0
    std: float = 1.0


def load_audio(
    source: str | Path | BinaryIO, sample_rate: int = 16_000
) -> torch.Tensor:
    """Read an audio file as a mono waveform at `sample_rate`.

    `source` is a file path, or a file-like object such as an upload held in
    memory. Returns a float32 tensor of shape [samples].
    """
    data, sr = sf.read(source, dtype="float32", always_2d=True)  # [frames, channels]
    waveform = torch.from_numpy(data).mean(dim=1)  # average the channels into mono
    if sr != sample_rate:
        waveform = AF.resample(waveform, orig_freq=sr, new_freq=sample_rate)
    return waveform
