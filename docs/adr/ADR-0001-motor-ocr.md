# ADR-0001 — Motor OCR para fórmulas en un equipo de pocos recursos

- **Fecha:** 2026-12-09
- **Estado:** Aceptada
- **Contexto:** prototipo foto → LaTeX que debe correr sin GPU y sin conexión, en un
  computador de 8–16 GB de RAM.

## Contexto

El objetivo no es leer una página completa, sino **una fórmula escrita a mano en un
cuaderno**. Los modelos generales multimodales pequeños (2–4B) leen mal subíndices,
fracciones y negritas matemáticas. Un OCR especializado suele ser más preciso y mucho
más barato en memoria.

El equipo de referencia de este repositorio: CPU de 12 hilos y 14 GB de RAM, sin GPU
(`nvidia-smi` no disponible). Cualquier opción debe funcionar ahí; la GPU es un extra.

## Opciones evaluadas

| Motor | Peso aproximado | CPU | Notas |
|-------|-----------------|-----|-------|
| **pix2tex / LaTeX-OCR** | ~300 MB de pesos + torch CPU | 1–5 s por fórmula | Entrenado solo con fórmulas; salida LaTeX limpia; instalación sencilla. |
| **Texify** | ~700 MB + torch | 5–20 s | Mejor en documentos completos; más memoria; API menos estable. |
| **Nougat (ligero)** | 1.4 GB+ | Decenas de segundos | Orientado a páginas académicas completas; inviable en CPU para uso interactivo. |
| **LLM multimodal pequeño (Qwen 2–4B)** | 2–4 GB en 4 bits | variable | Flexible, pero más errores en notación y mucho más consumo; se reserva para el tutor, no para el OCR. |

Las cifras de latencia son **estimaciones de escritorio**, no mediciones publicadas.
La evaluación de este repositorio (`make eval`) es la que debe confirmarlas.

## Decisión

1. **pix2tex** es el motor por defecto y la única dependencia pesada del modo completo.
2. **Texify** queda como extra opcional (`uv sync --extra texify`) detrás del mismo
   protocolo `LatexEngine`, para comparar sin tocar el pipeline.
3. **Nougat** no se implementa: el coste en CPU no es compatible con el caso de uso.
4. El paquete base (CLI, web, métricas) **no depende de torch**; el motor se instala
   como extra. Así la CI y el desarrollo de la lógica no descargan gigabytes.

## Consecuencias

- `uv sync` (sin extras) deja un proyecto que arranca y pasa tests, pero que no puede
  convertir imágenes; `make install` instala el motor por defecto.
- La primera conversión descarga los pesos (~300 MB). `make setup-model` lo hace antes
  de una clase o demostración.
- Las fotos se procesan en CPU: la web debe mostrar que la primera petición tarda más
  (carga del modelo) y las siguientes son más rápidas.
- Si en el futuro se añade un LLM multimodal, debe entrar como **otro motor** del
  registro, no como reemplazo silencioso.

## Cómo revisar esta decisión

Ejecutar `make samples && make eval` en el equipo objetivo y mirar:

- CER medio y tasa de coincidencia exacta sobre las variantes sintéticas.
- Latencia por imagen (incluida la primera, con carga de pesos).
- RAM máxima del proceso (`/usr/bin/time -v` o `psutil`).

Se reconsidera Texify si pix2tex queda por debajo del objetivo de lectura (≥90 % de
expresiones legibles correctas en el conjunto real del curso) y hay GPU disponible.
