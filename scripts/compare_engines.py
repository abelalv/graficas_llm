"""Compara predicciones de varios motores sobre el mismo manifiesto.

Entrada: uno o más JSON generados por ``scripts/predict_manifest.py`` y el manifiesto
de referencias. Salida: tabla Markdown con CER, coincidencia exacta, equivalencia
simbólica, latencia y memoria.

Uso::

    uv run python scripts/compare_engines.py \
        results/pred-pix2tex.json results/pred-texify.json results/pred-vlm.json \
        --manifest data/samples/manifest.jsonl --out docs/comparacion-motores.md
"""

from __future__ import annotations

import argparse
import json
import statistics
from pathlib import Path

from foto_latex.evaluation.dataset import load_manifest
from foto_latex.evaluation.equivalence import are_equivalent
from foto_latex.evaluation.metrics import character_error_rate, exact_match
from foto_latex.postprocess import normalize_for_comparison


def score(
    report: dict[str, object],
    references: dict[str, str],
    timing: dict[str, object] | None = None,
) -> dict[str, object]:
    items = report["items"]
    assert isinstance(items, list)
    cers: list[float] = []
    exact_flags: list[bool] = []
    equivalents: list[bool] = []
    latencies: list[float] = []
    errors = 0

    for item in items:
        if item.get("error"):
            errors += 1
            continue
        reference = references.get(str(item["id"]))
        if reference is None:
            continue
        hypothesis = str(item.get("raw_latex") or item.get("latex") or "")
        normalized_ref = normalize_for_comparison(reference)
        normalized_hyp = normalize_for_comparison(hypothesis)
        cers.append(character_error_rate(normalized_ref, normalized_hyp))
        exact_flags.append(exact_match(normalized_ref, normalized_hyp))
        equivalent = are_equivalent(reference, hypothesis)
        if equivalent is not None:
            equivalents.append(equivalent)
        if isinstance(item.get("elapsed_s"), float | int):
            latencies.append(float(item["elapsed_s"]))

    timing_source = timing or report
    return {
        "engine": report.get("engine"),
        "model": report.get("model"),
        "n": len(items),
        "errors": errors,
        "mean_cer": round(statistics.fmean(cers), 4) if cers else None,
        "exact_rate": round(sum(exact_flags) / len(exact_flags), 4) if exact_flags else None,
        "equivalent_rate": round(sum(equivalents) / len(equivalents), 4) if equivalents else None,
        "n_equivalent": len(equivalents),
        "cold_s": timing_source.get("cold_s"),
        "warm_mean_s": timing_source.get("warm_mean_s"),
        "mean_latency_s": round(statistics.fmean(latencies), 2) if latencies else None,
        "median_latency_s": round(statistics.median(latencies), 2) if latencies else None,
        "peak_rss_mb": timing_source.get("peak_rss_mb") or report.get("peak_rss_mb"),
        "within_budget": timing_source.get("within_budget"),
    }


def render(rows: list[dict[str, object]], hardware: str, timing_note: str = "") -> str:
    lines = [
        "# Comparación de motores foto → LaTeX",
        "",
        f"Hardware: {hardware}",
        "",
        "Motores: `pix2tex` en el entorno principal; `texify` y `vlm` en `tools/compare/`.",
        "Preprocesado idéntico para los tres (EXIF, enderezado, grises, autocontraste, "
        "1600 px, margen 24 px).",
        "",
        "| Motor | Modelo | n | Errores | CER medio | Exactas | Equivalentes | "
        "1.ª (carga) | Media en caliente | RSS pico | ¿Cabe en 8 GB? |",
        "|-------|--------|---|---------|-----------|---------|--------------|"
        "------------|-------------------|-----------|----------------|",
    ]
    for row in rows:
        model = row["model"] or "—"
        budget = row["within_budget"]
        budget_text = "—" if budget is None else ("sí" if budget else "no")
        lines.append(
            f"| **{row['engine']}** | `{model}` | {row['n']} | {row['errors']} | "
            f"{_fmt(row['mean_cer'])} | {_fmt(row['exact_rate'])} | "
            f"{_fmt(row['equivalent_rate'])} ({row['n_equivalent']}) | "
            f"{_fmt(row['cold_s'], ' s')} | {_fmt(row['warm_mean_s'], ' s')} | "
            f"{_fmt(row['peak_rss_mb'], ' MB')} | {budget_text} |"
        )
    lines.append("")
    lines.append(
        "CER y equivalencia se calculan sobre la misma normalización; la equivalencia usa "
        "SymPy y solo cuenta las muestras que ambos lados pueden interpretar."
    )
    lines.append("")
    lines.append(
        "**Limitación principal:** las imágenes son fórmulas renderizadas (matplotlib), no "
        "letra manuscrita. Un buen resultado aquí no garantiza un buen resultado en "
        "cuadernos reales; ver `protocolo-fotos-reales.md`."
    )
    lines.append("")
    lines.append("## Reproducir")
    lines.append("")
    lines.append("```bash")
    lines.append("make samples")
    lines.append(
        "uv run python scripts/predict_manifest.py data/samples/manifest.jsonl "
        "--engine pix2tex --out results/pred-pix2tex.json"
    )
    lines.append(
        "uv run --project tools/compare python scripts/predict_manifest.py "
        "data/samples/manifest.jsonl --engine texify --out results/pred-texify.json"
    )
    lines.append(
        "uv run --project tools/compare python scripts/predict_manifest.py "
        "data/samples/manifest.jsonl --engine vlm --out results/pred-vlm.json"
    )
    lines.append("# Latencia y RSS con el perfil 8 GB / 4 núcleos (repetir por motor)")
    lines.append(
        "systemd-run --user --scope -p MemoryMax=8G -p CPUQuota=400% -- uv run python "
        "scripts/predict_manifest.py data/samples/manifest.jsonl --engine pix2tex "
        "--limit 4 --memory-budget-mb 8192 --out results/bench-pix2tex.json"
    )
    lines.append("uv run python scripts/compare_engines.py results/pred-*.json ...")
    lines.append("```")
    if timing_note:
        lines.append("")
        lines.append(timing_note)
    return "\n".join(lines) + "\n"


def _fmt(value: object, suffix: str = "") -> str:
    if value is None:
        return "—"
    if isinstance(value, float):
        return f"{value:.2f}{suffix}"
    return f"{value}{suffix}"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reports", nargs="+", type=Path)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument(
        "--timing",
        nargs="*",
        type=Path,
        default=[],
        help="Informes de latencia aislada (scripts/predict_manifest.py --limit N).",
    )
    parser.add_argument("--out", type=Path, default=None)
    parser.add_argument(
        "--hardware",
        default="CPU de 12 hilos, 14 GB de RAM, sin GPU (medición local)",
    )
    args = parser.parse_args()

    references = {item.id: item.latex for item in load_manifest(args.manifest)}
    timings = {
        report["engine"]: report
        for report in (json.loads(path.read_text(encoding="utf-8")) for path in args.timing)
    }
    rows = []
    for path in args.reports:
        report = json.loads(path.read_text(encoding="utf-8"))
        rows.append(score(report, references, timings.get(report.get("engine"))))

    note = (
        "Latencia y RSS provienen de una corrida aislada con `--limit 4` para evitar "
        "contención de CPU entre motores; CER y equivalencia usan el manifiesto completo."
        if timings
        else ""
    )
    table = render(rows, args.hardware, note)
    print(table)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(table, encoding="utf-8")
        print(f"Tabla guardada en {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
