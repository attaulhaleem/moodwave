"""Checks that every PyTorch package in the lock file comes from PyTorch's CPU index."""

import tomllib
from pathlib import Path

LOCK_FILE = Path(__file__).resolve().parents[2] / "uv.lock"  # at the repo root
CPU_INDEX = "https://download.pytorch.org/whl/cpu"

# On Linux, PyPI's builds of these need PyPI's CUDA torch, and fail to import next to the CPU one.
PYTORCH_PACKAGES = ["torch", "torchaudio", "torchvision"]


def test_pytorch_packages_come_from_the_cpu_index():
    with LOCK_FILE.open("rb") as file:
        lock = tomllib.load(file)

    for package in lock["package"]:
        name = package["name"]
        if name not in PYTORCH_PACKAGES:
            continue

        source = package["source"].get("registry")
        assert source == CPU_INDEX, (
            f"{name} comes from {source}, not from PyTorch's CPU index. "
            f'Add {name} = {{ index = "pytorch-cpu" }} under [tool.uv.sources] '
            "in the root pyproject.toml, then run uv lock."
        )
