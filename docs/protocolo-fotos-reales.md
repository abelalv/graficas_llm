# Protocolo — evaluación con fotos reales de cuaderno

**Estado:** pendiente de ejecución. Este documento deja el experimento listo para
correr en cuanto existan fotos con consentimiento; no sustituye la recolección.

## 1. Objetivo

Medir si el pipeline lee correctamente fórmulas **escritas a mano** en condiciones
reales (no sintéticas) y si cabe en un computador de 8 GB. La métrica principal es la
tasa de expresiones legibles correctas (equivalencia simbólica) y el CER; la latencia y
la RAM son criterios de viabilidad.

## 2. Muestra

- **Tamaño:** 100–150 fotos. Mínimo 60 para un piloto; 100 para reportar.
- **Contenido:** álgebra básica y funciones (lineales, cuadráticas, fracciones,
  radicales, sistemas de dos ecuaciones). Una expresión por foto.
- **Variedad deliberada:** papel cuadriculado y blanco, lápiz y bolígrafo, luz natural
  y artificial, foto centrada y con perspectiva, letra legible y letra difícil.
- **Exclusión:** páginas completas, dibujos, texto ilegible incluso para una persona,
  datos personales visibles, ejercicios resueltos con marcas que confundan la lectura.

## 3. Consentimiento y privacidad (bloqueante)

1. Consentimiento informado por escrito (o aprobación del comité de ética del curso)
   que cubra: uso para evaluar el OCR, almacenamiento local, publicación de métricas
   agregadas y derecho a retirar la foto.
2. No fotografiar nombres, documentos ni rostros. Recortar la expresión.
3. Guardar las imágenes **solo** en `data/raw/` (ignorado por Git), con nombres
   anónimos. El manifiesto puede versionarse solo si no contiene rutas identificables.
4. Definir fecha de borrado (p. ej. al cerrar el semestre) y responsable.
5. Si se despliega en servidor, documentar retención y acceso antes de recibir fotos.

## 4. Captura

- Encuadrar **una sola expresión**, ocupando al menos el 40 % del ancho.
- Evitar sombras sobre el trazo y reflejos; cámara paralela al papel.
- Resolución nativa del teléfono; no aplicar filtros ni recortes agresivos.
- Guardar en JPG/PNG sin recompresión adicional.

## 5. Anotación

Crear `etiquetas.csv` con cabecera `file,latex,split,notes`:

```csv
file,latex,split,notes
alumno-001.jpg,\frac{1}{2}x^{2}+3x-5=0,test,cuadriculado lápiz
alumno-002.jpg,\sqrt{x+1}=x-1,train,bolígrafo luz artificial
```

- `latex`: transcripción canónica **sin** delimitadores `$` ni `\[ \]`.
- `split`: `train`, `val` o `test`. Reparto sugerido 60/20/20 **por estudiante**, para
  que ninguna persona aparezca en dos conjuntos.
- `notes`: condición de captura (útil para analizar errores).
- Doble anotación del 20 % de las muestras; dirimir diferencias antes de evaluar.

Importar y validar:

```bash
uv run python scripts/import_photos.py --src ~/fotos --annotations etiquetas.csv
```

El script rechaza filas sin LaTeX, imágenes ilegibles, duplicados (SHA-256) y splits
inválidos, y escribe `data/raw/fotos/manifest.jsonl`.

## 6. Evaluación

```bash
uv run foto-latex eval data/raw/fotos/manifest.jsonl --out results/reales.json
uv run python scripts/compare_engines.py results/reales.json \
  --manifest data/raw/fotos/manifest.jsonl --out docs/resultados-reales.md
```

Reportar: n, CER medio/mediano, coincidencia exacta, tasa de equivalencia simbólica
(con `n` comparables), latencia en frío y en caliente, y RSS pico. Desglosar por
condición (lápiz/bolígrafo, luz, rotación) usando `notes`.

## 7. Viabilidad en 8 GB

El RSS pico de `scripts/predict_manifest.py` es una cota inferior de la memoria del
proceso. Para medir en el equipo de 8 GB:

```bash
# Opción A: cgroup v2 (systemd), límite real de 8 GB
systemd-run --user --scope -p MemoryMax=8G \
  uv run python scripts/predict_manifest.py data/samples/manifest.jsonl \
  --engine pix2tex --out results/bench-8gb.json

# Opción B: medir RSS y comparar contra el presupuesto
uv run python scripts/predict_manifest.py data/samples/manifest.jsonl \
  --engine pix2tex --memory-budget-mb 8192 --out results/bench-8gb.json
```

Registrar también RAM del sistema, versión de Python/torch y si había otras
aplicaciones abiertas. Un resultado válido exige: el proceso termina, `within_budget`
es verdadero y la latencia en caliente es tolerable para el aula (objetivo: ≤ 5 s).

## 8. Criterios de aceptación propuestos

| Criterio | Umbral |
|----------|--------|
| Expresiones legibles correctas (equivalencia) | ≥ 90 % |
| CER mediano | ≤ 0.10 |
| Latencia en caliente (CPU 8 GB) | ≤ 5 s |
| RSS pico | ≤ 6 GB (margen para el sistema) |

Si no se cumple, revisar preprocesado y motor antes de considerar un modelo más grande.

## 9. Perfil restringido reproducible

Si no se dispone del equipo de 8 GB, se puede aproximar con cgroups en Linux:

```bash
systemd-run --user --scope -p MemoryMax=8G -p CPUQuota=400% -- \
  uv run python scripts/predict_manifest.py data/samples/manifest.jsonl \
  --engine pix2tex --limit 4 --memory-budget-mb 8192 \
  --out results/bench-pix2tex.json
```

Equivale a 8 GB de RAM y 4 núcleos lógicos. **No** sustituye la medición en el equipo
real (la CPU y el disco cambian), pero detecta si el proceso excede la memoria o si la
latencia se vuelve inaceptable. Repetir para `texify` y `vlm` en `tools/compare`.
