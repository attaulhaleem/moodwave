# Adding a model

Train however you like: any architecture, your own scripts and notebooks in `ml/`. If the saved model follows the [pipeline rules](pipeline.md), the app shows it with no backend or frontend changes.

## 1. Name your files

`<corpus>` is the corpus id from [pipeline section 1](pipeline.md#1-data-and-labels).

- Script: `ml/<corpus>_<arch>.py`, e.g. `ml/ravdess_cnn.py`, or `ml/ravdess_cremad_cnn.py` for several corpora.
- Model folder: `backend/weights/<languages>-<corpus>-<arch>-v<n>/`, e.g. `en-ravdess-cnn-v1`, or `de-en-emodb-ravdess-cnn-v1` for several.
- Helper files: any name. Starting them with the script's name keeps them together.

## 2. Prepare the audio

Follow the [evaluation rules](pipeline.md#2-evaluation) and use `core.features` for every clip:

```python
from core.features import FeatureConfig, load_audio, preprocess

config = FeatureConfig(mean=-52.1, std=18.4)  # computed on your training set
waveform = load_audio("data/ravdess/clip.wav", config.sample_rate)
# waveform augmentation (training only) goes here
spectrogram = preprocess(waveform, config)  # [1, 1, 64, 301]
```

## 3. Save the model and its manifest

At the end of your script:

```python
from pathlib import Path

import torch

from core.manifest import write_manifest

model_dir = Path("backend/weights/en-ravdess-cnn-v1")
model_dir.mkdir(parents=True, exist_ok=True)

example = spectrogram  # any preprocessed clip, as in step 2
torch.export.save(
    torch.export.export(model.eval(), (example,)), model_dir / "model.pt2"
)

write_manifest(
    model_dir,
    display_name="CNN (RAVDESS)",
    languages=["en"],
    corpora=["ravdess"],
    arch="CNN",
    labels=["neutral", "calm", "happiness", "sadness"],  # in the order of the outputs
    features=config,  # the FeatureConfig you trained with
    # Optional test results, shown in the app:
    uar=0.61,
    training="scratch",  # or "transfer"
    accuracy=0.64,
    macro_f1=0.60,
    confusion=confusion_matrix(y_true, y_pred).tolist(),  # sklearn.metrics, on output indices
    evaluation="Speaker-independent: 4 held-out actors.",
    test_speakers=4,
)
```

`write_manifest` checks the [manifest fields](pipeline.md#5-manifest) and stops with a clear message if one is wrong. Extra keyword arguments, such as `seed=0`, are saved as notes. [`ml/dummy_model.py`](../ml/dummy_model.py) is a complete example you can run.

## 4. Check it in the app

`uv run pytest backend` checks every model folder and says what is wrong. Then try your model in the app ([README](../README.md#getting-started)).

## 5. Open a pull request

Run your script, commit the model folder with your training code (Git LFS stores `model.pt2`), and open a pull request as described in [CONTRIBUTING.md](../CONTRIBUTING.md). Report your test results in its description, as listed in the [evaluation rules](pipeline.md#2-evaluation).
