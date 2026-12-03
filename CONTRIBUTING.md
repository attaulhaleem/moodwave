# Contributing

How we work on this repository. For the rules on data, preprocessing, models and the API, see [docs/pipeline.md](docs/pipeline.md).

## Git workflow

Every change goes through a branch and a pull request. `main` is protected, and pull requests are squash-merged, so each one becomes a single commit on `main`.

1. Start from the latest `main`: `git switch main` then `git pull`
2. Create a branch: `git switch -c feature/<short-name>` (use `fix/` for bugs, `chore/` for settings, cleanup and docs)
3. Commit changes and push: `git push -u origin feature/<short-name>`
4. Keep your branch current: `git fetch` then `git merge origin/main`. Resolve conflicts on your branch. These merges are squashed away later.
5. Open a pull request: `gh pr create --web` (opens it in the browser to finish).
6. After review, squash-merge it: `gh pr merge --squash --delete-branch`. This deletes the branch on GitHub and locally.
7. If someone else merged it, delete your local copy: `git branch -D feature/<short-name>`. Start the next change from step 1; don't keep working on a merged branch.

Reviewing a pull request locally: `gh pr list`, then `gh pr checkout <number>`.

## Branches, commits and pull requests

- **Branches:** `feature/<short-name>`, `fix/<short-name>` or `chore/<short-name>`, in lowercase with dashes.
- **Commit messages:** a short imperative summary, e.g. "Add speaker split for RAVDESS", not "added split" or "changes".
- **Pull request titles** follow the same style. The title becomes the commit message on `main`, so it should describe the whole change.
- **Keep pull requests small:** one change each.
- **Lockfile conflicts** (`uv.lock`, `package-lock.json`): take `main`'s version, then run `uv lock` or `npm install` and commit the result. Don't merge them by hand.

## Code

Formatting is handled by [`.editorconfig`](.editorconfig), Ruff for Python, and Prettier and ESLint for the frontend. In VS Code, install the **Python**, **Ruff**, **Svelte for VS Code** and **EditorConfig** extensions.

**Python**

- **Before pushing:** `uv run ruff format`, `uv run ruff check --fix` and `uv run pytest`.
- **Naming:** `snake_case` for modules, functions and variables, `PascalCase` for classes, `UPPER_CASE` for constants.
- **Type hints** on public functions.
- **Dependencies:** `uv add --package <name> <pkg>`, where `<name>` is `core`, `backend` or `ml`. Never use `pip install`. Commit `uv.lock` with the change.
- **Notebooks** are for exploration only and go in `ml/notebooks/`. Clear outputs before committing, and move anything reused into a `.py` module.
- **Model scripts:** one script per model, `ml/<model>.py`, where `<model>` is `<corpus>_<architecture>` (e.g. `ravdess_cnn`, or `ravdess_cremad_cnn` for several corpora). It saves the model to `backend/weights/<language>-<model>-v<n>/`, the same name with dashes (e.g. `en-ravdess-cnn-v1`). Name your helper files however you like; starting them with the model name keeps them together.

**Frontend**

- **Before pushing:** `npm run format`, `npm run lint` and `npm run check`.
- **Naming:** components are `PascalCase.svelte`; other modules are `camelCase.ts`.
- **Svelte 5 runes** (`$state`, `$derived`, `$props`), not the old `export let` syntax.
- **The API URL** comes from the `PUBLIC_API_URL` environment variable. Never hardcode it.

## Data and models

- **Datasets** go in `data/<corpus>/`, which is not committed. Never commit audio.
- **Model files** (`*.pt`, `*.pt2`, `*.onnx`) are stored with Git LFS automatically.
