# data/

**EN** — Local data. `data/raw/` and `data/processed/` are git-ignored. Version only small
samples or metadata. Document every source below so results can be reproduced.

**ES** — Datos locales. `data/raw/` y `data/processed/` están en `.gitignore`. Versiona solo
muestras pequeñas o metadatos. Documenta cada fuente para que los resultados sean
reproducibles.

## Muestras sintéticas (`data/samples/`)

Se regeneran con `make samples` (`scripts/make_sample_images.py`). Son fórmulas
renderizadas con Matplotlib mathtext y luego transformadas (rotación, desenfoque, bajo
contraste). No contienen datos personales.

| Dataset | Fuente | Fecha | Licencia | Carpeta |
|---------|--------|-------|----------|---------|
| Fórmulas sintéticas (16 imágenes) | `scripts/make_sample_images.py` | 2026-12-09 | CC0 (generado) | `samples/` |

## Manifiesto de evaluación (`manifest.jsonl`)

Una línea por muestra; las rutas son **relativas al manifiesto**:

```json
{"id": "lineal-limpia", "image": "lineal-limpia.png",
 "latex": "\\frac{1}{2}x^{2} + 3x - 5 = 0",
 "source": "sintética (matplotlib mathtext)", "split": "test",
 "notes": "condición: limpia"}
```

Para fotos reales de cuaderno:

- Guardar en `data/raw/` (ignorado por Git) y anonimizar nombres de archivo.
- Incluir solo imágenes con consentimiento y sin datos identificables.
- Documentar aquí el curso, la fecha de recolección y el protocolo de consentimiento.
- Mantener un `split` explícito (`train`/`val`/`test`) para no filtrar muestras entre
  desarrollo y evaluación.

## Privacidad

Las fotos de estudiantes son datos personales. No se versionan, no se envían a servicios
externos y, si se despliega en un servidor, requieren política de retención y aprobación
del comité de ética correspondiente.
