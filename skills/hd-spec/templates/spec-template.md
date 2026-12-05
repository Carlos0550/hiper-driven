<!--
  Template de spec — Framework Hiper-driven (HD)
  Lo escribe el orquestador en hd-spec, después de la aprobación del humano en discovery.
  REGLA DURA: no contiene snippets de código ni la implementación.
  Comportamiento esperado y contratos: sí. Lógica: nunca.
  TESTS: cada ola de hd-implement termina con tests escritos desde los
  planes, que salen de los comportamientos de este spec. Cobertura >= 90%
  de líneas y ramas sobre lo tocado; ningún test por encima de 5 s.
-->

# Spec: <nombre-del-trabajo>

- **Humano**: <nombre>
- **Agente principal**: <quién conduce>
- **Modo**: directo | cambio chico | mega cambio (sigue al alcance: sube o baja con ruling)
- **Rama base**: <rama donde está parado el humano> @ <sha> — por repo involucrado
- **Rama de trabajo**: hd/<trabajo> — la crea hd-implement desde la rama base; el paquete es su primer commit
- **Remote**: <origin> | sin remote — por repo involucrado
- **Respaldo**: hd-backup/<trabajo> (se borra en el cierre) | no aplica (sin remote) — por repo involucrado
- **Build**: <comando de build o typecheck> | no aplica
- **Lint**: <comando de lint y formato> | no aplica
- **Estándares**: <comando único de chequeo: make check | pnpm verify | npm run check> | no aplica
- **Test** (suite completa, solo CI): <comando> | lo crea hd-suite-test (modo mínimo)
- **Tests afectados**: <comando> | lo crea hd-suite-test (modo mínimo) — lo único que corre en local
- **Cobertura**: <comando> | lo crea hd-suite-test (modo mínimo)
- **Suite**: existe (<runner>) | hd-suite-test en modo mínimo antes de la ola 1 (<runner>) — la cobertura global no condiciona la cadena
- **CI** (suite completa, nunca en local): <servicio> — <workflow> | la monta hd-suite-test en modo mínimo (<servicio>) | ninguna (riesgo)
- **Worktrees**: .git/hd-wt/<trabajo>/ — symlinks de dependencias: <node_modules | .venv | target | no aplica>
- **Baseline**: pendiente (se corre antes de la ola 1) | <sha> — <n> hallazgos preexistentes
- **Prototipo**: .hd/<trabajo>/prototype/ | no aplica (<motivo>)
- **Resumen visual al cierre**: sí | no — decidido por el humano en discovery
- **Technical spec**: .hd/<trabajo>/technical_spec.md
- **Estado**: .hd/<trabajo>/estado.md
- **Fecha**: <fecha>
- **Memoria**: .hd/memory.md (índice) + .hd/memory/<trabajo>.md (histórico, <N> entradas nuevas)
- **Aprobación**: aprobado por el humano en discovery; QA independiente en hd-implement

## Resumen del entendimiento

<!-- El resumen que el humano aprobó, con sus palabras y las del agente
     principal. Debe ser idéntico al que se aprobó en discovery. Si cambió, no es el
     mismo trabajo. -->

## Qué se va a hacer

<!-- El alcance concreto: qué se crea, qué se modifica, qué se elimina.
     Sin código. Comportamiento e interfaces en prosa. -->

## Por qué

<!-- La motivación del humano: qué problema resuelve, qué dolor quita,
     qué habilita. -->

## Alcance

### Entra

- <...>

### No entra

- <...>

### No se puede romper

- <...>

## Comportamientos

<!-- Cada comportamiento aprobado en discovery, numerado. Es la fuente de
     los planes y, a través de ellos, de los tests. -->

| # | Comportamiento | Dispara | Hace | Muestra | Si falla | Qué NO cambia |
|---|---|---|---|---|---|---|
| 1 | <...> | <...> | <...> | <...> | <...> | <...> |

## Criterios de aceptación

<!-- Lista verificable. Cada criterio se responde sí/no mirando el sistema
     (no leyendo el código), y cada uno termina cubierto por un test. -->

- [ ] <criterio 1>
- [ ] <criterio 2>

## Riesgos y mitigaciones

<!-- Datos, contratos rotos, consumidores afectados, performance, seguridad,
     despliegue. Qué puede salir mal y cómo se mitiga. -->

## Tests

- **Runner**: <...>
- **Cobertura mínima**: 90% de líneas y ramas sobre lo que toca cada ola
- **Tiempo por test**: objetivo 3 s, tope 5 s
- **Suite previa**: existe | hd-suite-test en modo mínimo antes de la ola 1 (runner, CI y test humo)

## Decisiones y supuestos

<!-- Las decisiones del humano (Q&A) y las auto-decisiones del modelo que el
     humano vio listadas en el resumen y aprobó con él. Los supuestos
     abiertos no deberían existir: si hay, el paquete no está listo. -->

### Auto-decisiones aprobadas en el resumen

- <decisión> — <por qué> — <cómo se revierte>

## Preguntas y respuestas (Q&A)

<!-- Registro COMPLETO de discovery: cada pregunta hecha (en rondas
     agrupadas) y la respuesta del humano. -->

### Research y verificación

<!-- Preguntas que nacieron del research y de la revisión del código. -->

1. **P:** <pregunta>
   **R:** <respuesta>
   **Memoria:** <entrada [decidido] o [hecho]>

### Preguntas de producto y arquitectura

1. **P:** <pregunta>
   **R:** <respuesta>
   **Memoria:** <entrada [decidido]>

## Datos en producción

<!-- Solo si el trabajo toca datos existentes:
     ¿hay datos en producción? ¿respaldo hecho? ¿prueba en seco? ¿ventana?
     ¿rollback? Respuestas del humano, con fecha. -->

## Prototipo

<!-- Si hay UI: ruta, cómo abrirlo, qué flujos/estados cubre, qué queda afuera.
     Si no hay UI: "No aplica (<motivo>)". -->

## Enmiendas

<!-- Vacío al crear. Se usa solo si el humano aprueba un cambio de
     alcance durante la ejecución. Cada enmienda: fecha, qué cambió, por qué,
     impacto y aprobación del humano. -->

## Aprobación

- **Fecha**: <fecha>
- **Aprobó**: resumen | prototipo | ambos
- **QA del contrato**: lo corre hd-implement (review-progress.md)
- **Observaciones**: <...>
