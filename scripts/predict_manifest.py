"""Genera predicciones de un motor para un manifiesto, con tiempos y memoria.

Sirve para comparar motores en el **mismo** conjunto de imágenes::

    uv run python scripts/predict_manifest.py --engine pix2tex --out results/pred-pix2tex.json
    /tmp/texify-compare/.venv/bin/python scripts/predict_manifest.py --engine texify \\
        --out results/pred-texify.json

Cada informe guarda motor, modelo (si aplica), hardware, RSS máximo y una fila por
imagen con el LaTeX reconocido y su latencia.
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import resource
import statistics
from datetime import UTC, datetime
from pathlib import Path

from foto_latex import __version__
from foto_latex.config import Settings
from foto_latex.engines import get_engine
from foto_latex.evaluation.dataset import load_manifest
from foto_latex.pipeline import ImageToLatex


def peak_rss_mb() -> float:
    """RSS máximo del proceso en MB (Linux/macOS: ``ru_maxrss`` está en KB)."""
    return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--engine", default="pix2tex")
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--max-side", type=int, default=1600)
    parser.add_argument(
        "--memory-budget-mb",
        type=int,
        default=8192,
        help="Presupuesto de RAM para el veredicto (por defecto: 8 GB).",
    )
    args = parser.parse_args()

    items = load_manifest(args.manifest)
    if args.limit is not None:
        items = items[: args.limit]

    engine = get_engine(args.engine)
    pipeline = ImageToLatex(
        engine=engine,
        settings=Settings(engine=args.engine, max_side=args.max_side),
    )

    rows: list[dict[str, object]] = []
    for index, item in enumerate(items, start=1):
        try:
            result = pipeline.convert(item.image)
            rows.append(
                {
                    "id": item.id,
                    "latex": result.output,
                    "raw_latex": result.latex,
                    "elapsed_s": round(result.elapsed_s, 3),
                    "warnings": list(result.warnings),
                    "error": None,
                }
            )
        except Exception as exc:  # el informe debe sobrevivir a una muestra rota
            rows.append(
                {
                    "id": item.id,
                    "latex": "",
                    "raw_latex": "",
                    "elapsed_s": None,
                    "warnings": [],
                    "error": f"{type(exc).__name__}: {exc}",
                }
            )
        print(f"[{index}/{len(items)}] {item.id}", flush=True)

    report = {
        "generated_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "package_version": __version__,
        "engine": args.engine,
        "model": getattr(engine, "model_id", None) or engine.info.display_name,
        "platform": platform.platform(),
        "python": platform.python_version(),
        "cpu_count": os.cpu_count(),
        "peak_rss_mb": peak_rss_mb(),
        "memory_budget_mb": args.memory_budget_mb,
        "items": rows,
    }
    timings = [row["elapsed_s"] for row in rows if isinstance(row["elapsed_s"], float | int)]
    report["cold_s"] = timings[0] if timings else None
    report["warm_mean_s"] = round(statistics.fmean(timings[1:]), 3) if len(timings) > 1 else None
    report["within_budget"] = report["peak_rss_mb"] <= args.memory_budget_mb
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(
        f"Predicciones en {args.out} · RSS pico {report['peak_rss_mb']} MB "
        f"· presupuesto {args.memory_budget_mb} MB "
        f"· {'cabe' if report['within_budget'] else 'excede'}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
