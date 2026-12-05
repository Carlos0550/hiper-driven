<!--
  Template de waves.md — Framework Hiper-driven (HD)
  Lo escribe el orquestador en hd-implement, desde el paquete (no el chat),
  antes de la ola 1. Es su plan de ejecución: re-derivación, suite,
  planes, equipos y olas. No cambia el alcance.

  MODELO DE EJECUCIÓN:
  - Olas en serie: una ola se lanza con la anterior cerrada (commit, gate
    verde, worktree borrado).
  - Dentro de la ola, de 1 a 5 devs y de 1 a 5 test-<zona> se despachan a
    la vez. Los tests salen del plan; cuando los devs terminan, los de tests
    los corren y completan la cobertura sobre el diff.
  - Cada agente recibe solo su brief (.hd/<trabajo>/briefs/<agente>.md).
  - Los devs no ejecutan scripts. Los test-<zona> y los fixers corren solo
    los tests de sus archivos. Nadie commitea salvo el orquestador: un
    commit por ola y gate.sh (una línea de salida). La suite completa
    nunca corre en local: la corre la CI.
  - Modelos: en Claude Code, la tabla fija de la skill; en otro harness,
    los que eligió el humano ([decidido] Modelos en la memoria).
-->

# Waves: <trabajo>

- **Paquete**: .hd/<trabajo>/
- **Modo**: directo | cambio chico | mega cambio (cambios: <de → a, motivo>)
- **Rama de trabajo**: hd/<trabajo> (desde <rama base> @ <sha>)
- **Fecha**: <fecha>
- **Estado**: en curso | cerrado

## Re-derivación

- **Leí**: estado.md, technical_spec.md, spec.md, prototype/README
- **Verifiqué en el código**: <entry points, contratos, datos, comandos, consumidores, convenciones>
- **Coincide**: <...>
- **No coincide**: <...> → <ruling / enmienda / freno real>
- **Baseline**: <sha> — <n> hallazgos (<firmas>) — afectados <verdes>/<total> — CI base: <run> <verde | n rojos | sin corridas | sin CI>

## Suite, CI y gate

- **Runner**: <runner> — <memoria | ruling>
- **Comandos**: tests afectados (local): <...> · cobertura: <...> · suite completa: solo CI
- **CI**: <servicio> — <workflow> | montada con hd-suite-test (modo mínimo) | ninguna (riesgo)
- **Gate**: .hd/<trabajo>/herramientas/gate.sh

## Modelos

- **Harness**: Claude Code (tabla fija) | <otro> (elegidos por el humano — memoria)
- **Mecánico / research**: <modelo, esfuerzo>
- **Devs, tests, fixers**: <modelo, esfuerzo>
- **QA del contrato**: <modelo, esfuerzo>
- **Excepciones pedidas por el humano**: <modelo, rol, fecha> | ninguna

## Planes

- **Planes**: .hd/<trabajo>/plans/ (<N>)
- **QA del contrato y los planes**: APROBADO | DENEGADO → corrección → APROBADO — review-progress.md
- **Commit**: <sha de "planes y olas">

## Equipos por ola

| Ola | Agente | Zona (crea / modifica región) | Modelo | Produce | Consume | Depende de | Datos | Lockfile |
|---|---|---|---|---|---|---|---|---|
| 1 | dev-<zona> | ... | <modelo> | ... | ... | — | no | no |
| 1 | test-<zona> | tests de plan-01, plan-02: <archivos> | <modelo> | — | plan | — | no | no |

## Olas

| Ola | Equipo | Base | Estado | Commit | Gate | Cobertura | Test más lento | Tablero |
|---|---|---|---|---|---|---|---|---|
| 0 | <agentes> | <sha> | pendiente | — | — | — | — | — |
| 1 | <agentes> | <sha> | pendiente | — | — | — | — | — |

<!-- Tablero: <worktree>/.hd-ola-<N>.board.md, una línea por entrada:
     HH:mm | <agente> | <archivo:región> | <qué hice o decidí> | <por qué> | <impacto>
     Al cerrar la ola se copia a reports/ola-<N>-tablero.md y se borra del worktree. -->

## Ola 0 — contratos

- **Aplica**: sí | no
- **Plan(es)**: <...>
- **Gate**: <resultado>

## Ola de datos

- **Aplica**: sí | no
- **Confirmación del humano**: <fecha>
- **Respaldo / prueba en seco**: <...>
- **Resultado**: <...>

## Rulings y enmiendas

<!-- Una línea por ruling vigente; el detalle está en ledger.md. -->

- **Ruling**: <qué> — <por qué> — <qué cuesta si te equivocaste>
- **Enmienda**: <fecha> — <qué> — <aprobación> — <impacto>

## Estado final

<!-- Olas cerradas, agentes en total, commits, gate final (cobertura, test
     más lento), worktrees: 0, respaldo, CI del último push.
     Siguiente: hd-review en una conversación nueva. -->
