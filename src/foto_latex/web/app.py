"""API web local de Foto LaTeX (FastAPI).

La web es un envoltorio fino del mismo pipeline que usa la CLI: no hay servicios
externos ni telemetría. Todo se procesa en el equipo donde corre el servidor.
"""

from __future__ import annotations

from pathlib import Path
from typing import Annotated, Literal

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse, JSONResponse

from foto_latex import __version__
from foto_latex.config import Settings
from foto_latex.engines import LatexEngine, describe_engines, get_engine
from foto_latex.errors import EmptyResultError, FotoLatexError, InvalidImageError
from foto_latex.pipeline import ImageToLatex

MAX_UPLOAD_BYTES = 15 * 1024 * 1024
STATIC_DIR = Path(__file__).parent / "static"


def create_app(
    engine_name: str | None = None,
    *,
    engine: LatexEngine | None = None,
    settings: Settings | None = None,
) -> FastAPI:
    """Construye la aplicación. ``engine`` permite inyectar un motor falso en tests."""
    pipeline = ImageToLatex(engine=engine or get_engine(engine_name), settings=settings)
    app = FastAPI(
        title="Foto LaTeX",
        version=__version__,
        description="Convierte fotos de fórmulas en LaTeX sin salir de tu equipo.",
    )

    @app.get("/", include_in_schema=False)
    def index() -> FileResponse:
        return FileResponse(STATIC_DIR / "index.html")

    @app.get("/healthz")
    def health() -> dict[str, str]:
        return {"status": "ok", "version": __version__, "engine": pipeline.engine.info.name}

    @app.get("/api/engines")
    def engines() -> dict[str, object]:
        return {"engines": describe_engines()}

    @app.post("/api/convert")
    async def convert(
        file: Annotated[UploadFile, File()],
        output: Annotated[Literal["display", "inline", "raw"], Form()] = "display",
    ) -> JSONResponse:
        data = await file.read()
        if not data:
            raise HTTPException(status_code=400, detail="El archivo está vacío.")
        if len(data) > MAX_UPLOAD_BYTES:
            raise HTTPException(
                status_code=413,
                detail=f"La imagen supera el límite de {MAX_UPLOAD_BYTES // (1024 * 1024)} MB.",
            )
        try:
            result = pipeline.convert(data, output=output)
        except InvalidImageError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        except EmptyResultError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc
        except FotoLatexError as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc
        return JSONResponse(result.to_dict())

    return app


app = create_app()
