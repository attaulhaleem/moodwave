"""ResNet-18 pretrained on ImageNet, fine-tuned on CREMA-D and RAVDESS (English, 6 emotions).

The network reads the shared log-mel spectrogram (core.features) as a one-channel image.
Its first layer keeps ImageNet's filters with the three colour channels added together,
and the 64 mel rows are stretched to 224, closer to the scale those filters learned.
Both happen inside the exported model (docs/pipeline.md, section 4).

Labels: the six emotions both corpora have. RAVDESS's calm and surprise are left out:
surprise exists only in RAVDESS, so the network could learn to spot the corpus instead.

Evaluation (docs/pipeline.md, section 2), with the speaker splits in ml/splits/: run k
tests on the 18 CREMA-D test speakers and RAVDESS fold k, picks its best epoch on the
CREMA-D val speakers and RAVDESS fold k + 1, and trains on everyone else. Test speakers
are never used for training, tuning or early stopping.

Run one fold:  uv run python ml/cremad_ravdess_resnet18.py --fold 1
All six folds: uv run python ml/cremad_ravdess_resnet18.py --fold all
Ablations:     add --variant scratch, no-stretch or no-augment
The app's model is fold 1 of the main variant: add --save-model. --export-only exports
that saved model again, e.g. after a PyTorch update, without training.

Results go to ml/results/cremad_ravdess_resnet18/; checkpoints and the spectrogram cache
to data/ (not in git).
"""

import argparse
import json
import math
import random
import time
from dataclasses import asdict, dataclass
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F
import torchaudio
from corpora import DATA_DIR, Clip, corpus_clips, read_split
from sklearn.metrics import confusion_matrix, f1_score, recall_score
from torch import nn
from torchvision.models import ResNet18_Weights, resnet18

from core.features import FeatureConfig, load_audio, preprocess
from core.manifest import write_manifest

LABELS = ["neutral", "happiness", "sadness", "anger", "fear", "disgust"]
CORPORA = ["cremad", "ravdess"]
N_FOLDS = 6  # RAVDESS cross-validation folds, as in ml/splits/ravdess.csv
APP_FOLD = 1  # the fold whose model the app serves

ROOT = Path(__file__).resolve().parents[1]
RESULTS_DIR = ROOT / "ml" / "results" / "cremad_ravdess_resnet18"
MODEL_DIR = ROOT / "backend" / "weights" / "en-cremad-ravdess-resnet18-v1"
CACHE_FILE = DATA_DIR / "cache" / "cremad-ravdess-logmel.pt"
CHECKPOINT_DIR = DATA_DIR / "checkpoints"


@dataclass(frozen=True)
class Variant:
    """One way of training the network: "main" is the app's model, the rest ablations."""

    pretrained: bool = True  # start from ImageNet's weights, else from random ones
    stretch: bool = True  # stretch the 64 mel rows to 224 before the network
    augment: bool = True  # noise and SpecAugment masks on the training clips


VARIANTS = {
    "main": Variant(),
    "scratch": Variant(pretrained=False),
    "no-stretch": Variant(stretch=False),
    "no-augment": Variant(augment=False),
}


@dataclass(frozen=True)
class Settings:
    """Training settings, the same for every fold."""

    max_epochs: int = 40
    head_epochs: int = 2  # train only the new last layer first (pretrained runs only)
    patience: int = 10  # stop after this many epochs without a better val UAR
    batch_size: int = 32
    # Pretrained layers take small steps, to keep what ImageNet taught them. The new
    # last layer, and every layer when training from scratch, takes bigger ones.
    lr_backbone: float = 1e-4
    lr_head: float = 1e-3
    weight_decay: float = 1e-2
    label_smoothing: float = 0.1
    dropout: float = 0.3
    noise_share: float = 0.5  # share of training clips swapped for their noisy copy
    freq_mask: int = 8  # SpecAugment: up to 8 mel bands hidden, twice per clip
    time_mask: int = 25  # and up to 25 frames (0.25 s), twice per clip


