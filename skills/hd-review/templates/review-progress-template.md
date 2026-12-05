<!--
  Template de progreso de revisión — Framework Hiper-driven (HD)
  Bloques:
  - "Contrato y planes (fase 3)": lo escribe el qa-contrato en hd-implement,
    antes de la ola 1. Nadie lo reescribe después.
  - "Revisión (fase 4)": resumen y rutas. Los hallazgos viven en los JSONL
    de reports/; acá no se copian.
-->

# Progreso de revisión: <trabajo>

- **Spec**: .hd/<trabajo>/spec.md
- **Technical spec**: .hd/<trabajo>/technical_spec.md
- **Modo**: directo | cambio chico | mega cambio

## Contrato y planes (fase 3) — APROBADO | DENEGADO

**Auditado**: spec.md + technical_spec.md + prototype/ + discovery/notes.md + .hd/memory.md + plans/ + waves.md
**Hallazgos**:

1. <hallazgo> — <archivo> — <qué falta para pasar a verde>

**Corrección**: <no hizo falta | hallazgos corregidos, confirmado por el QA>
**Por qué**: <justificación del veredicto>

---

# Revisión (fase 4)

- **Fecha**: <fecha>
- **Diff**: logs/cierre-diff.patch — <base>..<sha> — <n> líneas de producción
- **Zonas**: una | <zona-1>, <zona-2>, <zona-3> — <por qué>
- **Tanda**: <n> agentes — revisores <...>, mutaciones, auditor <sí | no aplica — sin superficie nueva>
- **Inspección visual**: <n> vistas × <anchos> — orquestador | no aplica — sin vistas que cambien | NO_VERIFICABLE — <motivo>
- **Modelos**: <rol: modelo, esfuerzo>

## Consolidación

`<línea de resumen de consolidar.py>`

- **A corregir**: reports/a-corregir.jsonl
- **Bajas registradas**: reports/bajas.md (pasan al cierre)
- **Mutaciones**: reports/mutaciones.jsonl — <muertas>/<total>; sobrevivientes en reports/sobrevivientes.jsonl
- **Auditoría adversarial**: RESISTE | SE_ROMPE | NO_VERIFICABLE | no aplica — reports/adversarial/
- **Inspección visual**: `<línea del script>` — a ojo: <n> hallazgos — reports/visual/ (capturas en reports/visual/capturas/)
- **CI antes de corregir**: <run> — verde | roja (<n> rojos, como hallazgos) | en curso
- **Evidencia commiteada**: <sha>

## Corrección

- **Paquetes**: <n> fixers (reports/fix-<n>.jsonl) + test-review (<n> ítems)
- **Commit**: <sha>
- **Gate**: `<línea de gate.sh>`
- **Retoque mecánico**: no hizo falta | <qué> — <sha>
- **Suite completa (CI)**: <link> — verde | roja (<tests>) | sin CI — sobre <sha>

## Confirmación — OK | FALLA

- **Mutaciones re-aplicadas**: <n> — ahora mueren: <n>
- **Scripts de ataque re-corridos**: <superficies> — resisten: sí | no
- **Inspección visual re-corrida**: <vistas que fallaban> — se ven bien: sí | no — hallazgos mecánicos que quedan: <n>
- **Reporte**: reports/confirmacion.jsonl — commit <sha>

## Veredicto global

<!-- Verde: nada abierto en a-corregir + gate OK + CI verde + confirmación OK
     (mutaciones, ataques y vistas).
     Se carga hd-close en la misma conversación.
     Rojo después de la corrección: freno real con diagnóstico. -->
