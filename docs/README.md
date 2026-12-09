# Documentación

Carpeta de documentación del proyecto. Convenciones sugeridas:

| Carpeta | Contenido |
|---------|-----------|
| `adr/` | *Architecture Decision Records*: decisiones grandes con contexto y consecuencias. |
| `spikes/` | Investigaciones técnicas acotadas (pregunta, timebox, hallazgo). |
| `research/` | Notas de investigación y comparativas. |
| `protocolo-fotos-reales.md` | Diseño del experimento con fotos de cuaderno, consentimiento y criterios. |
| `comparacion-motores.md` | Tabla generada por `make compare` (pix2tex, Texify, VLM). |

> El historial de decisiones resumido vive en
> [`../CONSTITUTION.md`](../CONSTITUTION.md); los ADR entran en detalle cuando la decisión
> lo amerita.

Reglas:

- Un documento, un tema.
- Fechas en ISO (`AAAA-MM-DD`).
- Enlaza cada documento desde la constitución o el README cuando sea relevante.
- No subas datos sensibles ni personales reales (usa *fixtures* sintéticos).
