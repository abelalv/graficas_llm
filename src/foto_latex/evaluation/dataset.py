"""Manifiestos de evaluación (JSON Lines).

Cada línea describe una imagen y su LaTeX de referencia::

    {"id": "cuaderno-001", "image": "samples/clean.png",
     "latex": "\\\\frac{1}{2}x^2+3x-5=0", "source": "sintética", "split": "test"}

Las rutas de ``image`` son relativas a la carpeta del manifiesto.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

_REQUIRED_KEYS = ("id", "image", "latex")


@dataclass(frozen=True, slots=True)
class EvalItem:
    """Una muestra del conjunto de evaluación."""

    id: str
    image: Path
    latex: str
    source: str = ""
    split: str = "test"
    notes: str = ""


def load_manifest(path: str | Path) -> list[EvalItem]:
    """Carga y valida un manifiesto JSONL.

    Raises:
        FileNotFoundError: si el manifiesto no existe.
        ValueError: si una línea no es JSON válido o le faltan campos.
    """
    manifest_path = Path(path).expanduser()
    if not manifest_path.is_file():
        raise FileNotFoundError(f"No existe el manifiesto: {manifest_path}")

    base = manifest_path.parent
    items: list[EvalItem] = []
    for line_number, raw in enumerate(manifest_path.read_text(encoding="utf-8").splitlines(), 1):
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        try:
            record = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise ValueError(f"{manifest_path}:{line_number}: JSON inválido ({exc})") from exc
        missing = [key for key in _REQUIRED_KEYS if key not in record]
        if missing:
            raise ValueError(f"{manifest_path}:{line_number}: faltan campos {', '.join(missing)}")
        items.append(
            EvalItem(
                id=str(record["id"]),
                image=(base / str(record["image"])).resolve(),
                latex=str(record["latex"]),
                source=str(record.get("source", "")),
                split=str(record.get("split", "test")),
                notes=str(record.get("notes", "")),
            )
        )
    if not items:
        raise ValueError(f"El manifiesto está vacío: {manifest_path}")
    return items
