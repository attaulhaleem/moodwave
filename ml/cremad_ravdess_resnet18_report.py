"""Summarise the runs of ml/cremad_ravdess_resnet18.py into tables and a figure.

Reads ml/results/cremad_ravdess_resnet18/<variant>/fold<k>-seed<s>.json and writes
summary.md and confusion.png next to them.

- CREMA-D: every run tests the same 18 speakers, so its scores are the mean and
  standard deviation over the six runs (one per RAVDESS fold).
- RAVDESS: each actor is tested in exactly one fold, so the six folds' confusion
  matrices are added up into one over all 24 actors, and scored from that.

Run: uv run python ml/cremad_ravdess_resnet18_report.py
"""

import json
import statistics
from pathlib import Path

import numpy as np
from matplotlib.figure import Figure  # draws straight to a file, without a window

RESULTS_DIR = Path(__file__).resolve().parent / "results" / "cremad_ravdess_resnet18"
VARIANTS = {  # in table order, with what each changes from the main run
    "main": "ImageNet weights, mel axis stretched to 224, noise and SpecAugment",
    "scratch": "random weights instead of ImageNet's",
    "no-stretch": "the 64 mel rows as they are, not stretched",
    "no-augment": "no noise and no SpecAugment",
}
SEED = 0  # the seed of the runs over all six folds


def load_runs() -> dict[str, list[dict]]:
    """Every run's results, by variant, sorted by fold and seed."""
    runs = {}
    for path in sorted(RESULTS_DIR.glob("*/fold*-seed*.json")):
        results = json.loads(path.read_text())
        runs.setdefault(results["variant"], []).append(results)
    for variant_runs in runs.values():
        variant_runs.sort(key=lambda results: (results["fold"], results["seed"]))
    return runs


def matrix_scores(confusion: np.ndarray) -> dict[str, float]:
    """UAR, accuracy and macro-F1 from a confusion matrix (rows: true labels)."""
    hits = np.diag(confusion).astype(float)
    recall = hits / confusion.sum(axis=1)
    f1 = 2 * hits / (confusion.sum(axis=1) + confusion.sum(axis=0))
    return {
        "uar": recall.mean(),
        "accuracy": hits.sum() / confusion.sum(),
        "macro_f1": f1.mean(),
    }


def percent(value: float) -> str:
    return f"{100 * value:.1f}"


def mean_sd(values: list[float]) -> str:
    """Mean ± standard deviation, in percent."""
    if len(values) < 2:
        return percent(values[0])
    return f"{percent(statistics.mean(values))} ± {percent(statistics.stdev(values))}"


def confusion(runs: list[dict], corpus: str) -> np.ndarray:
    """The runs' confusion matrices on one corpus, added up."""
    return sum(np.array(results["test"][corpus]["confusion"]) for results in runs)


def scores_table(runs: list[dict]) -> list[str]:
    """UAR, accuracy and macro-F1 of one variant on each test set."""
    n = len(runs)
    rows = [
        "| Test set | UAR | Accuracy | Macro-F1 |",
        "| --- | --- | --- | --- |",
    ]
    for corpus, name in (("cremad", "CREMA-D"), ("all", "Both corpora")):
        cells = [
            mean_sd([results["test"][corpus][score] for results in runs])
            for score in ("uar", "accuracy", "macro_f1")
        ]
        rows.append(f"| {name}, mean ± sd of {n} runs | " + " | ".join(cells) + " |")
    pooled = matrix_scores(confusion(runs, "ravdess"))
    cells = [percent(pooled[score]) for score in ("uar", "accuracy", "macro_f1")]
    actors = sum(n_test_speakers(results, "ravdess") for results in runs)
    rows.append(
        f"| RAVDESS, {n} folds pooled ({actors} actors) | " + " | ".join(cells) + " |"
    )
    return rows


def n_test_speakers(results: dict, corpus: str) -> int:
    """How many of a corpus's speakers a run tested on."""
    return sum(s.startswith(f"{corpus}:") for s in results["speakers"]["test"])


def variants_section(runs: dict[str, list[dict]]) -> list[str]:
    """Test UAR of every variant, to see what each part of the recipe adds.

    Empty if only the main variant has been run.
    """
    if len(runs) < 2:
        return []
    columns = [
        "Variant",
        "Change from main",
        "Runs",
        "Both corpora",
        "CREMA-D",
        "RAVDESS pooled",
        "Best epoch",
    ]
    rows = ["| " + " | ".join(columns) + " |", "|" + " --- |" * len(columns)]
    for variant, change in VARIANTS.items():
        variant_runs = [r for r in runs.get(variant, []) if r["seed"] == SEED]
        if not variant_runs:
            continue
        ravdess = matrix_scores(confusion(variant_runs, "ravdess"))["uar"]
        epochs = statistics.mean(r["best_epoch"] for r in variant_runs)
        rows.append(
            f"| {variant} | {change} | {len(variant_runs)} "
            f"| {mean_sd([r['test']['all']['uar'] for r in variant_runs])} "
            f"| {mean_sd([r['test']['cremad']['uar'] for r in variant_runs])} "
            f"| {percent(ravdess)} | {epochs:.1f} |"
        )
    return ["## Variants", "", *rows, ""]


