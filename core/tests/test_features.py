"""Tests for the shared audio preprocessing."""

import io

import numpy as np
import pytest
import soundfile
import torch

from core.features import (
    FeatureConfig,
    fix_length,
    input_window,
    load_audio,
    log_mel_spectrogram,
    peak_normalize,
    preprocess,
    trim_silence,
)

SAMPLE_RATE = 16_000


def make_tone(seconds: float, sample_rate: int = SAMPLE_RATE) -> torch.Tensor:
    """A 440 Hz sine wave with a peak of 0.3."""
    time = torch.arange(int(seconds * sample_rate)) / sample_rate
    return 0.3 * torch.sin(2 * torch.pi * 440 * time)


def make_silence(seconds: float) -> torch.Tensor:
    return torch.zeros(int(seconds * SAMPLE_RATE))


def make_wav(audio: np.ndarray, sample_rate: int) -> io.BytesIO:
    """Write audio to a WAV file held in memory."""
    file = io.BytesIO()
    soundfile.write(file, audio, sample_rate, format="WAV")
    file.seek(0)
    return file


# load_audio


def test_load_audio_mixes_stereo_into_mono_and_resamples():
    tone = make_tone(1.0, sample_rate=44_100).numpy()
    stereo = np.stack([tone, tone], axis=1)

    waveform = load_audio(make_wav(stereo, 44_100), SAMPLE_RATE)

    assert waveform.shape == (SAMPLE_RATE,)
    assert waveform.dtype == torch.float32


def test_load_audio_keeps_audio_already_at_the_right_rate():
    tone = make_tone(1.0)

    waveform = load_audio(make_wav(tone.numpy(), SAMPLE_RATE), SAMPLE_RATE)

    assert torch.allclose(waveform, tone, atol=1e-3)  # WAV stores 16-bit values


def test_load_audio_rejects_an_empty_file():
    empty = np.zeros(0, dtype=np.float32)

    with pytest.raises(ValueError):
        load_audio(make_wav(empty, SAMPLE_RATE), SAMPLE_RATE)


# trim_silence


def test_trim_silence_removes_silence_at_both_ends():
    audio = torch.cat([make_silence(0.5), make_tone(1.0), make_silence(0.5)])

    trimmed = trim_silence(audio, top_db=40.0, frame_length=400, hop_length=160)

    # About 1 s of tone remains; whole frames are kept, so up to one frame extra.
    assert SAMPLE_RATE <= len(trimmed) <= SAMPLE_RATE + 2 * 400


def test_trim_silence_keeps_pauses_in_the_middle():
    audio = torch.cat([make_tone(1.0), make_silence(0.5), make_tone(1.0)])

    trimmed = trim_silence(audio, top_db=40.0, frame_length=400, hop_length=160)

    assert len(trimmed) > 2.4 * SAMPLE_RATE


def test_trim_silence_leaves_pure_silence_unchanged():
    silence = make_silence(1.0)

    trimmed = trim_silence(silence, top_db=40.0, frame_length=400, hop_length=160)

    assert torch.equal(trimmed, silence)


# peak_normalize


def test_peak_normalize_scales_the_loudest_sample_to_one():
    normalized = peak_normalize(make_tone(1.0))

    assert normalized.abs().max().item() == pytest.approx(1.0)


def test_peak_normalize_leaves_silence_unchanged():
    assert torch.equal(peak_normalize(make_silence(1.0)), make_silence(1.0))


# fix_length


def test_fix_length_pads_equally_at_both_ends():
    padded = fix_length(torch.ones(4), 8)

    assert padded.tolist() == [0, 0, 1, 1, 1, 1, 0, 0]


def test_fix_length_puts_the_extra_padding_sample_at_the_end():
    padded = fix_length(torch.ones(5), 8)

    assert padded.tolist() == [0, 1, 1, 1, 1, 1, 0, 0]


def test_fix_length_keeps_the_middle_when_cropping():
    cropped = fix_length(torch.arange(8.0), 4)

    assert cropped.tolist() == [2, 3, 4, 5]


# preprocess


@pytest.mark.parametrize("seconds", [0.1, 1.0, 3.0, 5.0])
def test_preprocess_gives_the_model_input_shape_for_any_length(seconds):
    model_input = preprocess(make_tone(seconds), FeatureConfig())

    assert model_input.shape == (1, 1, 64, 301)
    assert torch.isfinite(model_input).all()


def test_preprocess_handles_pure_silence():
    model_input = preprocess(make_silence(1.0), FeatureConfig())

    assert model_input.shape == (1, 1, 64, 301)
    assert torch.isfinite(model_input).all()


def test_preprocess_standardises_with_the_config_mean_and_std():
    tone = make_tone(1.0)

    plain = preprocess(tone, FeatureConfig())
    standardised = preprocess(tone, FeatureConfig(mean=-50.0, std=20.0))

    assert torch.allclose(standardised, (plain + 50) / 20)


# input_window


def test_input_window_is_the_middle_3_s_of_a_long_take_without_its_silence():
    audio = torch.cat([make_silence(1.0), make_tone(5.0), make_silence(1.0)])

    start, end = input_window(audio, FeatureConfig())

    # The tone runs from 1 s to 6 s; its middle 3 s, from 2 s to 5 s.
    assert start == pytest.approx(2.0, abs=0.02)
    assert end - start == pytest.approx(3.0)


def test_input_window_is_all_of_a_short_take_without_its_silence():
    audio = torch.cat([make_silence(0.5), make_tone(1.0), make_silence(0.5)])

    start, end = input_window(audio, FeatureConfig())

    # Whole frames are kept, so the edges can be up to a frame (25 ms) wider.
    assert start == pytest.approx(0.5, abs=0.03)
    assert end == pytest.approx(1.5, abs=0.03)


def test_input_window_is_where_the_model_input_comes_from():
    config = FeatureConfig()
    audio = torch.cat([make_silence(1.0), make_tone(5.0), make_silence(1.0)])

    start, end = input_window(audio, config)
    window = audio[round(start * SAMPLE_RATE) : round(end * SAMPLE_RATE)]

    # The window, normalised as preprocess does, makes exactly the model input.
    expected = log_mel_spectrogram(window / audio.abs().max(), config)
    assert torch.allclose(preprocess(audio, config)[0, 0], expected)
