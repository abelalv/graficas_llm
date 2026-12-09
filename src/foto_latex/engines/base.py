"""Interfaz común de los motores de reconocimiento de fórmulas.

Todos los motores implementan el mismo protocolo, de modo que la CLI, la web y la
evaluación no dependen de un modelo concreto.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol, runtime_checkable

from PIL import Image


@dataclass(frozen=True, slots=True)
class EngineInfo:
    """Metadatos que se muestran en ``foto-latex engines`` y en la web."""

    name: str
    display_name: str
    package: str
    notes: str
    installed_check: bool = True


@dataclass(frozen=True, slots=True)
class Prediction:
    """Resultado de un motor para una imagen."""

    latex: str
    confidence: float | None = None
    extra: dict[str, object] = field(default_factory=dict)


@runtime_checkable
class LatexEngine(Protocol):
    """Contrato mínimo de un motor foto → LaTeX."""

    info: EngineInfo

    def is_available(self) -> bool:
        """``True`` si el paquete del motor está instalado en el entorno."""

    def load(self) -> None:
        """Carga los pesos en memoria (idempotente)."""

    def predict(self, image: Image.Image) -> Prediction:
        """Devuelve el LaTeX reconocido para ``image`` (ya preprocesada)."""

    def unload(self) -> None:
        """Libera los pesos para devolver la memoria al sistema."""
