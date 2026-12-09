"""Ejecución de la evaluación y generación del informe JSON.

El informe guarda el motor, la versión del paquete, la configuración y el resultado
por muestra, de modo que un experimento se pueda repetir y comparar.
"""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

from foto_latex import __version__
from foto_latex.config import Settings
from foto_latex.errors import FotoLatexError
from foto_latex.evaluation.dataset import EvalItem, load_manifest
from foto_latex.evaluation.equivalence import are_equivalent
from foto_latex.evaluation.metrics import character_error_rate, exact_match, summarize
from foto_latex.pipeline import ImageToLatex
from foto_latex.postprocess import normalize_for_comparison


def evaluate_manifest(
    manifest_path: str | Path,
    *,
    engine: str = "pix2tex",
    settings: Settings | None = None,
    limit: int | None = None,
) -> dict[str, object]:
    """Convierte cada imagen del manifiesto y calcula CER y coincidencia exacta."""
    items = load_manifest(manifest_path)
    if limit is not None:
        items = items[:limit]

    pipeline = ImageToLatex(engine=engine, settings=settings)
    results: list[dict[str, object]] = []

    for item in items:
        results.append(_evaluate_item(pipeline, item))

    report: dict[str, object] = {
        "generated_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "package_version": __version__,
        "engine": pipeline.engine.info.name,
        "manifest": str(Path(manifest_path).expanduser().resolve()),
        "settings": {
            "max_side": pipeline.settings.max_side,
            "min_side": pipeline.settings.min_side,
            "margin": pipeline.settings.margin,
            "grayscale": pipeline.settings.grayscale,
            "autocontrast": pipeline.settings.autocontrast,
            "deskew": pipeline.settings.deskew,
        },
        "summary": {},
        "items": results,
    }
    report["summary"] = summarize(results)
    return report


def _evaluate_item(pipeline: ImageToLatex, item: EvalItem) -> dict[str, object]:
    reference = normalize_for_comparison(item.latex)
    try:
        conversion = pipeline.convert(item.image)
    except FotoLatexError as exc:
        return {
            "id": item.id,
            "image": str(item.image),
            "reference": reference,
            "hypothesis": "",
            "cer": None,
            "exact": False,
            "equivalent": None,
            "elapsed_s": None,
            "warnings": [],
            "error": str(exc),
        }

    hypothesis = normalize_for_comparison(conversion.latex)
    return {
        "id": item.id,
        "image": str(item.image),
        "reference": reference,
        "hypothesis": hypothesis,
        "cer": round(character_error_rate(reference, hypothesis), 4),
        "exact": exact_match(reference, hypothesis),
        "equivalent": are_equivalent(item.latex, conversion.latex),
        "elapsed_s": round(conversion.elapsed_s, 3),
        "warnings": list(conversion.warnings),
        "error": None,
    }
