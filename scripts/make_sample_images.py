"""Genera imágenes sintéticas para probar y evaluar el pipeline foto → LaTeX.

No necesita una instalación de LaTeX: usa el motor mathtext de Matplotlib.
Las imágenes son deterministas y se publican como datos sintéticos (CC0).

Uso::

    uv run python scripts/make_sample_images.py
    uv run python scripts/make_sample_images.py --out data/samples
"""

from __future__ import annotations

import argparse
import io
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # backend sin ventana: reproducible en servidores y CI
import matplotlib.pyplot as plt
from PIL import Image, ImageEnhance, ImageFilter

FORMULAS = [
    ("lineal", r"\frac{1}{2}x^{2} + 3x - 5 = 0"),
    ("fraccion", r"y = \frac{x + 1}{x - 2}"),
    ("integral", r"\int_{0}^{1} x^{2}\,dx = \frac{1}{3}"),
    ("sistema", r"2x + y = 7, \quad x - y = 2"),
]


def render(latex: str, fontsize: int = 30) -> Image.Image:
    """Renderiza una fórmula a PNG blanco usando mathtext."""
    figure = plt.figure(figsize=(6, 1.6), dpi=200)
    figure.text(0.5, 0.5, f"${latex}$", ha="center", va="center", fontsize=fontsize)
    buffer = io.BytesIO()
    figure.savefig(buffer, format="png", facecolor="white", bbox_inches="tight", pad_inches=0.25)
    plt.close(figure)
    buffer.seek(0)
    with Image.open(buffer) as image:
        return image.convert("RGB")


def variants(image: Image.Image) -> dict[str, Image.Image]:
    """Condiciones típicas de una foto de cuaderno."""
    return {
        "limpia": image,
        "rotada": image.rotate(4.0, resample=Image.Resampling.BICUBIC, fillcolor="white"),
        "bajo_contraste": ImageEnhance.Contrast(image).enhance(0.35),
        "borrosa": image.filter(ImageFilter.GaussianBlur(radius=1.6)),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("data/samples"))
    parser.add_argument("--demo", type=Path, default=Path("docs/assets/ejemplo.png"))
    args = parser.parse_args()

    args.out.mkdir(parents=True, exist_ok=True)
    records: list[dict[str, str]] = []

    for name, latex in FORMULAS:
        base = render(latex)
        for condition, image in variants(base).items():
            filename = f"{name}-{condition}.png"
            image.save(args.out / filename)
            records.append(
                {
                    "id": f"{name}-{condition}",
                    "image": filename,
                    "latex": latex,
                    "source": "sintética (matplotlib mathtext)",
                    "split": "test",
                    "notes": f"condición: {condition}",
                }
            )

    manifest = args.out / "manifest.jsonl"
    lines = [json.dumps(record, ensure_ascii=False) for record in records]
    manifest.write_text("\n".join(lines) + "\n", encoding="utf-8")

    args.demo.parent.mkdir(parents=True, exist_ok=True)
    render(FORMULAS[0][1]).save(args.demo)

    print(f"{len(records)} imágenes en {args.out} · manifiesto: {manifest}")
    print(f"Demostración: {args.demo}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
