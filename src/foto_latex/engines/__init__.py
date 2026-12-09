"""Registro de motores OCR disponibles.

Las importaciones son perezosas: importar ``foto_latex`` no arrastra torch ni
transformers, de modo que la CLI responde rápido incluso si el motor no está instalado.
"""

from __future__ import annotations

from foto_latex.engines.base import EngineInfo, LatexEngine, Prediction
from foto_latex.engines.fake import FakeEngine
from foto_latex.engines.pix2tex_engine import Pix2TexEngine
from foto_latex.engines.texify_engine import TexifyEngine
from foto_latex.engines.vlm import VlmEngine
from foto_latex.errors import UnknownEngineError

__all__ = [
    "DEFAULT_ENGINE",
    "EngineInfo",
    "FakeEngine",
    "LatexEngine",
    "Prediction",
    "VlmEngine",
    "describe_engines",
    "get_engine",
]

DEFAULT_ENGINE = "pix2tex"

_FACTORIES: dict[str, type] = {
    "pix2tex": Pix2TexEngine,
    "texify": TexifyEngine,
    "vlm": VlmEngine,
    "fake": FakeEngine,
}

_INFOS: dict[str, EngineInfo] = {
    "pix2tex": Pix2TexEngine.info,
    "texify": TexifyEngine.info,
    "vlm": VlmEngine.info,
    "fake": FakeEngine.info,
}

# Motores evaluados y descartados para este hardware.
_PLANNED: dict[str, str] = {
    "nougat": (
        "Nougat ligero fue descartado: requiere un transformer grande y es demasiado "
        "lento en CPU. Si tienes GPU, se puede añadir como adaptador opcional."
    ),
}


def engine_names(*, include_fake: bool = False) -> list[str]:
    """Nombres de motores implementados, en orden estable."""
    names = ["pix2tex", "texify", "vlm"]
    if include_fake:
        names.append("fake")
    return names


def get_engine(name: str | None = None, **kwargs: object) -> LatexEngine:
    """Crea un motor por nombre. No carga los pesos (eso ocurre en ``load()``).

    Raises:
        UnknownEngineError: si el motor no existe. Si está documentado pero no
            implementado (p. ej. ``nougat``), el mensaje explica por qué.
    """
    resolved = (name or DEFAULT_ENGINE).strip().lower()
    factory = _FACTORIES.get(resolved)
    if factory is None:
        detail = _PLANNED.get(resolved, "")
        available = engine_names(include_fake=True)
        error = UnknownEngineError(resolved, available)
        if detail:
            error.args = (f"{error.args[0]} {detail}",)
        raise error
    return factory(**kwargs)


def describe_engines(*, include_fake: bool = False) -> list[dict[str, object]]:
    """Tabla de motores con su disponibilidad real en este entorno."""
    rows: list[dict[str, object]] = []
    for name in engine_names(include_fake=include_fake):
        engine = get_engine(name)
        info = _INFOS[name]
        rows.append(
            {
                "name": info.name,
                "display_name": info.display_name,
                "package": info.package,
                "installed": engine.is_available(),
                "notes": info.notes,
            }
        )
    return rows
