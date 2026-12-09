# CONSTITUTION — Foto LaTeX

> **Verdad central del proyecto.** Este documento define el propósito, el stack, la
> estructura, las convenciones y el flujo de trabajo de `Foto LaTeX`. Si algo aquí
> contradice al código, el código manda **y este archivo se actualiza**.

> ⚠️ **Directiva de mantenimiento:** cada vez que se realicen cambios significativos
> (nuevas funcionalidades, cambios arquitectónicos, adición de clases/módulos o ajustes
> de tecnologías), **se debe actualizar este archivo en el mismo commit** para mantener
> la verdad central del proyecto bien documentada.

---

## 0. Identidad del proyecto

| Campo | Valor |
|-------|-------|
| **Nombre** | Foto LaTeX |
| **Descripción** | Prototipo local foto → LaTeX con OCR especializado en fórmulas, pensado para computadores de pocos recursos. |
| **Repositorio** | https://github.com/aalvarezb/foto-latex |
| **Autoría** | Abel Alvarez Bustos — aalvarezb@unal.edu.co |
| **Licencia** | MIT |
| **Rama principal** | `main` |
| **Estado** | En construcción 🚧 |

## 1. Propósito y no-propósito

### Propósito

Convertir la foto de una fórmula escrita a mano en LaTeX, de forma local y con un
modelo especializado que quepa en un computador sin GPU. Es la pieza de **lectura de
imágenes** del tutor multimodal de matemáticas básicas: la transcripción debe ser
revisable por el estudiante antes de diagnosticar o dar retroalimentación.

### No-propósito

No es un tutor, no resuelve ejercicios, no verifica equivalencia simbólica y no pretende
leer páginas completas ni sustituir la revisión humana. Tampoco es un servicio en la
nube: la versión de referencia corre en el equipo del usuario.

## 2. Alcance

### Dentro del alcance

- Pipeline foto → LaTeX con preprocesado, motor OCR, limpieza y validación.
- CLI (`foto-latex`) y web local para una fórmula por imagen.
- Registro de motores con `pix2tex` como predeterminado y `texify` como extra.
- Evaluación reproducible con CER, coincidencia exacta y latencia sobre un manifiesto
  sintético versionado.
- Equivalencia simbólica con SymPy para distinguir errores de formato de errores de
  significado.
- Comparación de motores (pix2tex, Texify, VLM pequeño) sobre el mismo manifiesto.
- Protocolo y herramienta de importación para fotos reales con consentimiento.
- Documentación de límites, privacidad y decisión de hardware.

### Fuera del alcance (por ahora)

- Reconocimiento de páginas completas o diagramas.
- Entrenamiento o ajuste fino del modelo OCR.
- Tutoría, generación de pistas o verificación con SymPy (viven en el proyecto del tutor).
- Despliegue multiusuario, autenticación, almacenamiento de fotos y telemetría.
- Aplicación móvil nativa.

## 3. Stack técnico

