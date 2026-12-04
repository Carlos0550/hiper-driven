<!--
  Template de progreso de revisión — Framework Hiper-driven (HD)
  Bloques:
  - "Paquete (fase 2)": lo escribe el QA de artefactos en hd-spec.
  - "Planes (fase 3)": lo escribe el QA de planes en hd-implement.
  - "Revisión (fase 4)": por ola, revisor de código y revisor de tests;
    mutaciones de control; auditoría adversarial; corrección; confirmación.
  La fase 4 despacha todo en una sola tanda. Los revisores y el auditor
  escriben en sus archivos; el orquestador consolida acá.
  No hay auditoría visual: el comportamiento lo protegen los tests y la
  resistencia la prueba el auditor adversarial.
-->

# Progreso de revisión: <nombre-del-trabajo>

- **Fecha de revisión**: <fecha>
- **Spec de referencia**: .hd/<nombre-del-trabajo>/spec.md
- **Technical spec**: .hd/<nombre-del-trabajo>/technical_spec.md
- **Modo**: directo | cambio chico | mega cambio

## Paquete (fase 2) — APROBADO | DENEGADO

<!-- Lo escribe el QA de artefactos en hd-spec. Nadie lo reescribe después. -->

**Auditado**: spec.md + technical_spec.md + prototype/ + discovery/ + ledger.md + .hd/memory.md
**Hallazgos**:

1. <hallazgo> — <archivo> — <qué falta para pasar a verde>

**Por qué**: <justificación del veredicto>

## Planes (fase 3) — APROBADO | DENEGADO

<!-- Lo escribe el qa-planes en hd-implement, antes de despachar la ola 1. -->

**Auditado**: plans/ + waves.md contra spec.md y technical_spec.md
**Hallazgos**:

1. <hallazgo> — <plan> — <qué falta para pasar a verde>

**Por qué**: <justificación del veredicto>

---

# Revisión (fase 4)

**Tanda**: <N> agentes — <M> revisores de código, <M> revisores de tests, <K> auditores adversariales — modelos <...>
**Evidencia commiteada**: <sha de "revisión — reportes, mutaciones y ataques">

## Ola <N>

### Código — SIN_HALLAZGOS | CON_HALLAZGOS

**Revisor**: revisor-ola-<N> — .hd/<trabajo>/reports/revision-ola-<N>.md
**Diff**: <ruta del patch> — <sha base>..<sha código>

1. [alta|media|baja] <hallazgo> — archivo:línea — <por qué> — <cómo verificarlo>

### Tests — SIN_HALLAZGOS | CON_HALLAZGOS

**Revisor**: revisor-tests-ola-<N> — .hd/<trabajo>/reports/revision-tests-ola-<N>.md
**Diff**: <ruta del patch> — <sha código>..<sha tests>
**Cobertura de la ola**: líneas <n>% · ramas <n>% · test más lento <s>

1. [alta|media|baja] <hallazgo> — archivo:línea — <por qué> — <cómo verificarlo>

---

<!-- Repetir el bloque por cada ola. -->

## Mutaciones de control — <muertas>/<total>

**Reporte**: .hd/<trabajo>/reports/mutaciones.md

| # | Ola | Mutación (archivo:línea, antes → después) | Test esperado | Resultado |
|---|---|---|---|---|
| M1 | <N> | <...> | <...> | muere | SOBREVIVE | inválida |

## Auditoría adversarial — RESISTE | SE_ROMPE | NO_VERIFICABLE

**Proyecto**: <comando, puerto, base local>
**Auditores**: <auditor-adversarial | auditor-adversarial-<superficie>>
**Árbol**: sin residuos (verificado contra reports/adversarial/arbol-antes.txt) | diferencia revertida: <qué era>

| Superficie | Veredicto | Reporte | Script |
|---|---|---|---|
| <superficie> | RESISTE | SE_ROMPE | reports/adversarial/<superficie>.md | reports/adversarial/<superficie>/ataque.<ext> |

### Rompió

1. [alta|media|baja] <ataque> — <request o pasos> — <esperado> — <obtenido> — <evidencia>

### No probado

- <ataque>: <motivo> — residual declarado, no verde

## Corrección

<!-- Solo si hubo hallazgos. Una sola pasada: fixer-review y test-review a la vez. -->

- **fixer-review**: <N> hallazgos — reports/fixer-review.md — commit <sha>
- **test-review**: <N> hallazgos de tests, <n> mutaciones, <n> regresiones — reports/test-review.md — commit <sha>
- **Gate en la rama**: build <r> · lint <r> · estándares <r> · tests afectados <r> · cobertura <n>% · test más lento <s> — logs <rutas>
- **Suite completa (CI)**: <link> — verde | roja (<tests>) | sin CI — sobre <sha>

| # | Origen | Hallazgo | Cambio | Test de regresión | Estado |
|---|---|---|---|---|---|
| 1 | código | ataque | tests | mutación | <...> | <archivo> | <test> | corregido |

## Confirmación — OK | FALLA

**Reporte**: .hd/<trabajo>/reports/confirmacion.md
**Commit**: <sha>

- **Mutaciones re-aplicadas**: <n> — ahora mueren: <n>
- **Scripts de ataque re-corridos**: <superficies> — resisten: <sí/no>

## Veredicto global

<!-- Verde: sin hallazgos abiertos + gate limpio (tests afectados, cobertura
     y tiempos) + CI verde sobre el commit corregido
     + confirmación OK. El orquestador carga hd-close automáticamente.
     Rojo después de la corrección: freno real con diagnóstico. -->