class ResNet18Emotion(nn.Module):
    """ResNet-18 that reads log-mel spectrograms, shape [batch, 1, n_mels, frames]."""

    def __init__(
        self,
        n_labels: int,
        pretrained: bool = True,
        stretch_to: int | None = 224,
        dropout: float = 0.3,
    ):
        super().__init__()
        net = resnet18(weights=ResNet18_Weights.IMAGENET1K_V1 if pretrained else None)
        rgb = net.conv1.weight.detach()  # [64, 3, 7, 7]
        net.conv1 = nn.Conv2d(1, 64, kernel_size=7, stride=2, padding=3, bias=False)
        with torch.no_grad():
            # Adding up the colour channels' filters is the same as feeding the network
            # three copies of the spectrogram, at a third of the cost.
            net.conv1.weight.copy_(rgb.sum(dim=1, keepdim=True))
        net.fc = nn.Sequential(
            nn.Dropout(dropout), nn.Linear(net.fc.in_features, n_labels)
        )
        self.net = net
        self.stretch_to = stretch_to

    def forward(self, spectrogram: torch.Tensor) -> torch.Tensor:
        x = spectrogram
        if self.stretch_to is not None:
            size = (self.stretch_to, x.shape[-1])  # stretch the mel axis only
            x = F.interpolate(x, size=size, mode="bilinear", align_corners=False)
        return self.net(x)  # raw logits, one per label


# Data


def load_clips() -> list[Clip]:
    """The clips of both corpora whose emotion is one of LABELS."""
    clips = [clip for corpus in CORPORA for clip in corpus_clips(corpus)]
    return [clip for clip in clips if clip.label in LABELS]


def add_noise(waveform: torch.Tensor, rng: np.random.Generator) -> torch.Tensor:
    """The clip with white or pink noise added, 10 to 30 dB below its own level."""
    noise = torch.from_numpy(rng.standard_normal(len(waveform))).float()
    if rng.random() < 0.5:
        # Pink noise: its power falls with frequency, like much room and fan noise.
        spectrum = torch.fft.rfft(noise)
        spectrum /= torch.arange(1, len(spectrum) + 1).sqrt()
        noise = torch.fft.irfft(spectrum, n=len(waveform))
    snr_db = rng.uniform(10, 30)
    scale = torch.sqrt(
        waveform.pow(2).mean() / noise.pow(2).mean() / 10 ** (snr_db / 10)
    )
    return waveform + scale * noise


def build_cache(clips: list[Clip]) -> dict:
    """Each clip's log-mel spectrogram before standardising, clean and with noise.

    Standardising comes later, with each run's own training mean and std. The noisy copy
    is only ever used for training clips.
    """
    config = FeatureConfig()  # mean 0 and std 1: leaves the dB values as they are
    rng = np.random.default_rng(0)
    paths, clean, noisy = [], [], []
    for i, clip in enumerate(clips, start=1):
        try:
            waveform = load_audio(clip.path, config.sample_rate)
        except (RuntimeError, ValueError) as error:  # unreadable, or no samples
            print(f"Skipped {clip.path.name}: {error}")
            continue
        paths.append(clip.path.relative_to(DATA_DIR).as_posix())
        clean.append(preprocess(waveform, config)[0, 0])
        noisy.append(preprocess(add_noise(waveform, rng), config)[0, 0].half())
        if i % 1000 == 0:
            print(f"  {i} of {len(clips)} clips")
    return {"paths": paths, "clean": torch.stack(clean), "noisy": torch.stack(noisy)}


def load_cache(clips: list[Clip]) -> tuple[list[Clip], torch.Tensor, torch.Tensor]:
    """The clips that could be read, and their clean and noisy spectrograms.

    The spectrograms are computed once and kept in data/cache/.
    """
    if CACHE_FILE.exists():
        cache = torch.load(CACHE_FILE, weights_only=True)
    else:
        print(f"Making the spectrogram cache for {len(clips)} clips...")
        cache = build_cache(clips)
        CACHE_FILE.parent.mkdir(parents=True, exist_ok=True)
        torch.save(cache, CACHE_FILE)
    by_path = {clip.path.relative_to(DATA_DIR).as_posix(): clip for clip in clips}
    missing = [path for path in cache["paths"] if path not in by_path]
    if missing:
        raise RuntimeError(
            f"{CACHE_FILE} lists clips that aren't in data/, e.g. {missing[0]}. "
            "Delete it to make it again."
        )
    kept = [by_path[path] for path in cache["paths"]]
    return kept, cache["clean"], cache["noisy"]


