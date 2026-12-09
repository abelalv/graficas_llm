"""Pipeline foto → LaTeX: preprocesado, inferencia, limpieza y validación."""

from __future__ import annotations

from dataclasses import dataclass
from time import perf_counter

from foto_latex.config import OutputMode, Settings
from foto_latex.engines import LatexEngine, get_engine
from foto_latex.errors import EmptyResultError
from foto_latex.postprocess import clean_latex, format_output, validate_latex
from foto_latex.preprocess import ImageSource, load_image, prepare_image


@dataclass(frozen=True, slots=True)
class ConversionResult:
    """Resultado completo de una conversión, listo para imprimir o serializar."""

    latex: str
    output: str
    engine: str
    elapsed_s: float
    image_size: tuple[int, int]
    warnings: tuple[str, ...] = ()

    def to_dict(self) -> dict[str, object]:
        """Representación JSON-friendly (sin objetos PIL ni numpy)."""
        return {
            "latex": self.latex,
            "output": self.output,
            "engine": self.engine,
            "elapsed_s": round(self.elapsed_s, 3),
            "image_size": list(self.image_size),
            "warnings": list(self.warnings),
        }


class ImageToLatex:
    """Orquesta el pipeline; reutilizable entre peticiones (carga los pesos una vez)."""

    def __init__(
        self,
        engine: LatexEngine | str | None = None,
        settings: Settings | None = None,
    ) -> None:
        if settings is None:
            settings = Settings()
        if engine is None:
            engine = settings.engine
        if isinstance(engine, str):
            engine = get_engine(engine)
        self.engine: LatexEngine = engine
        self.settings = settings

    def convert(self, source: ImageSource, *, output: OutputMode | None = None) -> ConversionResult:
        """Convierte una ruta, bytes o imagen PIL en LaTeX.

        Raises:
            InvalidImageError: si la fuente no es una imagen legible.
            MissingDependencyError: si el motor elegido no está instalado.
            EmptyResultError: si el motor no devuelve texto.
        """
        start = perf_counter()
        image = load_image(source)
        prepared = prepare_image(image, self.settings)
        prediction = self.engine.predict(prepared)

        latex = clean_latex(prediction.latex)
        if not latex:
            raise EmptyResultError(
                "El motor no reconoció ninguna fórmula. Prueba con mejor luz, "
                "encuadra solo la expresión o acerca la cámara."
            )

        output_mode = output or self.settings.output
        return ConversionResult(
            latex=latex,
            output=format_output(latex, output_mode),
            engine=self.engine.info.name,
            elapsed_s=perf_counter() - start,
            image_size=image.size,
            warnings=tuple(validate_latex(latex)),
        )
