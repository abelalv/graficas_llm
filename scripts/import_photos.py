"""Importa fotos reales anotadas a ``data/raw/fotos/`` y genera su manifiesto.

Las anotaciones van en un CSV con cabecera::

    file,latex,split,notes
    alumno-001.jpg,\\frac{1}{2}x^2+3x-5=0,test,cuaderno cuadriculado
    alumno-002.jpg,x^2-4=0,train,

El script no inventa etiquetas: si falta el LaTeX, la fila se rechaza. Copia las
imágenes con nombres anónimos (``foto-0001.jpg``), calcula SHA-256 para detectar
duplicados y escribe ``manifest.jsonl`` en la misma carpeta (ignorada por Git).

Uso::

    uv run python scripts/import_photos.py --src ~/fotos --annotations etiquetas.csv
    uv run foto-latex eval data/raw/fotos/manifest.jsonl --out results/reales.json
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import shutil
import sys
from pathlib import Path

from PIL import Image

SPLITS = {"train", "val", "test"}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--src", type=Path, required=True, help="Carpeta con las fotos.")
    parser.add_argument("--annotations", type=Path, required=True, help="CSV de etiquetas.")
    parser.add_argument("--out", type=Path, default=Path("data/raw/fotos"))
    parser.add_argument("--force", action="store_true", help="Sobrescribe la salida.")
    args = parser.parse_args()

    if not args.src.is_dir():
        print(f"Error: no existe la carpeta {args.src}", file=sys.stderr)
        return 2
    if not args.annotations.is_file():
        print(f"Error: no existe el CSV {args.annotations}", file=sys.stderr)
        return 2
    if args.out.exists() and any(args.out.iterdir()) and not args.force:
        print(f"Error: {args.out} no está vacía; usa --force para reemplazarla.", file=sys.stderr)
        return 2
    args.out.mkdir(parents=True, exist_ok=True)

    seen_hashes: dict[str, str] = {}
    records: list[dict[str, str]] = []
    rejected: list[str] = []

    with args.annotations.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        required = {"file", "latex"}
        if not required.issubset(reader.fieldnames or set()):
            print(f"Error: el CSV debe tener columnas {sorted(required)}", file=sys.stderr)
            return 2

        for line_number, row in enumerate(reader, start=2):
            source_path = args.src / row["file"].strip()
            latex = (row.get("latex") or "").strip()
            split = (row.get("split") or "test").strip().lower()
            if not source_path.is_file():
                rejected.append(f"línea {line_number}: no existe {source_path}")
                continue
            if not latex:
                rejected.append(f"línea {line_number}: falta el LaTeX de referencia")
                continue
            if split not in SPLITS:
                rejected.append(f"línea {line_number}: split inválido '{split}'")
                continue
            try:
                with Image.open(source_path) as image:
                    image.verify()
            except Exception:
                rejected.append(f"línea {line_number}: {source_path.name} no es una imagen válida")
                continue

            digest = sha256(source_path)
            if digest in seen_hashes:
                rejected.append(
                    f"línea {line_number}: duplicado de {seen_hashes[digest]} ({source_path.name})"
                )
                continue

            index = len(records) + 1
            destination = args.out / f"foto-{index:04d}{source_path.suffix.lower()}"
            shutil.copy2(source_path, destination)
            seen_hashes[digest] = source_path.name
            records.append(
                {
                    "id": f"foto-{index:04d}",
                    "image": destination.name,
                    "latex": latex,
                    "source": (row.get("source") or "").strip(),
                    "split": split,
                    "notes": (row.get("notes") or "").strip(),
                }
            )

    if not records:
        print("Error: no se importó ninguna foto.", file=sys.stderr)
        return 1

    manifest = args.out / "manifest.jsonl"
    manifest.write_text(
        "\n".join(json.dumps(record, ensure_ascii=False) for record in records) + "\n",
        encoding="utf-8",
    )

    counts = {split: sum(1 for r in records if r["split"] == split) for split in sorted(SPLITS)}
    print(f"{len(records)} fotos importadas en {args.out}")
    print(f"Manifiesto: {manifest}")
    print(f"Reparto: {counts}")
    if rejected:
        print(f"{len(rejected)} fila(s) rechazada(s):", file=sys.stderr)
        for reason in rejected:
            print(f"  - {reason}", file=sys.stderr)
    print(f"Siguiente paso: uv run foto-latex eval {manifest} --out results/reales.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
