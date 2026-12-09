# =============================================================================
# Foto LaTeX — automatización de tareas
# =============================================================================

SHELL := /bin/bash

MANIFEST ?= data/samples/manifest.jsonl
IMG ?=

.DEFAULT_GOAL := help
.PHONY: help install install-core dev pre-commit-install pre-commit lint format \
	format-check typecheck test check build notebooks clean setup-model samples web read eval

help: ## Muestra esta ayuda
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-18s\033[0m %s\n", $$1, $$2}'

install: ## Entorno completo: core + motor pix2tex + grupo dev
	uv sync --extra pix2tex --group dev

install-core: ## Entorno mínimo (sin torch); útil para CI o para usar otro motor
	uv sync

dev: install pre-commit-install ## Prepara el entorno de desarrollo (sync + hooks)

pre-commit-install: ## Instala los hooks de pre-commit en el repositorio local
	uv run pre-commit install

pre-commit: ## Ejecuta todos los hooks de pre-commit sobre el repositorio
	uv run pre-commit run --all-files

lint: ## Ejecuta Ruff (lint)
	uv run ruff check .

format: ## Formatea el código con Ruff
	uv run ruff format .

format-check: ## Verifica el formato sin modificarlo
	uv run ruff format --check .

typecheck: ## Verifica los tipos con ty (Astral)
	uv run ty check

test: ## Ejecuta las pruebas
	uv run pytest

check: lint format-check typecheck test ## Verificación completa (lint + formato + tipos + pruebas)

setup-model: ## Descarga los pesos de pix2tex en la caché local (~300 MB)
	uv run python -c "from pix2tex.cli import LatexOCR; LatexOCR(); print('Pesos de pix2tex listos.')"

samples: ## Genera las imágenes sintéticas de evaluación en data/samples/
	uv run python scripts/make_sample_images.py

web: ## Abre la interfaz web local en http://127.0.0.1:8000
	uv run foto-latex web

read: ## Convierte una foto: make read IMG=ruta/foto.jpg
	@test -n "$(IMG)" || (echo "Uso: make read IMG=ruta/foto.jpg" && exit 2)
	uv run foto-latex "$(IMG)"

eval: ## Evalúa el manifiesto sintético: make eval [MANIFEST=...]
	uv run foto-latex eval "$(MANIFEST)" --out results/eval-ultimo.json

build: ## Construye el paquete (sdist + wheel)
	uv build

notebooks: ## Instala el kernel de Jupyter del proyecto (grupo 'notebooks')
	uv sync --group notebooks
	uv run python -m ipykernel install --user --name foto-latex --display-name "Foto LaTeX"

clean: ## Limpia cachés y artefactos
	rm -rf .pytest_cache .ruff_cache .mypy_cache dist build htmlcov .coverage
	find . -type d -name __pycache__ -prune -exec rm -rf {} +
