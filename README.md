# Voice Emotion Recognition

Recognise emotion in speech with convolutional neural networks. Record your voice in the browser, see its spectrogram, and get a prediction from each model.

## Tech Stack

- **ML:** Python 3.12, PyTorch, torchaudio, scikit-learn
- **Backend:** FastAPI, Uvicorn
- **Frontend:** SvelteKit (static), TypeScript, Web Audio API
- **Tooling:** uv workspace, npm, Ruff, Prettier, ESLint, Git LFS for model weights

## Project Structure

```
core/
└── src/core/          shared by training and the API: preprocessing, emotion labels, manifests
backend/
├── src/backend/       the API
└── weights/           one folder per model: model.pt2 + manifest.json
ml/                    training and evaluation; imports preprocessing from core
frontend/              SvelteKit app: recording, spectrogram, predictions
docs/pipeline.md       how audio becomes a prediction; rules for data, models and the API
data/                  datasets, local only (not in git)
```

## Getting Started

**Requirements:** Git with [Git LFS](https://git-lfs.com), [uv](https://docs.astral.sh/uv/) (installs Python 3.12 automatically), Node.js 24, and the [GitHub CLI](https://cli.github.com).

```bash
git lfs install
git clone https://github.com/attaulhaleem/voice-emotion-recognition.git
cd voice-emotion-recognition
uv sync --all-packages
cd frontend && npm install
```

**Run the frontend:** `cd frontend && npm run dev`, then open http://localhost:5173. Backend and training commands will be added as those parts are built.

**Run the tests:** `uv run pytest` from the repository root.

**Data:** download datasets into `data/<corpus>/`.

| Corpus | Language | Source |
|---|---|---|
| RAVDESS | English | [zenodo.org/records/1188976](https://zenodo.org/records/1188976) |
| CREMA-D | English | [github.com/CheyneyComputerScience/CREMA-D](https://github.com/CheyneyComputerScience/CREMA-D) |
| EmoDB | German | [database.syntheticspeech.de](http://database.syntheticspeech.de) |
| ESD | Mandarin, English | [github.com/HLTSingapore/Emotional-Speech-Data](https://github.com/HLTSingapore/Emotional-Speech-Data) |

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for the Git workflow and code conventions, and [docs/pipeline.md](docs/pipeline.md) before training a model or changing the API.
