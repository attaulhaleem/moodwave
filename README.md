# Moodwave

Recognise emotion in speech with convolutional neural networks. Record your voice in the browser, see its spectrogram, and get a prediction from each model.

## Try the Demo

Open [attaulhaleem.github.io/moodwave](https://attaulhaleem.github.io/moodwave/), press Record and say a sentence with feeling. The server sleeps when idle, so the first visit can take up to a minute.

## Tech Stack

- **ML:** Python 3.12, PyTorch, torchaudio, scikit-learn
- **Backend:** FastAPI, Uvicorn
- **Frontend:** SvelteKit (static), TypeScript, Web Audio API
- **Tooling:** uv workspace, npm, Ruff, Prettier, ESLint, Git LFS for model weights
- **Hosting:** Render (backend), GitHub Pages (frontend)

## Models

Scores are UAR (unweighted average recall: the mean of the per-emotion recalls, so every emotion counts the same) on speakers the model never heard, following the [evaluation rules](docs/pipeline.md#2-evaluation).

### English: ResNet-18 on CREMA-D and RAVDESS

Model folder `backend/weights/en-cremad-ravdess-resnet18-v1/`, trained by [`ml/cremad_ravdess_resnet18.py`](ml/cremad_ravdess_resnet18.py).

- **Data:** [CREMA-D](https://github.com/CheyneyComputerScience/CREMA-D) (91 actors) and the speech recordings of [RAVDESS](https://zenodo.org/records/1188976) (24 actors), 8,490 clips. Six emotions, the ones both corpora have: neutral, happiness, sadness, anger, fear and disgust. RAVDESS's calm and surprise are left out: surprise exists only in RAVDESS, so the network could learn to spot the corpus instead of the emotion. Eight files are skipped ([`ml/corpora.py`](ml/corpora.py)): a silent CREMA-D clip, three CREMA-D pairs that are the same recording under two different emotions, and a duplicated RAVDESS clip.
- **Method:** the shared log-mel spectrogram (64 mel bands × 301 frames) goes into a ResNet-18 pretrained on ImageNet. Inside the exported model, the first layer keeps ImageNet's filters with the three colour channels added together, and the 64 mel rows are stretched to 224, closer to the scale those filters learned. Training: the new last layer alone for 2 epochs, then the whole network; AdamW with learning rate 1e-4 for the pretrained layers and 1e-3 for the new one, cosine decay over 40 epochs, class-weighted cross-entropy with label smoothing 0.1. Training clips only: half are swapped for a copy with white or pink noise (10–30 dB SNR), and all get SpecAugment masks.
- **Evaluation:** speaker splits in [`ml/splits/`](ml/splits), made by [`ml/make_splits.py`](ml/make_splits.py). CREMA-D has a fixed split of 64 train, 9 val and 18 test speakers, balanced by sex and spread over ages. RAVDESS has 6 folds of 4 actors (2 female, 2 male). Run *k* tests on the 18 CREMA-D test speakers and RAVDESS fold *k*, picks its best epoch on the CREMA-D val speakers and the next RAVDESS fold, and trains on everyone else.

Results of the 6 runs (chance: 16.7 %):

| Test set | UAR | Accuracy | Macro-F1 |
| --- | --- | --- | --- |
| CREMA-D, 18 speakers, mean ± sd of 6 runs | 66.8 ± 0.8 | 66.6 ± 0.7 | 66.5 ± 0.6 |
| RAVDESS, 24 actors, 6 folds pooled | 65.6 | 66.4 | 65.3 |

Run 1 trained with a second seed scores 67.5 % instead of 65.5 %, so differences of about 2 points are within training noise. The app serves run 1 (seed 0): 65.5 % UAR on its test speakers.

![Confusion matrices of the 6 runs](ml/results/cremad_ravdess_resnet18/confusion.png)

Anger is recognised best (81 % on CREMA-D, 76 % on RAVDESS). The most common mistakes are happiness taken for anger or fear, sadness and fear taken for each other, and, on RAVDESS, neutral taken for sadness. For scale, people who only hear CREMA-D's audio pick the intended emotion 40.9 % of the time ([Cao et al., 2014](https://doi.org/10.1109/TAFFC.2014.2336244)). Both corpora are acted studio speech, so scores on everyday speech and laptop microphones are untested. All tables: [`summary.md`](ml/results/cremad_ravdess_resnet18/summary.md).

To train it again, download the corpora into `data/` as described in [`ml/corpora.py`](ml/corpora.py), then:

```
uv run python ml/cremad_ravdess_resnet18.py --fold all --save-model
uv run python ml/cremad_ravdess_resnet18_report.py
```

The project installs PyTorch's CPU build; the runs above used a CUDA build on an RTX 3060 Laptop GPU, about 8 minutes per run.

## Project Structure

```
core/
└── src/core/          shared by training and the API: preprocessing, emotion labels, manifests
backend/
├── src/backend/       the API
└── weights/           one folder per model: model.pt2 + manifest.json
ml/                    training and evaluation: one script per model
frontend/              SvelteKit app: recording, spectrogram, predictions
docs/                  the rules and the guide to adding a model
data/                  datasets, local only (not in git)
```

## Contributing

To set up the project, run it locally or add a model, see [CONTRIBUTING.md](CONTRIBUTING.md).

## Credits

- **Atta** built the backend and the frontend.
- **Guo** trained the Chinese models.
- **Zhaofeng** trained the English models.