def run_parts(fold: int) -> dict[str, set[tuple[str, str]]]:
    """The (corpus, speaker) pairs that train, pick the epoch (val) and test in run k."""
    parts = {"train": set(), "val": set(), "test": set()}
    for speaker, part in read_split("cremad").items():
        parts[part].add(("cremad", speaker))
    val_fold = fold % N_FOLDS + 1
    for actor, actor_fold in read_split("ravdess").items():
        actor_fold = int(actor_fold)
        if actor_fold == fold:
            parts["test"].add(("ravdess", actor))
        elif actor_fold == val_fold:
            parts["val"].add(("ravdess", actor))
        else:
            parts["train"].add(("ravdess", actor))
    return parts


def mean_and_std(spectrograms: torch.Tensor) -> tuple[float, float]:
    """One mean and one std over every log-mel value, as docs/pipeline.md asks."""
    total = squares = 0.0
    for chunk in spectrograms.split(512):  # in chunks, to keep memory low
        chunk = chunk.double()
        total += chunk.sum().item()
        squares += chunk.pow(2).sum().item()
    n = spectrograms.numel()
    mean = total / n
    return mean, math.sqrt(squares / n - mean**2)


# Training and testing


def scores(y_true: list[int], y_pred: list[int]) -> dict:
    """UAR (the main metric), accuracy, macro-F1 and the confusion matrix."""
    labels = list(range(len(LABELS)))
    return {
        "uar": recall_score(y_true, y_pred, labels=labels, average="macro"),
        "accuracy": float(np.mean(np.array(y_true) == np.array(y_pred))),
        "macro_f1": f1_score(y_true, y_pred, labels=labels, average="macro"),
        "confusion": confusion_matrix(y_true, y_pred, labels=labels).tolist(),
        "clips": len(y_true),
    }


@torch.inference_mode()
def predict(
    model: nn.Module, inputs: torch.Tensor, device: torch.device, batch_size: int = 128
) -> list[int]:
    """The predicted label index of each standardised spectrogram, [n, n_mels, frames]."""
    model.eval()
    predictions = []
    for batch in inputs.split(batch_size):
        with torch.autocast(device.type, enabled=device.type == "cuda"):
            logits = model(batch.unsqueeze(1).to(device))
        predictions += logits.argmax(dim=1).tolist()
    return predictions


