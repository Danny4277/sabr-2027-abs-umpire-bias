"""Small, shared plotting helpers so every notebook's figures look alike."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt

from sliderlab import config

BLUE, ORANGE, GREY, GREEN = "#2a6fbb", "#e07b39", "#8a8f98", "#3a9d6e"


def style() -> None:
    plt.rcParams.update(
        {
            "figure.dpi": 110,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.grid": True,
            "grid.alpha": 0.25,
            "axes.titleweight": "bold",
            "font.size": 10,
        }
    )


def save(fig, name: str) -> Path:
    """Save a figure under reports/figures and return its path."""
    config.FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    path = config.FIGURES_DIR / f"{name}.png"
    fig.savefig(path, dpi=160, bbox_inches="tight")
    return path
