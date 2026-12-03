# Pipeline

How audio becomes a prediction, and the rules each stage follows. The rules make any model work in the app without code changes, and keep results comparable.

A model may deviate only in what is marked **per model** below, and must declare that in its manifest.

---

## 1. Data and labels

Use only these label names (`EMOTIONS` in `core/src/core/emotions.py`): `neutral`, `calm`, `happiness`, `sadness`, `anger`, `fear`, `disgust`, `surprise`, `boredom`.

Map each corpus's own labels to them. The set of labels and their order are **per model**.

## 2. Evaluation

- **No speaker ever appears in more than one split.**
- One split file per corpus, `ml/splits/{corpus}.csv`, committed and used by everyone.
- Fewer than about 30 speakers: use leave-speakers-out cross-validation. Otherwise use a fixed train/val/test split by speaker.
- Test speakers are never used for tuning or early stopping.
- Augment the training data only.
- Report: **UAR** (primary metric), accuracy, macro-F1, chance level (1/K) and the confusion matrix.

## 3. Preprocessing

There is one implementation, `core/src/core/features.py`, in the `core` package that training and the API both import (`from core.features import ...`); never reimplement it. All packages share one `uv.lock`, so they always use the same `torch` and `torchaudio` versions.

Training, evaluation and the API all run the same steps:

1. Mono, resampled to 16 kHz
2. Trim leading/trailing silence (anything more than 40 dB below the loudest frame)
3. Peak-normalise the waveform
4. Fix the length to 3 s (centre crop, or pad equally on both sides)
5. Log-mel spectrogram: 25 ms window, 10 ms hop, 64 mel bands, in dB (silence floors at -100 dB)
6. Standardise with the mean/std of the training speakers

In code: `waveform = load_audio(path, config.sample_rate)`, then `preprocess(waveform, config)`. `config` is a `FeatureConfig`, which holds the parameters above. Waveform augmentation (training only) goes between the two calls.

With the `FeatureConfig()` defaults, the model input is `[1, 1, 64, 301]`. The parameters and the mean/std are **per model**.

Changes to `features.py` affect every model, so they need team agreement.

## 4. Model format

- Each model is a folder `backend/weights/{name}/` holding `model.pt2` and `manifest.json`. The folder name is the model's id: lowercase letters, digits and dashes, e.g. `en-ravdess-cnn-v1` (see the naming convention in `CONTRIBUTING.md`).
- `model.pt2` is the model in eval mode, saved with `torch.export` (not TorchScript, which PyTorch has deprecated). It runs on CPU and must accept a batch of 1:

  ```python
  example = torch.randn(1, 1, 64, 301)  # the shape preprocess returns
  torch.export.save(torch.export.export(model.eval(), (example,)), folder / "model.pt2")
  ```

- Input: the spectrogram from `preprocess`, made with the manifest's `features`. Output: raw logits, one per label, in the manifest's label order.
- Anything model-specific (e.g. 3 channels and resizing for ResNet) goes inside the exported model.

## 5. Manifest

`manifest.json` describes the model to the app. The easiest way to write it is `write_manifest` from `core.manifest`, which checks the details before saving (see `ml/dummy_model.py`); you can also write the file yourself:

```json
{
  "display_name": "CNN (RAVDESS)",
  "language": "en",
  "corpora": ["ravdess"],
  "arch": "CNN",
  "labels": ["neutral", "calm", "happiness", "sadness", "anger", "fear", "disgust", "surprise"],
  "features": {"mean": -52.1, "std": 18.4},
  "uar": 0.61
}
```

| Field | Required | Meaning |
|---|---|---|
| `display_name` | yes | Name shown in the app |
| `language` | yes | ISO code (`en`, `zh`, …) or `multi` |
| `corpora` | yes | Datasets it was trained on, shown in the app |
| `arch` | yes | Architecture, shown in the app |
| `labels` | yes | Emotions in the order of the model's outputs, from the list in section 1 |
| `features` | yes | Preprocessing settings used in training: `mean` and `std` of the training spectrograms, plus any `FeatureConfig` setting changed from its default |
| `uar` | no | Test UAR, shown in the app |

Other fields are allowed and ignored by the app (with `write_manifest`, pass them as extra keyword arguments, e.g. `seed=0`). Put details like test protocol and confusion matrix in the pull request.

To change a published model, add a new version (`-v2`) instead of changing the old folder.

## 6. API

| Endpoint | Purpose |
|---|---|
| `GET /health` | Liveness |
| `GET /models` | All manifests, used by the frontend to build its menus |
| `POST /predict` | WAV upload, plus optional `model_ids` or `language`. Returns, per model: labels, probabilities, top label, and the spectrogram the model saw |

The backend never stores uploaded audio.

## 7. Recording

- 16 kHz mono 16-bit WAV, at most 10 s.
- Turn off the browser's echo cancellation, noise suppression and auto-gain, because they distort the cues the models rely on.
- Show a short consent note before recording.

---

## Adding a model

How you train is up to you: any architecture, scripts or notebooks, your own files in `ml/`. Only the model folder has to follow sections 4 and 5, so the model appears in the app like every other one, with no backend or frontend changes.

1. Prepare audio with `load_audio` and `preprocess` from `core.features`, on the committed split. The app prepares recordings the same way; a model trained on audio prepared differently still loads, but predicts badly.
2. Save `model.pt2` and `manifest.json` in `backend/weights/{name}/`, from a script named as in `CONTRIBUTING.md`. `ml/dummy_model.py` is a complete example.
3. Run `uv run pytest`. It loads every model in `backend/weights/` and checks it against sections 4 and 5.
4. Commit the folder (Git LFS stores `model.pt2`) with your training code, and open a pull request.

In the pull request description:

- [ ] Used `preprocess` from `core.features` and the committed split file
- [ ] Test speakers untouched during training and tuning
- [ ] Test UAR and chance level (1 / number of labels), and the confusion matrix
