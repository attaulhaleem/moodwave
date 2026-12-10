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