def seeds_table(runs: list[dict]) -> list[str]:
    """Test UAR of the same fold trained with different seeds: the training noise.

    Empty if no fold has been trained with more than one seed.
    """
    fold = min(results["fold"] for results in runs)
    same_fold = [results for results in runs if results["fold"] == fold]
    if len(same_fold) < 2:
        return []
    line = (
        f"Fold {fold} trained with {len(same_fold)} seeds (test UAR, both corpora): "
        + ", ".join(
            f"seed {r['seed']} {percent(r['test']['all']['uar'])}" for r in same_fold
        )
        + f"; {mean_sd([r['test']['all']['uar'] for r in same_fold])}."
    )
    return [line, ""]


def normalised(matrix: np.ndarray) -> np.ndarray:
    """Each row as shares of its true label's clips."""
    return matrix / matrix.sum(axis=1, keepdims=True)


def matrix_table(matrix: np.ndarray, labels: list[str]) -> list[str]:
    """A row-normalised confusion matrix in percent, as a Markdown table."""
    shares = normalised(matrix)
    rows = [
        "| True \\ predicted | " + " | ".join(labels) + " |",
        "| --- |" + " --- |" * len(labels),
    ]
    for label, row in zip(labels, shares, strict=True):
        rows.append(f"| {label} | " + " | ".join(percent(v) for v in row) + " |")
    return rows


def draw_confusion(
    matrices: dict[str, np.ndarray], labels: list[str], path: Path
) -> None:
    """Row-normalised confusion matrices side by side, saved as an image."""
    figure = Figure(figsize=(5.2 * len(matrices), 4.6), layout="tight")
    axes = np.atleast_1d(figure.subplots(1, len(matrices)))
    for axis, (title, matrix) in zip(axes, matrices.items(), strict=True):
        shares = normalised(matrix)
        axis.imshow(shares, cmap="Blues", vmin=0, vmax=1)
        for (i, j), share in np.ndenumerate(shares):
            colour = "white" if share > 0.6 else "black"
            axis.text(j, i, f"{100 * share:.0f}", ha="center", va="center", c=colour)
        axis.set_xticks(range(len(labels)), labels, rotation=45, ha="right")
        axis.set_yticks(range(len(labels)), labels)
        axis.set_xlabel("Predicted")
        axis.set_ylabel("True")
        axis.set_title(title)
    figure.savefig(path, dpi=150)


def main() -> None:
    runs = load_runs()
    if "main" not in runs:
        raise SystemExit(f"No runs of the main variant in {RESULTS_DIR}.")
    main_runs = [results for results in runs["main"] if results["seed"] == SEED]
    labels = main_runs[0]["labels"]
    cremad = confusion(main_runs, "cremad")
    ravdess = confusion(main_runs, "ravdess")

    lines = [
        "# ResNet-18 on CREMA-D and RAVDESS: results",
        "",
        (
            "Made by `ml/cremad_ravdess_resnet18_report.py` from the run files in this "
            "folder. Test speakers are never used for training or choosing the epoch."
        ),
        f"{len(labels)} labels, so chance is {percent(1 / len(labels))}% UAR.",
        "",
        f"## Main variant (seed {SEED})",
        "",
        *scores_table(main_runs),
        "",
        *seeds_table(runs["main"]),
        *variants_section(runs),
        "## Confusion matrices of the main variant (% of each true label)",
        "",
        f"CREMA-D, {len(main_runs)} runs added up:",
        "",
        *matrix_table(cremad, labels),
        "",
        "RAVDESS, folds pooled:",
        "",
        *matrix_table(ravdess, labels),
        "",
    ]
    (RESULTS_DIR / "summary.md").write_text("\n".join(lines))
    n_cremad = n_test_speakers(main_runs[0], "cremad")
    n_ravdess = sum(n_test_speakers(results, "ravdess") for results in main_runs)
    draw_confusion(
        {
            f"CREMA-D: {n_cremad} test speakers, {len(main_runs)} runs": cremad,
            f"RAVDESS: {n_ravdess} actors, folds pooled": ravdess,
        },
        labels,
        RESULTS_DIR / "confusion.png",
    )
    print("\n".join(lines))


if __name__ == "__main__":
    main()
