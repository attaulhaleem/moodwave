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
docs/                  the rules, the guide to adding a model, the web app's design
data/                  datasets, local only (not in git)
```

## Development Setup

**Requirements:** Git with [Git LFS](https://git-lfs.com), [uv](https://docs.astral.sh/uv/) (installs Python 3.12 automatically), Node.js 24, and the [GitHub CLI](https://cli.github.com).

```bash
git lfs install
git clone https://github.com/attaulhaleem/moodwave.git
cd moodwave
uv sync --all-packages
cd frontend && npm install
```

**Make the dummy models** (two untrained models, one English and one German + English; they let the app run before real models exist): `uv run python ml/dummy_model.py`. Add `--made-up-results` to give them invented test results, to try the Evaluation page locally.

**Run the backend:** `uv run backend`. API docs: http://localhost:8000/docs.

**Run the frontend:** `cd frontend && npm run dev`, then open http://localhost:5173.

**Data:** download the datasets you need into `data/<id>/`, where `<id>` is the corpus id defined in [docs/pipeline.md](docs/pipeline.md#1-data-and-labels).

## Contributing

- [CONTRIBUTING.md](CONTRIBUTING.md): how we work (Git, conventions, code style)
- [docs/adding-a-model.md](docs/adding-a-model.md): how to add a model
- [docs/pipeline.md](docs/pipeline.md): the rules every model and the app follow
- [docs/web-app.md](docs/web-app.md): how the web app looks and behaves

## Credits

Moodwave was made by Atta, Guo & Zhaofeng.
