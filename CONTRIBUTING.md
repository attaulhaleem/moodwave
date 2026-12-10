# Contributing

How to set up the project and how we work together on it. To add a model, see [docs/adding-a-model.md](docs/adding-a-model.md); the rules every model and the app follow are in [docs/pipeline.md](docs/pipeline.md).

## Setup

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

## Git workflow

Every change goes through a branch and a pull request. `main` is protected, and pull requests are squash-merged, so each one becomes a single commit on `main`.

1. Start from the latest `main`: `git switch main`, `git pull`, then `uv sync --all-packages`.
2. Create a branch: `git switch -c feature/<short-name>`.
3. Commit your changes and push: `git push -u origin feature/<short-name>`.
4. Keep your branch current: `git fetch`, then `git merge origin/main`. Resolve conflicts on your branch.
5. Open a pull request: `gh pr create --web`.
6. After review, merge it: `gh pr merge --squash --delete-branch`. This deletes the branch on GitHub and locally.
7. If someone else merged it, delete your local branch: `git branch -D feature/<short-name>`. Start your next change from step 1.

To review a pull request locally: `gh pr list`, then `gh pr checkout <number>`.

## Conventions

- **Branches:** `feature/` for new things, `fix/` for bugs, `chore/` for settings, cleanup and docs; then a short name in lowercase with dashes.
- **Commit messages and pull request titles:** a short imperative summary, e.g. "Add speaker split for RAVDESS". A pull request title describes the whole change.
- **One change per pull request.**
- **Lockfile conflicts** (`uv.lock`, `package-lock.json`): take `main`'s version, run `uv lock` or `npm install`, and commit the result.
- **Never commit audio.**

## Code

Formatting is handled by [`.editorconfig`](.editorconfig), Ruff (Python), and Prettier and ESLint (frontend). In VS Code, install the extensions it recommends when you open the repository. CI runs the "Before pushing" checks below on every pull request.

**Python**

- **Before pushing:** `uv run ruff format`, `uv run ruff check --fix` and `uv run pytest`.
- **Naming:** `snake_case` for modules, functions and variables, `PascalCase` for classes, `UPPER_CASE` for constants.
- **Type hints** on public functions.
- **Dependencies:** `uv add --package <package> <dependency>`, where `<package>` is `core`, `backend` or `ml`. Never `pip install`. Commit the updated `uv.lock`.
- **Notebooks** are for exploration only and go in `ml/notebooks/`. Clear outputs before committing.

**Frontend**

- **Before pushing:** `npm run format`, `npm run lint`, `npm run check` and `npm test`.
- **Naming:** components are `PascalCase.svelte`; other modules are `camelCase.ts`.
- **Svelte 5 runes** (`$state`, `$derived`, `$props`), not `export let`.
- **The API URL** comes from the `PUBLIC_API_URL` environment variable. Never hardcode it.
