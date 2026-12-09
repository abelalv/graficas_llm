"""Interfaz de línea de comandos de Foto LaTeX.

Uso típico::

    foto-latex foto.jpg                  # imprime el LaTeX
    foto-latex foto.jpg --json           # resultado estructurado
    foto-latex engines                   # motores disponibles
    foto-latex web                       # interfaz web local
    foto-latex eval data/samples/manifest.jsonl --out results/eval.json
"""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import cast

from foto_latex import __version__
from foto_latex.config import DEFAULT_ENGINE, Settings
from foto_latex.engines import describe_engines
from foto_latex.errors import FotoLatexError
from foto_latex.evaluation import evaluate_manifest
from foto_latex.pipeline import ImageToLatex

_SUBCOMMANDS = ("convert", "engines", "eval", "web")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="foto-latex",
        description="Convierte una foto de una fórmula en LaTeX, sin salir de tu equipo.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    subparsers = parser.add_subparsers(dest="command")

    convert = subparsers.add_parser("convert", help="Convierte una imagen a LaTeX")
    convert.add_argument("image", type=Path, help="Ruta de la foto (JPG, PNG, WEBP...)")
    convert.add_argument(
        "--engine",
        default=DEFAULT_ENGINE,
        help=f"Motor OCR (por defecto: {DEFAULT_ENGINE}). Ver 'foto-latex engines'.",
    )
    convert.add_argument(
        "--output",
        choices=("display", "inline", "raw"),
        default="display",
        help="Formato de salida (por defecto: display).",
    )
    convert.add_argument("--out", type=Path, help="Guarda el LaTeX en este archivo.")
    convert.add_argument("--json", action="store_true", help="Imprime un JSON con metadatos.")
    convert.add_argument(
        "--max-side",
        type=int,
        default=1600,
        help="Lado máximo de la imagen antes del OCR (por defecto: 1600).",
    )
    convert.add_argument(
        "--no-preprocess",
        action="store_true",
        help="No endereza, no convierte a grises y no ajusta el contraste.",
    )

    engines = subparsers.add_parser("engines", help="Lista los motores OCR")
    engines.add_argument("--all", action="store_true", help="Incluye el motor falso de pruebas.")

    evaluation = subparsers.add_parser("eval", help="Evalúa un manifiesto JSONL")
    evaluation.add_argument(
        "manifest", type=Path, help="Manifiesto JSONL con imágenes y referencias"
    )
    evaluation.add_argument("--engine", default=DEFAULT_ENGINE, help="Motor OCR a evaluar.")
    evaluation.add_argument("--limit", type=int, default=None, help="Procesa solo las N primeras.")
    evaluation.add_argument("--out", type=Path, help="Guarda el informe JSON en esta ruta.")
    evaluation.add_argument(
        "--max-cer",
        type=float,
        default=None,
        help="Código de salida 1 si el CER medio supera este umbral.",
    )

    web = subparsers.add_parser("web", help="Abre la interfaz web local")
    web.add_argument("--host", default="127.0.0.1", help="Interfaz de red (por defecto: local).")
    web.add_argument("--port", type=int, default=8000, help="Puerto (por defecto: 8000).")
    web.add_argument("--engine", default=DEFAULT_ENGINE, help="Motor OCR a usar en la web.")

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Punto de entrada de la CLI. Devuelve un código de salida."""
    raw = list(sys.argv[1:] if argv is None else argv)
    if raw and raw[0] not in _SUBCOMMANDS and not raw[0].startswith("-"):
        raw.insert(0, "convert")

    args = build_parser().parse_args(raw)
    command = args.command or "convert"

    try:
        if command == "engines":
            return _cmd_engines(include_fake=args.all)
        if command == "web":
            return _cmd_web(args)
        if command == "eval":
            return _cmd_eval(args)
        return _cmd_convert(args)
    except FotoLatexError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2
    except FileNotFoundError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2


def _cmd_convert(args: argparse.Namespace) -> int:
    settings = Settings(
        engine=args.engine,
        max_side=args.max_side,
        deskew=not args.no_preprocess,
        grayscale=not args.no_preprocess,
        autocontrast=not args.no_preprocess,
        margin=0 if args.no_preprocess else 24,
        output=args.output,
    )
    pipeline = ImageToLatex(settings=settings)
    result = pipeline.convert(args.image)

    if args.json:
        print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2))
    elif args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(result.output + "\n", encoding="utf-8")
        print(f"LaTeX guardado en {args.out} ({result.elapsed_s:.2f} s)", file=sys.stderr)
    else:
        print(result.output)

    for warning in result.warnings:
        print(f"Advertencia: {warning}", file=sys.stderr)
    return 0


def _cmd_engines(*, include_fake: bool) -> int:
    rows = describe_engines(include_fake=include_fake)
    print(f"{'MOTOR':<10} {'INSTALADO':<10} PAQUETE     DESCRIPCIÓN")
    for row in rows:
        installed = "sí" if row["installed"] else "no"
        package = row["package"] or "—"
        print(f"{row['name']:<10} {installed:<10} {package:<11} {row['notes']}")
    return 0


def _cmd_eval(args: argparse.Namespace) -> int:
    report = evaluate_manifest(args.manifest, engine=args.engine, limit=args.limit)
    summary = report["summary"]
    assert isinstance(summary, dict)
    print(
        f"Muestras: {summary['n_ok']}/{summary['n']} · "
        f"CER medio: {_fmt(summary['mean_cer'])} · "
        f"CER mediana: {_fmt(summary['median_cer'])} · "
        f"Exactas: {_fmt(summary['exact_match_rate'])} · "
        f"Equivalentes: {_fmt(summary['equivalent_rate'])} "
        f"({summary['n_equivalent']} comparables)"
    )

    failed = [item for item in cast(list[dict[str, object]], report["items"]) if item.get("error")]
    if failed:
        print(f"{len(failed)} muestra(s) con error:", file=sys.stderr)
        for item in failed[:10]:
            print(f"  - {item['id']}: {item['error']}", file=sys.stderr)

    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"Informe guardado en {args.out}", file=sys.stderr)

    mean_cer = summary["mean_cer"]
    if args.max_cer is not None and isinstance(mean_cer, float) and mean_cer > args.max_cer:
        print(f"Fallo: CER medio {mean_cer:.4f} > umbral {args.max_cer:.4f}", file=sys.stderr)
        return 1
    return 0


def _cmd_web(args: argparse.Namespace) -> int:
    import uvicorn

    from foto_latex.web.app import create_app

    app = create_app(engine_name=args.engine)
    print(f"Foto LaTeX en http://{args.host}:{args.port} (Ctrl+C para salir)")
    uvicorn.run(app, host=args.host, port=args.port, log_level="info")
    return 0


def _fmt(value: object) -> str:
    if value is None:
        return "—"
    if isinstance(value, float):
        return f"{value:.4f}"
    return str(value)


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
