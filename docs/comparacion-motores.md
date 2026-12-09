# Comparación de motores foto → LaTeX

Hardware: Perfil restringido: 4 núcleos lógicos y 8 GB de RAM (cgroup v2), sin GPU. Manifiesto sintético de 16 imágenes.

Motores: `pix2tex` en el entorno principal; `texify` y `vlm` en `tools/compare/`.
Preprocesado idéntico para los tres (EXIF, enderezado, grises, autocontraste, 1600 px, margen 24 px).

| Motor | Modelo | n | Errores | CER medio | Exactas | Equivalentes | 1.ª (carga) | Media en caliente | RSS pico | ¿Cabe en 8 GB? |
|-------|--------|---|---------|-----------|---------|--------------|------------|-------------------|-----------|----------------|
| **pix2tex** | `—` | 16 | 0 | 0.09 | 0.25 | 0.75 (12) | 7.42 s | 3.13 s | 645.20 MB | sí |
| **texify** | `—` | 16 | 0 | 0.01 | 0.88 | 1.00 (12) | 15.11 s | 9.47 s | 2194.40 MB | sí |
| **vlm** | `HuggingFaceTB/SmolVLM-500M-Instruct` | 16 | 0 | 0.00 | 1.00 | 1.00 (12) | 83.31 s | 74.52 s | 3609.50 MB | sí |

CER y equivalencia se calculan sobre la misma normalización; la equivalencia usa SymPy y solo cuenta las muestras que ambos lados pueden interpretar.

**Limitación principal:** las imágenes son fórmulas renderizadas (matplotlib), no letra manuscrita. Un buen resultado aquí no garantiza un buen resultado en cuadernos reales; ver `protocolo-fotos-reales.md`.

## Reproducir

```bash
make samples
uv run python scripts/predict_manifest.py data/samples/manifest.jsonl --engine pix2tex --out results/pred-pix2tex.json
uv run --project tools/compare python scripts/predict_manifest.py data/samples/manifest.jsonl --engine texify --out results/pred-texify.json
uv run --project tools/compare python scripts/predict_manifest.py data/samples/manifest.jsonl --engine vlm --out results/pred-vlm.json
# Latencia y RSS con el perfil 8 GB / 4 núcleos (repetir por motor)
systemd-run --user --scope -p MemoryMax=8G -p CPUQuota=400% -- uv run python scripts/predict_manifest.py data/samples/manifest.jsonl --engine pix2tex --limit 4 --memory-budget-mb 8192 --out results/bench-pix2tex.json
uv run python scripts/compare_engines.py results/pred-*.json ...
```

Latencia y RSS provienen de una corrida aislada con `--limit 4` para evitar contención de CPU entre motores; CER y equivalencia usan el manifiesto completo.
