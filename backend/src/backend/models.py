"""Load the models in backend/weights/: one folder per model, with model.pt2 and manifest.json."""

import json
import logging
from dataclasses import dataclass
from pathlib import Path

import torch

from core.features import FeatureConfig, input_window, preprocess
from core.manifest import MANIFEST_FILE, check_details, result_problems

MODEL_FILE = "model.pt2"
WEIGHTS_DIR = Path(__file__).resolve().parents[2] / "weights"  # backend/weights

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class Model:
    """A model ready to run, with the details from its manifest."""

    id: str  # the folder name, e.g. en-ravdess-cnn-v1
    manifest: dict
    config: FeatureConfig  # the preprocessing settings it was trained with
    module: torch.nn.Module  # takes preprocess output, returns one logit per label


def find_model_dirs(weights_dir: Path) -> list[Path]:
    """Return the model folders in weights_dir, sorted by name."""
    if not weights_dir.is_dir():
        return []
    return sorted(path for path in weights_dir.iterdir() if path.is_dir())


def load_model(model_dir: Path) -> Model:
    """Load one model folder. Raise an error if it breaks the model rules."""
    manifest = json.loads((model_dir / MANIFEST_FILE).read_text())
    check_details(manifest, model_dir.name)
    # A malformed test result is left out, so the model still loads without it.
    for name, problem in result_problems(manifest).items():
        logger.warning("Model %s: left out %s. %s", model_dir.name, name, problem)
        del manifest[name]
    config = FeatureConfig(**manifest["features"])
    module = torch.export.load(model_dir / MODEL_FILE).module()

    # Run one second of silence through the model to check the shape of its output.
    example = preprocess(torch.zeros(config.sample_rate), config)
    with torch.inference_mode():
        logits = module(example)

    n_labels = len(manifest["labels"])
    if list(logits.shape) != [1, n_labels]:
        raise ValueError(
            f"The model's output has shape {list(logits.shape)}, but it should be "
            f"[1, {n_labels}]: one logit per label in the manifest."
        )

    return Model(id=model_dir.name, manifest=manifest, config=config, module=module)


def predict(model: Model, waveform: torch.Tensor) -> dict:
    """Run one model on audio from load_audio, loaded at the model's sample rate."""
    spectrogram = preprocess(waveform, model.config)  # [1, 1, n_mels, frames]
    with torch.inference_mode():
        logits = model.module(spectrogram)[0]  # one logit per label

    probabilities = torch.softmax(logits, dim=0)
    labels = model.manifest["labels"]
    start, end = input_window(waveform, model.config)
    return {
        "id": model.id,
        "labels": labels,
        "probabilities": probabilities.tolist(),
        "top_label": labels[int(probabilities.argmax())],
        # One row per mel band, lowest first. Rounded to keep the response small.
        "spectrogram": spectrogram[0, 0].double().round(decimals=2).tolist(),
        "window_s": [round(start, 3), round(end, 3)],
    }


def load_models(weights_dir: Path = WEIGHTS_DIR) -> dict[str, Model]:
    """Load every model in weights_dir, by id. Broken models are skipped and logged."""
    models = {}
    for model_dir in find_model_dirs(weights_dir):
        try:
            models[model_dir.name] = load_model(model_dir)
        # A broken file can raise almost any error; none may stop the server starting.
        except Exception as error:  # noqa: BLE001
            logger.warning("Skipped model %s: %s", model_dir.name, error)

    if not models:
        logger.warning("No models found in %s.", weights_dir)
    else:
        logger.info("Loaded models: %s", ", ".join(models))
    return models
