"""Errores del dominio de Foto LaTeX.

Se separan de los errores genéricos para que la CLI y la API web puedan traducirlos
a mensajes accionables (qué instalar, qué foto volver a tomar) sin filtrar trazas.
"""

from __future__ import annotations


class FotoLatexError(Exception):
    """Error base de Foto LaTeX."""


class MissingDependencyError(FotoLatexError):
    """El motor solicitado no está instalado en el entorno."""

    def __init__(self, engine: str, package: str, hint: str) -> None:
        self.engine = engine
        self.package = package
        self.hint = hint
        super().__init__(f"El motor '{engine}' requiere el paquete '{package}'. {hint}")


class UnknownEngineError(FotoLatexError):
    """El nombre del motor no existe en el registro."""

    def __init__(self, name: str, available: list[str]) -> None:
        self.name = name
        self.available = available
        super().__init__(
            f"Motor desconocido: '{name}'. Disponibles: {', '.join(available) or '(ninguno)'}."
        )


class InvalidImageError(FotoLatexError):
    """El archivo recibido no es una imagen que se pueda leer."""


class EmptyResultError(FotoLatexError):
    """El motor no devolvió ninguna fórmula reconocible."""