def train_run(
    fold: int, seed: int, variant_name: str, settings: Settings, device: torch.device
) -> tuple[nn.Module, dict]:
    """Train and test one fold. Returns the model (its best epoch) and its results."""
    variant = VARIANTS[variant_name]
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    started = time.time()

    clips, clean, noisy = load_cache(load_clips())
    labels = torch.tensor([LABELS.index(clip.label) for clip in clips])
    parts = run_parts(fold)
    index = {
        part: torch.tensor(
            [i for i, clip in enumerate(clips) if (clip.corpus, clip.speaker) in pairs]
        )
        for part, pairs in parts.items()
    }
    mean, std = mean_and_std(clean[index["train"]])

    def standardise(x: torch.Tensor) -> torch.Tensor:
        return (x.float() - mean) / std

    model = ResNet18Emotion(
        len(LABELS),
        pretrained=variant.pretrained,
        stretch_to=224 if variant.stretch else None,
        dropout=settings.dropout,
    ).to(device)

    # Rarer emotions (neutral) weigh more, so every emotion counts the same, as in UAR.
    counts = torch.bincount(labels[index["train"]], minlength=len(LABELS)).float()
    loss_fn = nn.CrossEntropyLoss(
        weight=(counts.sum() / (len(LABELS) * counts)).to(device),
        label_smoothing=settings.label_smoothing,
    )
    head = list(model.net.fc.parameters())
    head_ids = {id(parameter) for parameter in head}
    backbone = [p for p in model.parameters() if id(p) not in head_ids]
    # From scratch there is nothing to keep: every layer learns at the head's rate.
    lr_backbone = settings.lr_backbone if variant.pretrained else settings.lr_head
    head_epochs = settings.head_epochs if variant.pretrained else 0
    optimizer = torch.optim.AdamW(
        [
            {"params": backbone, "lr": lr_backbone},
            {"params": head, "lr": settings.lr_head},
        ],
        weight_decay=settings.weight_decay,
    )
    steps_per_epoch = math.ceil(len(index["train"]) / settings.batch_size)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(
        optimizer, T_max=settings.max_epochs * steps_per_epoch
    )
    scaler = torch.amp.GradScaler(device.type, enabled=device.type == "cuda")
    masks = [
        torchaudio.transforms.FrequencyMasking(settings.freq_mask, iid_masks=True),
        torchaudio.transforms.TimeMasking(settings.time_mask, iid_masks=True),
    ] * 2

    val_inputs = standardise(clean[index["val"]])
    val_labels = labels[index["val"]].tolist()
    best = {"uar": -1.0, "epoch": 0, "state": None}
    history = []
    generator = torch.Generator().manual_seed(seed)
    for epoch in range(1, settings.max_epochs + 1):
        for parameter in backbone:
            parameter.requires_grad_(epoch > head_epochs)
        model.train()
        total_loss = 0.0
        order = index["train"][torch.randperm(len(index["train"]), generator=generator)]
        for batch in order.split(settings.batch_size):
            x = clean[batch]
            if variant.augment:
                swap = (
                    torch.rand(len(batch), generator=generator) < settings.noise_share
                )
                x = torch.where(swap[:, None, None], noisy[batch].float(), x)
            x = standardise(x).unsqueeze(1).to(device)
            if variant.augment:
                for mask in masks:
                    x = mask(x)  # masked values become 0, the training mean
            with torch.autocast(device.type, enabled=device.type == "cuda"):
                loss = loss_fn(model(x), labels[batch].to(device))
            optimizer.zero_grad(set_to_none=True)
            scaler.scale(loss).backward()
            scaler.step(optimizer)
            scaler.update()
            scheduler.step()
            total_loss += loss.item() * len(batch)

        val_uar = scores(val_labels, predict(model, val_inputs, device))["uar"]
        history.append(
            {"epoch": epoch, "loss": total_loss / len(order), "val_uar": val_uar}
        )
        print(
            f"  epoch {epoch:2d}  loss {history[-1]['loss']:.3f}  val UAR {val_uar:.3f}"
        )
        if val_uar > best["uar"]:
            state = {k: v.detach().cpu().clone() for k, v in model.state_dict().items()}
            best = {"uar": val_uar, "epoch": epoch, "state": state}
        elif epoch - best["epoch"] >= settings.patience:
            break

    model.load_state_dict(best["state"])
    test_index = index["test"]
    predictions = predict(model, standardise(clean[test_index]), device)
    truth = labels[test_index].tolist()
    corpora = [clips[i].corpus for i in test_index.tolist()]
    test = {"all": scores(truth, predictions)}
    for corpus in CORPORA:
        keep = [i for i, name in enumerate(corpora) if name == corpus]
        test[corpus] = scores([truth[i] for i in keep], [predictions[i] for i in keep])

    results = {
        "variant": variant_name,
        **asdict(variant),
        "fold": fold,
        "seed": seed,
        "settings": asdict(settings),
        "labels": LABELS,
        "mean": mean,
        "std": std,
        "speakers": {
            part: sorted(f"{corpus}:{speaker}" for corpus, speaker in pairs)
            for part, pairs in parts.items()
        },
        "clips": {part: len(idx) for part, idx in index.items()},
        "best_epoch": best["epoch"],
        "val_uar": best["uar"],
        "test": test,
        "history": history,
        "minutes": round((time.time() - started) / 60, 1),
        "device": torch.cuda.get_device_name(0) if device.type == "cuda" else "cpu",
        "torch": torch.__version__,
    }
    return model, results


# The app's model


