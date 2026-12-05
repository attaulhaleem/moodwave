"""Shared audio preprocessing for training, evaluation and the API."""

from dataclasses import dataclass
from functools import cache
from pathlib import Path
from typing import BinaryIO

import soundfile
import torch
import torchaudio


@dataclass(frozen=True)
class FeatureConfig:
    """Preprocessing settings. Each model keeps the settings it was trained with."""

    sample_rate: int = 16_000  # Hz; all audio is resampled to this rate
    duration_s: float = 3.0  # seconds; every clip is cropped or padded to this

    # The spectrogram is made from short overlapping slices of audio, called frames.
    win_length: int = 400  # frame length: 400 samples = 25 ms
    hop_length: int = 160  # frames start every 160 samples (10 ms): 301 frames in 3 s
    n_fft: int = 400  # FFT size: splits each frame into 201 frequency bins, 40 Hz apart
    n_mels: int = 64  # mel frequency bands: the height of the spectrogram
    trim_top_db: float = 40.0  # dB below the loudest part that counts as silence
    mean: float = 0.0  # log-mel mean of the training data, for standardising
    std: float = 1.0  # log-mel standard deviation of the training data


def load_audio(source: str | Path | BinaryIO, sample_rate: int) -> torch.Tensor:
    """Read an audio file (a path or an open file) as mono audio at sample_rate."""
    audio, original_rate = soundfile.read(source, dtype="float32")
    waveform = torch.from_numpy(audio)

    if waveform.ndim == 2:
        waveform = waveform.mean(dim=1)  # mix stereo (or more channels) into mono

    if len(waveform) == 0:
        raise ValueError("The audio file contains no samples.")

    if original_rate != sample_rate:
        waveform = torchaudio.functional.resample(waveform, original_rate, sample_rate)

    return waveform


def trim_silence(
    waveform: torch.Tensor, top_db: float, frame_length: int, hop_length: int
) -> torch.Tensor:
    """Remove quiet audio from the start and end. Pauses in the middle are kept."""
    start, end = loud_span(waveform, top_db, frame_length, hop_length)
    return waveform[start:end]


def loud_span(
    waveform: torch.Tensor, top_db: float, frame_length: int, hop_length: int
) -> tuple[int, int]:
    """The first and last sample, plus one, that trim_silence keeps."""
    if len(waveform) < frame_length:
        return 0, len(waveform)  # too short to measure

    # Loudness of each short frame, as root mean square (RMS).
    frames = waveform.unfold(0, frame_length, hop_length)  # one row per frame
    loudness = torch.sqrt(torch.mean(frames**2, dim=1)).tolist()

    # A frame is loud if it is within top_db decibels of the loudest frame.
    # dB = 20 * log10(ratio) => ratio = 10 ** (dB / 20)
    threshold = max(loudness) * 10 ** (-top_db / 20)
    loud_frames = [i for i, rms in enumerate(loudness) if rms > threshold]
    if not loud_frames:
        return 0, len(waveform)  # the whole clip is silent

    start = loud_frames[0] * hop_length
    end = loud_frames[-1] * hop_length + frame_length
    return start, end


def peak_normalize(waveform: torch.Tensor) -> torch.Tensor:
    """Scale the audio so its loudest sample is 1.0, whatever the recording volume."""
    if len(waveform) == 0:
        return waveform

    peak = waveform.abs().max()
    if peak == 0:
        return waveform  # silence can't be scaled

    return waveform / peak


def fix_length(waveform: torch.Tensor, n_samples: int) -> torch.Tensor:
    """Crop or pad the audio to exactly n_samples, keeping it centred."""
    length = len(waveform)

    if length > n_samples:
        start, end = middle_span(length, n_samples)
        return waveform[start:end]

    if length < n_samples:
        # Add silence equally at both ends.
        missing = n_samples - length
        pad_left = missing // 2
        pad_right = missing - pad_left
        return torch.cat([torch.zeros(pad_left), waveform, torch.zeros(pad_right)])

    return waveform


def middle_span(length: int, n_samples: int) -> tuple[int, int]:
    """The first and last sample, plus one, of the middle n_samples of length samples.

    All of them if there are no more than n_samples.
    """
    if length <= n_samples:
        return 0, length
    start = (length - n_samples) // 2
    return start, start + n_samples


@cache  # built once per config, not once per clip
def mel_transform(config: FeatureConfig) -> torchaudio.transforms.MelSpectrogram:
    """The transform that turns audio into a mel spectrogram of power values."""
    return torchaudio.transforms.MelSpectrogram(
        sample_rate=config.sample_rate,
        n_fft=config.n_fft,
        win_length=config.win_length,
        hop_length=config.hop_length,
        n_mels=config.n_mels,
    )


def log_mel_spectrogram(waveform: torch.Tensor, config: FeatureConfig) -> torch.Tensor:
    """Turn audio into a log-mel spectrogram in dB, shape [n_mels, frames]."""
    power = mel_transform(config)(waveform)

    # Convert power to dB. The floor turns silence into -100 dB instead of -infinity.
    return 10 * torch.log10(torch.clamp(power, min=1e-10))


def preprocess(waveform: torch.Tensor, config: FeatureConfig) -> torch.Tensor:
    """Turn audio from load_audio into model input, shape [1, 1, n_mels, frames]."""
    waveform = trim_silence(
        waveform,
        top_db=config.trim_top_db,
        frame_length=config.win_length,
        hop_length=config.hop_length,
    )
    waveform = peak_normalize(waveform)
    waveform = fix_length(waveform, round(config.sample_rate * config.duration_s))

    spectrogram = log_mel_spectrogram(waveform, config)
    spectrogram = (spectrogram - config.mean) / config.std  # standardise

    n_mels, n_frames = spectrogram.shape
    return spectrogram.reshape(1, 1, n_mels, n_frames)  # a batch of 1, with 1 channel


def input_window(waveform: torch.Tensor, config: FeatureConfig) -> tuple[float, float]:
    """Where preprocess takes the model input from in the audio: (start, end) in seconds.

    It is the audio left once silence is trimmed, cropped to its middle duration_s. A
    shorter clip is padded with silence instead, so its window is shorter.
    """
    start, end = loud_span(
        waveform,
        top_db=config.trim_top_db,
        frame_length=config.win_length,
        hop_length=config.hop_length,
    )
    n_samples = round(config.sample_rate * config.duration_s)
    crop_start, crop_end = middle_span(end - start, n_samples)
    return (
        (start + crop_start) / config.sample_rate,
        (start + crop_end) / config.sample_rate,
    )