| Categoría | Tecnología |
|-----------|------------|
| **Lenguaje** | Python 3.13+ |
| **Gestor de paquetes y entorno** | [`uv`](https://docs.astral.sh/uv/) |
| **Build backend** | `uv_build` (src-layout) |
| **Paquete Python** | `foto_latex` |
| **Tipado estático** | [`ty`](https://github.com/astral-sh/ty) |
| **Testing** | [`pytest`](https://docs.pytest.org/) |
| **Linting / Formato** | [Ruff](https://docs.astral.sh/ruff/) |
| **Pre-commit** | [pre-commit](https://pre-commit.com) |
| **CI/CD** | [GitHub Actions](.github/workflows/ci.yml) |
| **OCR de fórmulas** | [`pix2tex` / LaTeX-OCR](https://github.com/lukas-blecher/LaTeX-OCR) (extra `pix2tex`), `texify` (extra `texify`) |
| **Línea base VLM** | `transformers` + un modelo tipo SmolVLM/Qwen-VL (extra `vlm`); solo comparación |
| **Verificación simbólica** | [SymPy](https://www.sympy.org/) + `antlr4-python3-runtime` (equivalencia LaTeX) |
| **Imágenes** | Pillow, NumPy; OpenCV opcional para enderezar (`pix2tex` lo instala) |
| **Web local** | FastAPI + Uvicorn + HTML/CSS/JS estático (sin CDN) |
| **PyTorch** | Ruedas **CPU** desde el índice `pytorch-cpu` (evita ~2 GB de CUDA) |
| **Entorno de comparación** | `tools/compare/` (Texify + VLM) aislado del entorno principal |
| **Notebooks** | Jupyter (`ipykernel`, grupo `notebooks`) + [`nbstripout`](https://github.com/kynan/nbstripout) |
| **Diagramas de arquitectura** | Mermaid en el README; [Archify](https://github.com/tt-a1i/archify) opcional en `docs/` |
| **Dependencias automáticas** | [Dependabot](.github/dependabot.yml) |

> ⚠️ **Regla dura:** toda gestión de dependencias y entornos pasa por `uv`. Está
> **prohibido** `pip` y `requirements.txt`. Única excepción documentada: dentro de
> Google Colab se instala el paquete con `pip install -e . --no-deps` (el entorno no es nuestro).

## 4. Estructura del repositorio

```text
foto-latex/
├── src/foto_latex/
│   ├── cli.py               # CLI: convert, engines, eval, web
│   ├── config.py            # Settings del pipeline
│   ├── errors.py            # errores de dominio
│   ├── pipeline.py          # orquestación foto → LaTeX
│   ├── preprocess.py        # EXIF, enderezado, contraste, tamaño
│   ├── postprocess.py       # limpieza, validación, formato
│   ├── engines/             # protocolo, pix2tex, texify, vlm, fake
│   ├── evaluation/          # manifiestos, métricas, equivalencia SymPy, runner
│   └── web/                 # FastAPI + static/index.html
├── tests/                   # pruebas (pytest)
├── docs/                    # ADRs y documentación
├── notebooks/               # exploración (salidas limpiadas con nbstripout)
├── data/                    # datos locales; samples sintéticos regenerables
├── figures/                 # figuras finales generadas por código
├── scripts/                 # muestras, comparación de motores, importación de fotos
├── tools/compare/           # entorno aislado para Texify y el VLM (uv)
├── docs/
│   ├── adr/                 # decisiones (ADR-0001: motor OCR)
│   ├── protocolo-fotos-reales.md
│   └── comparacion-motores.md
├── .github/                 # gobernanza (PR/issue templates, CI, Dependabot, labels)
├── .opencode/rules/         # reglas para agentes (tgrep)
├── AGENTS.md                # contexto para agentes LLM
├── CLAUDE.md                # contexto para Claude Code (importa AGENTS.md)
├── CONSTITUTION.md          # este archivo — verdad central
├── README.md                # puerta de entrada pública
├── CONTRIBUTING.md          # guía de contribución
├── CODE_OF_CONDUCT.md       # código de conducta
├── Makefile                 # automatización de tareas
├── pyproject.toml           # metadatos, dependencias y extras
├── uv.lock                  # lockfile determinista (versionado)
├── .python-version          # versión de Python fijada
└── .pre-commit-config.yaml  # hooks de calidad
```

## 5. Convenciones de código

- **Estilo:** [PEP 8](https://peps.python.org/pep-0008/) y [PEP 257](https://peps.python.org/pep-0257/),
  impuesto por **Ruff** (`line-length = 100`, comillas dobles).
- **Tipado:** anotaciones en funciones y firmas públicas.
- **Nomenclatura:** `snake_case` (funciones/variables), `PascalCase` (clases),
  `UPPER_CASE` (constantes).
- **Docstrings:** en módulos, clases y funciones públicas.
- **Pruebas:** `pytest` con el patrón **AAA** (*Arrange · Act · Assert*).
- **Idioma:** UI, comentarios y commits en español; identificadores de código en inglés.
- **Reglas propias:**
  - **Una fórmula por imagen**; el motor no está pensado para páginas completas.
  - El LaTeX del motor es **entrada no confiable**: siempre pasa por `clean_latex` y
    `validate_latex` antes de mostrarse.
  - Los motores implementan el protocolo `LatexEngine`; añadir uno nuevo no debe tocar
    CLI, web ni evaluación.
  - La importación de `foto_latex` no debe cargar torch ni los pesos: las dependencias
    pesadas entran dentro de `load()` o en un extra.
  - Nada de telemetría ni CDN en la interfaz web; todo se sirve en local.
  - Los datos sintéticos se generan con `scripts/make_sample_images.py` y semilla fija
    implícita (transformaciones deterministas).
  - La inferencia de pix2tex fija `torch.manual_seed(0)`: el modelo muestrea con
    temperatura y, sin semilla, la misma foto daría LaTeX distinto en cada corrida.
- **Reproducibilidad (investigación):**
  - Semillas fijadas y registradas en cada experimento.
  - Unidades y dimensiones documentadas en los docstrings.
  - Los notebooks importan desde el paquete; el código reutilizable vive en `src/`.
  - Toda figura de `figures/` se regenera con un script; nunca se edita a mano.
  - Fuentes de datos documentadas en `data/README.md`.


## 6. Calidad y automatización

| Herramienta | Rol | Comando |
|-------------|-----|---------|
| `uv` | Entornos y dependencias | `uv sync` |
| Ruff | Lint + formato | `make lint` / `make format` |
| `ty` | Verificación de tipos | `make typecheck` |
| `pytest` | Pruebas | `make test` |
| `pre-commit` | Hooks antes de cada commit | `make pre-commit` |
| GitHub Actions | CI (pre-commit + pruebas) | `.github/workflows/ci.yml` |
| `nbstripout` | Limpia salidas de notebooks | automático (pre-commit) |

- Ningún commit se salta los hooks (`--no-verify` está prohibido salvo causa justificada y documentada).
- La **CI debe estar en verde** antes de fusionar un Pull Request.
- Toda dependencia nueva entra con `uv add` / `uv add --dev` (nunca editando `uv.lock` a mano).

## 7. Repositorio y Git

- **Remoto (SSH):** `git@github.com:aalvarezb/foto-latex.git`
- **Rama principal:** `main`
- **Estrategia de ramas:** `feat/...`, `fix/...`, `docs/...`, `refactor/...`, `test/...`, `chore/...`; integración vía Pull Request.
- **Commits:** [Conventional Commits](https://www.conventionalcommits.org/) —
  `feat:`, `fix:`, `docs:`, `refactor:`, `style:`, `test:`, `chore:`.
- **Identidad git:** se resuelve sola dentro de la carpeta de repositorios configurada con
  `includeIf` (ver §11).

## 8. Flujo diario (commit + push)

```bash
# 1. Ver cambios
git status

# 2. Verificación completa (lint + formato + pruebas)
make check

# 3. Agregar y commitear (los hooks se ejecutan solos)
git add -A
git commit -m "tipo: mensaje descriptivo"

# 4. Subir a GitHub
git push
```

## 9. Historial de decisiones técnicas

| Fecha | Decisión | Motivo |
|-------|----------|--------|
| 2026-12-09 | Adoptar `uv` como gestor único de entornos y dependencias | Reproducibilidad; prohibido `pip`/`requirements.txt` |
| 2026-12-09 | Adoptar Ruff (lint + formato) y pre-commit | Calidad automatizada antes de cada commit |
| 2026-12-09 | Adoptar Conventional Commits | Historial legible y automatizable |
| 2026-12-09 | Adoptar licencia MIT y `CONSTITUTION.md` como fuente única de verdad | Claridad legal y operativa |
| 2026-12-09 | **pix2tex (LaTeX-OCR)** como motor OCR por defecto | Especializado en fórmulas, ~300 MB, viable en CPU sin GPU |
| 2026-12-09 | Motores pesados como **extras opcionales** (`pix2tex`, `texify`) | La CI y la lógica no descargan torch; el paquete base arranca en cualquier equipo |
| 2026-12-09 | Descartar Nougat para este hardware | Transformer grande, decenas de segundos por imagen en CPU |
| 2026-12-09 | Ruedas **CPU** de PyTorch vía índice `pytorch-cpu` | Evita ~2 GB de librerías CUDA en equipos sin GPU |
| 2026-12-09 | Web local con FastAPI + HTML estático (sin CDN) | Interfaz útil para clase/demo sin comprometer privacidad ni conexión |
| 2026-12-09 | Métrica principal: **CER** + coincidencia exacta + latencia | Las fórmulas son cortas; la equivalencia exacta sola es demasiado estricta |
| 2026-12-09 | Fijar `torch.manual_seed(0)` antes de cada inferencia de pix2tex | El modelo muestrea con temperatura; sin semilla la misma foto no es reproducible |
| 2026-12-09 | Añadir equivalencia simbólica con SymPy como métrica | El CER penaliza diferencias de formato que no cambian la matemática |
| 2026-12-09 | VLM pequeño como motor `vlm` solo para comparación | Mide la hipótesis "un LLM general pequeño lee peor que un OCR especializado" |
| 2026-12-09 | Texify se compara en un entorno aislado | `pix2tex` fija `timm==0.5.4` y choca con el `timm` que exige transformers moderno |
| 2026-12-09 | Mantener pix2tex como predeterminado tras la comparación | En sintético el VLM fue más preciso, pero 74 s/imagen y 3.6 GB; falta medir letra real |

## 10. Notas y tareas pendientes

- [x] Completar las secciones marcadas de este documento.
- [x] Implementar pipeline, CLI, web local y evaluación sintética.
- [x] Fijar el motor por defecto y documentar la decisión (ADR-0001).
- [x] Añadir equivalencia simbólica (SymPy) y comparar motores en sintético.
- [x] Dejar protocolo + importador para fotos reales y medición en 8 GB.
- [ ] Evaluar con fotos reales de cuaderno (al menos 100 muestras, con consentimiento).
- [ ] Medir RAM y latencia en el equipo objetivo (8 GB y 16 GB) y registrar el método.
- [ ] Repetir la comparación con fotos reales, no solo sintéticas.
- [ ] Definir política de retención de fotos si se despliega en servidor institucional.
- [ ] Configurar el remoto y proteger `main`.

## 11. Configuración local (no trackear)

> Configuración específica de la máquina local. **NO incluir en commits.**

Dentro de la carpeta de proyectos, `~/.gitconfig` aplica:

```ini
[includeIf "gitdir:~/DriveC/proyectos/"]
    path = ~/.gitconfig-personal
```

`~/.gitconfig-personal`:

```ini
[user]
    name = Abel Alvarez Bustos
    email = aalvarezb@unal.edu.co
[core]
    sshCommand = ssh -i ~/.ssh/id_ed25519 -o IdentitiesOnly=yes
```

> ⚠️ Esta configuración es **local de la máquina** y no se versiona. Ajusta la carpeta y
> los datos si el equipo cambia. Guía completa (macOS/Windows) en el skill
> `proyecto-abel` → `references/git-identity.md`.
