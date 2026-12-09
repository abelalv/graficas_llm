# AGENTS — Foto LaTeX

> Contexto del proyecto para sesiones con asistentes LLM (OpenCode, Antigravity,
> GitHub Copilot CLI, Claude Code, etc.). Trackeado al repositorio.

## Proyecto

Prototipo local foto → LaTeX con OCR especializado en fórmulas, pensado para computadores de pocos recursos.

> 📘 La verdad técnica central —propósito, stack, estructura, convenciones, decisiones y
> flujo de trabajo— vive en [`CONSTITUTION.md`](./CONSTITUTION.md). **Léela antes de
> operar.** Ante cualquier cambio arquitectónico, tecnológico o de proceso, actualízala
> en el mismo commit.

---

## Flujo Diario (commit + push)

```bash
# 1. Ver cambios
git status

# 2. Verificación completa (lint + formato + pruebas)
make check

# 3. Agregar y commitear (los hooks de pre-commit se ejecutan solos)
git add -A
git commit -m "tipo: mensaje descriptivo"

# 4. Subir a GitHub
git push
```

**Convención de commits:** [Conventional Commits](https://www.conventionalcommits.org/):

- `feat:` — nueva funcionalidad
- `fix:` — corrección de bug
- `docs:` — documentación
- `refactor:` — refactorización
- `style:` — formato, linting (sin cambio de lógica)
- `test:` — pruebas
- `chore:` — mantenimiento o configuración

---

## Comandos del proyecto (`make`)

```bash
make help      # lista los objetivos disponibles
make dev       # entorno + motor pix2tex + hooks de pre-commit
make check     # lint + formato + tipos + pruebas (sin descargar modelos)
make lint      # Ruff (lint)
make format    # Ruff (formato)
make test      # pytest
make setup-model # descarga los pesos de pix2tex (~300 MB)
make samples   # genera imágenes sintéticas en data/samples/
make web       # interfaz web local en http://127.0.0.1:8000
make read IMG=ruta/foto.jpg
make eval      # CER + equivalencia + latencia sobre el manifiesto
make bench     # latencia y RSS pico contra un presupuesto de 8 GB
make compare   # tabla comparativa pix2tex / texify / vlm
make import-photos PHOTOS_SRC=... PHOTOS_CSV=...
make notebooks # kernel de Jupyter del proyecto
```

> ⚠️ **Regla dura:** toda gestión de dependencias y entornos pasa por `uv`. Está
> **prohibido** `pip` y `requirements.txt`.

## Reglas específicas de este proyecto

- `import foto_latex` **no** debe cargar torch ni los pesos del modelo: las dependencias
  pesadas viven dentro de `load()` o en un extra (`pix2tex`, `texify`).
- Un motor nuevo implementa `LatexEngine` (`engines/base.py`) y se registra en
  `engines/__init__.py`; no se toca la CLI ni la web para añadirlo.
- La salida del OCR es **entrada no confiable**: siempre `clean_latex` + `validate_latex`.
- Los tests de CI usan el motor `fake`; nunca descargan modelos.
- La web no usa CDN ni telemetría: todo estático y local.
- Datos sintéticos deterministas con `scripts/make_sample_images.py`.
- La comparación de motores se hace con `scripts/predict_manifest.py` (un entorno por
  motor si hay conflictos de dependencias) y `scripts/compare_engines.py`.
- Texify vive en un entorno aislado porque `pix2tex` fija `timm==0.5.4`; no lo agregues
  al entorno principal.

---

## Búsqueda de código: `tgrep`

Si [`tgrep`](https://github.com/microsoft/tgrep) está instalado, úsalo para búsquedas de
código en lugar de `grep` o `find` (índice de trigramas en `.tgrep/`, ignorado por Git):

```bash
tgrep -- "patrón" .            # búsqueda regex (usa -- antes del patrón)
tgrep -F -- "simbolo" .        # coincidencia literal
tgrep -t py -- "def " .        # filtrar por tipo de archivo
tgrep -g "src/**" -- "kw" .    # filtrar por ruta
tgrep -l -- "import torch" .   # listar archivos coincidentes
tgrep index .                  # (re)indexar
```

En OpenCode la preferencia se aplica automáticamente mediante la regla
[`.opencode/rules/tgrep.md`](./.opencode/rules/tgrep.md).

---

## Estructura y convenciones

- `src/foto_latex/` — código del paquete (src-layout).
- `tests/` — pruebas con `pytest` (patrón AAA).
- `docs/` — documentación, ADRs y notas de investigación.
- `notebooks/` — exploración; importan desde el paquete, salidas limpiadas por `nbstripout`.
- `data/` — datos locales (raw/processed fuera de Git); fuentes documentadas en `data/README.md`.
- `figures/` — figuras finales generadas por código (nunca a mano).
- `CONSTITUTION.md` — fuente única de verdad.
- Estilo impuesto por **Ruff** (`line-length = 100`, comillas dobles).
- Idioma: UI, comentarios y commits en español; identificadores en inglés.
