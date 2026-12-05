# Pipeline

The rules every model and the app follow, so any model works in the app without code changes and results stay comparable. For a step-by-step guide, see [adding-a-model.md](adding-a-model.md).

Settings marked **per model** can differ between models; each model records its own in its manifest (section 5).

## 1. Data and labels

Each corpus has an id: its name in lowercase letters and digits only, e.g. `ravdess` for RAVDESS or `cremad` for CREMA-D. Use the id everywhere: folder names, file names and manifests.

Labels: use only `neutral`, `calm`, `happiness`, `sadness`, `anger`, `fear`, `disgust`, `surprise` and `boredom` (`EMOTIONS` in `core/src/core/emotions.py`). Map each corpus's own labels to these. Which labels a model uses, and their order, are **per model**.

## 2. Evaluation

- No speaker appears in more than one split.
- One split file per corpus, `ml/splits/<id>.csv`, committed and used by everyone.
- Fewer than 30 speakers: leave-speakers-out cross-validation. Otherwise: a fixed train/val/test split by speaker.
- Test speakers are never used for training, tuning or early stopping.
- Augment the training data only.
- Report in the pull request: **UAR** (the main metric), accuracy, macro-F1, chance level (1 / number of labels) and the confusion matrix.

## 3. Preprocessing

All preprocessing is in `core/src/core/features.py`. Import it; never write your own version. Changing it affects every model, so it needs team agreement.

1. Mix to mono, resample to 16 kHz
2. Trim leading and trailing silence (more than 40 dB below the loudest frame)
3. Peak-normalise
4. Fix the length to 3 s (centre crop, or pad equally on both sides)
5. Log-mel spectrogram: 25 ms window, 10 ms hop, 64 mel bands, in dB (silence is -100 dB)
6. Standardise with one mean and one std, computed over all log-mel values of the training set

These settings are the `FeatureConfig` defaults; they and the mean/std are **per model**. With the defaults, the model input is `[1, 1, 64, 301]`.

## 4. Model format

- Each model is a folder `backend/weights/<model-id>/` containing `model.pt2` and `manifest.json`. The id uses lowercase letters, digits and dashes only.
- `model.pt2` is the model in eval mode, saved with `torch.export`. It runs on CPU and accepts a batch of 1.
- Input: the output of `preprocess`. Output: raw logits, one per label, in the manifest's label order.
- Anything model-specific (e.g. 3 channels and resizing for a ResNet) goes inside the exported model.
- A merged model folder is never changed. Save an improved model as a new version (`-v2`).

## 5. Manifest

`manifest.json` describes the model to the app:

```json
{
  "display_name": "CNN (RAVDESS)",
  "languages": ["en"],
  "corpora": ["ravdess"],
  "arch": "CNN",
  "labels": ["neutral", "calm", "happiness", "sadness"],
  "features": {"mean": -52.1, "std": 18.4},
  "uar": 0.61
}
```

| Field | Required | Meaning |
|---|---|---|
| `display_name` | yes | Name shown in the app |
| `languages` | yes | Codes of the languages it supports (`en`, `de`, `zh`, …) |
| `corpora` | yes | Ids of the corpora it was trained on (section 1) |
| `arch` | yes | Architecture, e.g. `CNN` or `ResNet-18` |
| `labels` | yes | Labels from section 1, in the order of the model's outputs |
| `features` | yes | `mean` and `std`, plus any `FeatureConfig` setting that differs from the default |
| `uar` | no | Test UAR, from 0 to 1 |
| `training` | no | `scratch` (trained from scratch) or `transfer` (from a pretrained network) |
| `accuracy`, `macro_f1` | no | Test accuracy and macro-F1, from 0 to 1 |
| `confusion` | no | Test counts: one row per true label, one column per predicted label, both in the order of `labels` |
| `evaluation` | no | How it was tested, in a sentence (e.g. "Speaker-independent: 4 held-out actors.") |
| `test_speakers` | no | How many speakers the test set has |

The app shows the optional fields given, on the Evaluation page and next to each result. Other fields are allowed as notes; the app ignores them.

## 6. API

| Endpoint | Purpose |
|---|---|
| `GET /health` | Liveness check |
| `GET /models` | All manifests, each with its `id` (the folder name) and every `features` setting (defaults filled in), used by the frontend to build its menus |
| `POST /predict` | A WAV upload, plus optional `model_ids` or `language` (picks the models whose `languages` include it). Returns, per model: labels, probabilities, top label, the spectrogram the model saw, and `window_s`: where in the upload that spectrogram comes from (start and end, in seconds) |

At startup, a model that breaks sections 4–5 is skipped, with the reason in the log. A malformed optional field, or one given as `null`, costs only itself: it is left out, with a warning.

The backend never stores uploaded audio.

## 7. Recording

- 16-bit mono WAV at the browser's audio rate, cut at exactly 10 s: the microphone's channels are averaged, as the backend does for uploads. The backend resamples it with the same code as the training files.
- The browser's echo cancellation, noise suppression and auto-gain are off, because they distort the cues the models rely on. If the browser keeps one on, the page says so.
- A short privacy note is shown before recording: the audio is analysed and never stored.
- The page asks for one short sentence of about `duration_s` (3 s): the models hear only that much, from the middle of the trimmed recording.