def save_model(model: nn.Module, results: dict) -> None:
    """Export the model and write its manifest, in backend/weights/ (docs/pipeline.md)."""
    config = FeatureConfig(mean=results["mean"], std=results["std"])
    model = model.cpu().eval()
    example = preprocess(torch.zeros(config.sample_rate), config)  # [1, 1, 64, 301]
    exported = torch.export.export(model, (example,))

    # The exported model must give the same answers as the trained one.
    check = torch.randn(4, 1, config.n_mels, example.shape[-1])
    with torch.inference_mode():
        expected = model(check)
        actual = torch.cat([exported.module()(clip[None]) for clip in check])
    if not torch.allclose(expected, actual, atol=1e-4):
        raise RuntimeError(
            "The exported model's logits differ from the trained model's."
        )

    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    torch.export.save(exported, MODEL_DIR / "model.pt2")
    test = results["test"]["all"]
    test_speakers = results["speakers"]["test"]
    n_cremad = sum(speaker.startswith("cremad:") for speaker in test_speakers)
    n_ravdess = len(test_speakers) - n_cremad
    write_manifest(
        MODEL_DIR,
        display_name="ResNet-18 (CREMA-D + RAVDESS)",
        languages=["en"],
        corpora=CORPORA,
        arch="ResNet-18",
        labels=LABELS,
        features=config,
        training="transfer",
        uar=round(test["uar"], 4),
        accuracy=round(test["accuracy"], 4),
        macro_f1=round(test["macro_f1"], 4),
        confusion=test["confusion"],
        evaluation=(
            f"Speaker-independent: {n_cremad} held-out CREMA-D actors and "
            f"{n_ravdess} held-out RAVDESS actors."
        ),
        test_speakers=len(test_speakers),
        pretrained_on="ImageNet-1k (torchvision ResNet18_Weights.IMAGENET1K_V1)",
        fold=results["fold"],
        seed=results["seed"],
        best_epoch=results["best_epoch"],
    )
    print(f"Saved {MODEL_DIR}")


def checkpoint_path(variant: str, fold: int, seed: int) -> Path:
    return CHECKPOINT_DIR / f"resnet18-{variant}-fold{fold}-seed{seed}.pt"


def results_path(variant: str, fold: int, seed: int) -> Path:
    return RESULTS_DIR / variant / f"fold{fold}-seed{seed}.json"


def export_again(seed: int) -> None:
    """Export the saved checkpoint of the app's model again, without training."""
    results = json.loads(results_path("main", APP_FOLD, seed).read_text())
    variant = VARIANTS["main"]
    model = ResNet18Emotion(
        len(LABELS),
        pretrained=False,  # the checkpoint holds every weight
        stretch_to=224 if variant.stretch else None,
        dropout=results["settings"]["dropout"],
    )
    state = torch.load(checkpoint_path("main", APP_FOLD, seed), weights_only=True)
    model.load_state_dict(state)
    save_model(model, results)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--fold", default="1", help='a fold from 1 to 6, or "all"')
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--variant", choices=VARIANTS, default="main")
    parser.add_argument("--max-epochs", type=int, default=Settings.max_epochs)
    parser.add_argument(
        "--save-model",
        action="store_true",
        help=f"export fold {APP_FOLD}'s model (main variant) to backend/weights/",
    )
    parser.add_argument(
        "--export-only",
        action="store_true",
        help="export the saved checkpoint of the app's model again, without training",
    )
    args = parser.parse_args()

    if args.export_only:
        export_again(args.seed)
        return

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    torch.backends.cudnn.benchmark = True  # faster, if not bit-for-bit repeatable
    settings = Settings(max_epochs=args.max_epochs)
    folds = range(1, N_FOLDS + 1) if args.fold == "all" else [int(args.fold)]
    for fold in folds:
        print(f"{args.variant}, fold {fold}, seed {args.seed}")
        model, results = train_run(fold, args.seed, args.variant, settings, device)
        test = results["test"]
        print(
            f"  test UAR {test['all']['uar']:.3f} (CREMA-D {test['cremad']['uar']:.3f}, "
            f"RAVDESS {test['ravdess']['uar']:.3f}), best epoch {results['best_epoch']}"
        )

        path = results_path(args.variant, fold, args.seed)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(results, indent=2) + "\n")
        CHECKPOINT_DIR.mkdir(parents=True, exist_ok=True)
        state = {k: v.cpu() for k, v in model.state_dict().items()}
        torch.save(state, checkpoint_path(args.variant, fold, args.seed))

        if args.save_model and args.variant == "main" and fold == APP_FOLD:
            save_model(model, results)


if __name__ == "__main__":
    main()
