<div align="center">

# Foto LaTeX

**Foto de una fórmula → LaTeX, con un OCR especializado que corre en tu propio equipo.**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.13+](https://img.shields.io/badge/python-3.13%2B-blue.svg)](https://www.python.org/downloads/)
[![CI](https://github.com/aalvarezb/foto-latex/actions/workflows/ci.yml/badge.svg)](https://github.com/aalvarezb/foto-latex/actions/workflows/ci.yml)
[![Managed with uv](https://img.shields.io/badge/managed%20with-uv-de5fe9.svg)](https://github.com/astral-sh/uv)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)
[![pre-commit](https://img.shields.io/badge/pre--commit-enabled-brightgreen?logo=precommit&logoColor=white)](./.pre-commit-config.yaml)
[![Conventional Commits](https://img.shields.io/badge/Conventional%20Commits-1.0.0-fe5196.svg)](https://conventionalcommits.org)

</div>

---

## 📖 Descripción general

Este repositorio es un prototipo de **investigación aplicada**: tomar una foto de una
fórmula escrita a mano, pasarla por un modelo local y obtener el código LaTeX
correspondiente. Está pensado para **computadores de pocos recursos** (CPU, 8–16 GB de
RAM), sin GPU y sin enviar imágenes a ningún servicio externo.

- **Motor por defecto:** [`pix2tex` / LaTeX-OCR](https://github.com/lukas-blecher/LaTeX-OCR),
  entrenado específicamente para notación matemática.
- **Alternativa opcional:** Texify, para documentos completos y equipos con GPU.
- **Descartado para este hardware:** Nougat (ver [`docs/adr/ADR-0001-motor-ocr.md`](docs/adr/ADR-0001-motor-ocr.md)).
- **Dos interfaces:** CLI para lotes y una web mínima para subir o capturar la foto.

<img src="docs/assets/ejemplo.png" alt="Ejemplo de fórmula renderizada que el prototipo convierte a LaTeX" width="460">

> 📘 La verdad técnica central —stack, decisiones, convenciones y flujo— vive en
> [`CONSTITUTION.md`](./CONSTITUTION.md). Es de lectura obligatoria antes de contribuir.

## 📑 Tabla de contenidos

- [Descripción general](#-descripción-general)
- [Estado del proyecto](#-estado-del-proyecto)
- [Cómo funciona](#-cómo-funciona)
- [Primeros pasos](#-primeros-pasos)
- [Uso](#-uso)
- [Evaluación](#-evaluación)
- [Stack tecnológico](#-stack-tecnológico)
- [Estructura del repositorio](#-estructura-del-repositorio)
- [Limitaciones y privacidad](#-limitaciones-y-privacidad)
- [Flujo de trabajo y contribución](#-flujo-de-trabajo-y-contribución)
- [Licencia](#-licencia)

## 🚧 Estado del proyecto

| Área | Estado |
|------|:------:|
| Pipeline foto → LaTeX (preprocesado + motor + limpieza) | ✅ |
| CLI (`foto-latex`) | ✅ |
| Web local (FastAPI + página estática) | ✅ |
| Evaluación sintética (CER, coincidencia exacta, latencia) | ✅ |
| Evaluación con fotos reales de cuaderno | ⏳ |
| Ajuste fino / comparación con LLM multimodal pequeño | ⏳ |

## 🔎 Cómo funciona

```mermaid
flowchart LR
    A[Foto / captura] --> B[Preprocesado<br/>EXIF · enderezado · contraste · tamaño]
    B --> C{Motor OCR}
    C -->|pix2tex<br/>por defecto| D[LaTeX crudo]
    C -->|texify<br/>opcional| D
    D --> E[Limpieza y validación<br/>delimitadores · llaves · avisos]
    E --> F[LaTeX listo<br/>display / inline / raw]
```

1. **Preprocesado:** orientación EXIF, enderezado por componentes principales, escala de
   grises, autocontraste y margen blanco. Barato y determinista.
2. **Inferencia:** el motor OCR devuelve LaTeX; los pesos se cargan una sola vez.
3. **Postprocesado:** se quitan delimitadores y fences, se colapsan espacios y se avisa de
   llaves o `\left` sin pareja. No se "reescribe" la matemática.
4. **Salida:** bloque `\[ … \]`, línea `$ … $` o fórmula cruda.

## 🚀 Primeros pasos

### Requisitos previos

- [Python 3.13+](https://www.python.org/downloads/)
- [`uv`](https://docs.astral.sh/uv/getting-started/installation/)
- [Git](https://git-scm.com/)
- ~1 GB de disco para el entorno y los pesos del modelo

### Instalación

```bash
git clone git@github.com:aalvarezb/foto-latex.git
cd foto-latex

make dev          # uv sync --extra pix2tex --group dev + hooks de pre-commit
make setup-model  # descarga los pesos de pix2tex (~300 MB, una sola vez)
```

Si solo quieres el código sin el motor pesado:

```bash
make install-core   # uv sync (sin torch)
```

### Verificación

```bash
make check                      # lint + formato + tipos + pruebas (sin GPU ni pesos)
make samples                    # genera imágenes sintéticas en data/samples/
foto-latex data/samples/lineal-limpia.png
```

> ⚠️ **Regla del proyecto:** toda gestión de dependencias y entornos pasa por `uv`.
> Está **prohibido** `pip` y `requirements.txt`.

## 🧑‍💻 Uso

### CLI

```bash
# Una foto → LaTeX en pantalla
foto-latex foto.jpg

# JSON con motor, tiempos, tamaño y advertencias
foto-latex foto.jpg --json

# Guardar el bloque LaTeX
foto-latex foto.jpg --out formula.tex

# Otra variante de salida
foto-latex foto.jpg --output inline

# Motores y estado de instalación
foto-latex engines
```

### Web local

```bash
make web        # http://127.0.0.1:8000
```

La página permite arrastrar, pegar con `Ctrl/Cmd + V` o tomar la foto con la cámara del
dispositivo. Muestra el LaTeX, permite copiarlo y descargarlo como `.tex`. Todo se
procesa en el equipo del servidor; no hay CDN ni telemetría.

### Desde Python

```python
from foto_latex import ImageToLatex

resultado = ImageToLatex().convert("cuaderno.jpg")
print(resultado.latex)  # sin delimitadores
print(resultado.output)  # \[ ... \]
print(resultado.warnings)  # lista de avisos
```

## 📏 Evaluación

`data/samples/manifest.jsonl` contiene fórmulas sintéticas en cuatro condiciones (limpia,
rotada, bajo contraste, borrosa). Cada línea tiene imagen y LaTeX de referencia.

```bash
make samples
make eval                                   # informe en results/eval-ultimo.json
foto-latex eval data/samples/manifest.jsonl --limit 4 --max-cer 0.2
```

Métricas: **CER** (distancia de edición normalizada), **coincidencia exacta** y latencia
por imagen. La normalización ignora diferencias cosméticas (`\left`, `\dfrac`, espacios).
El objetivo del proyecto es **≥ 90 % de expresiones legibles correctas** en el conjunto
real del curso, tal como se plantea en la propuesta del tutor multimodal.

> La evaluación sintética comprueba que el pipeline funciona y que las métricas son
> estables; **no sustituye** una evaluación con fotos reales de estudiantes.

### Resultado de referencia (local, sin GPU)

Medición del 2026-12-09 con `pix2tex` sobre las 16 imágenes sintéticas, en un equipo
CPU de 12 hilos y 14 GB de RAM (sin GPU):

| Métrica | Valor |
|---------|-------|
| CER medio | **0.089** |
| CER mediano | 0.076 |
| Coincidencia exacta | 25 % |
| Latencia media | 0.36 s/imagen |
| Primera imagen (carga de pesos) | ~3 s |

La mayoría del error son confusiones de caja o estilo (`x` leída como `X`,
`\frac{1}{2}` envuelto en `\textstyle`), no fórmulas inventadas. Es una línea base
para comparar motores, no un resultado publicable.

## 🛠️ Stack tecnológico

| Categoría | Tecnología |
|-----------|------------|
| **Lenguaje** | Python 3.13+ |
| **Gestor de paquetes** | [`uv`](https://docs.astral.sh/uv/) |
| **Build backend** | `uv_build` (src-layout) |
| **OCR de fórmulas** | [`pix2tex`](https://github.com/lukas-blecher/LaTeX-OCR) (por defecto), `texify` (opcional) |
| **Procesamiento de imagen** | Pillow · NumPy · OpenCV (opcional, para enderezar) |
| **Web local** | FastAPI + Uvicorn + HTML/CSS/JS sin dependencias externas |
| **Tipado estático** | [`ty`](https://github.com/astral-sh/ty) |
| **Testing** | [`pytest`](https://docs.pytest.org/) |
| **Linting / Formato** | [Ruff](https://docs.astral.sh/ruff/) |
| **Pre-commit** | [pre-commit](https://pre-commit.com) |
| **CI/CD** | [GitHub Actions](.github/workflows/ci.yml) |

## 📂 Estructura del repositorio

```text
foto-latex/
├── src/foto_latex/
│   ├── cli.py               # CLI (convert, engines, eval, web)
│   ├── pipeline.py          # orquestación foto → LaTeX
│   ├── preprocess.py        # EXIF, enderezado, contraste, tamaño
│   ├── postprocess.py       # limpieza, validación, formato
│   ├── engines/             # protocolo + pix2tex + texify + fake
│   ├── evaluation/          # manifiestos, métricas, informe
│   └── web/                 # FastAPI + interfaz estática
├── tests/                   # pytest (AAA), sin descargar modelos
├── data/                    # muestras sintéticas (raw/processed fuera de Git)
├── docs/                    # ADR del motor OCR y notas
├── notebooks/               # exploración; el código vive en src/
├── figures/                 # figuras finales generadas por código
├── scripts/                 # generación de muestras y utilidades
├── CONSTITUTION.md          # verdad central del proyecto
├── Makefile                 # interfaz de comandos
└── pyproject.toml           # dependencias y extras
```

## ⚠️ Limitaciones y privacidad

- **Una fórmula por foto.** El modelo está entrenado con expresiones recortadas; una
  página completa se lee mal (para eso está Texify, no el modo por defecto).
- **Revisión humana obligatoria.** El OCR confunde `1`/`l`, signos y subíndices. La web
  lo recuerda y la evaluación mide el error; nunca se debe publicar sin revisar.
- **Fotos reales.** Las condiciones de iluminación, sombras y perspectiva degradan el
  resultado; por eso el pipeline endereza y normaliza, y por eso falta la evaluación real.
- **Privacidad.** En modo local, las imágenes no salen del equipo. Si se despliega en un
  servidor institucional, hay que definir retención y consentimiento antes de usarlo con
  estudiantes (ver la propuesta del tutor multimodal).
- **Licencias.** Los pesos de pix2tex y Texify tienen sus propias licencias; este
  repositorio solo distribuye código MIT.

## 🤝 Flujo de trabajo y contribución

> 📘 La guía completa está en [`CONTRIBUTING.md`](./CONTRIBUTING.md). Resumen:

1. Crea una rama: `git checkout -b feat/nombre-corto`.
2. Desarrolla y verifica: `make check`.
3. Commitea con [Conventional Commits](https://conventionalcommits.org): `git commit -m "feat: ..."`.
4. Abre un Pull Request con la plantilla oficial.
5. Mantén `CONSTITUTION.md` actualizado ante cambios arquitectónicos o tecnológicos.

## 📄 Licencia

Distribuido bajo la [Licencia MIT](./LICENSE).

---

<div align="center">
<sub>Hecho con ❤️ por Abel Alvarez Bustos</sub>
</div>
