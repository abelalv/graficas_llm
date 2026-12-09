# Entorno de comparación (Texify y VLM)

`pix2tex` fija `timm==0.5.4`, pero transformers moderno necesita `timm>=0.9` para cargar
Texify o un VLM. Por eso la comparación corre en un entorno aislado con su propio
`pyproject.toml`, sin tocar el entorno principal.

```bash
# Crear/actualizar el entorno (una vez)
uv sync --project tools/compare

# Predicciones con Texify
uv run --project tools/compare python scripts/predict_manifest.py \
  data/samples/manifest.jsonl --engine texify --out results/pred-texify.json

# Predicciones con el VLM pequeño (SmolVLM-500M por defecto)
FOTO_LATEX_VLM_MODEL=HuggingFaceTB/SmolVLM-500M-Instruct \
uv run --project tools/compare python scripts/predict_manifest.py \
  data/samples/manifest.jsonl --engine vlm --out results/pred-vlm.json
```

Notas:

- El modelo VLM se descarga la primera vez (SmolVLM-500M ≈ 1 GB). Para otro modelo,
  exporta `FOTO_LATEX_VLM_MODEL` y, si hace falta, `FOTO_LATEX_VLM_DTYPE=bfloat16`.
- Texify descarga ~700 MB de pesos en el primer uso.
- Este entorno **no** debe usarse para la CLI normal: el entorno principal, con
  `pix2tex`, es el recomendado para el día a día.
