<!--
  Template de plan — Framework Hiper-driven (HD)
  Lo escribe el orquestador en hd-implement (fase 3), antes de armar las olas.
  REGLA DURA: sin lógica ni implementaciones. Comportamiento esperado: en prosa.
  EXCEPCIÓN (contratos): firmas exactas, nombres de tipos, constantes,
  valores literales y formatos se fijan acá cuando otras olas los consumen.

  El "Comportamiento esperado" es la fuente de dos cosas: los tests que
  escribe el equipo test-<zona> a la vez que los devs, y la revisión de la
  fase 4. Si falta un caso borde acá, falta su test.

  El plan es la unidad de trabajo de un agente dentro del team de su ola.
  El paralelismo se CALCULA con Archivos/Interfaces/Depende de: dos piezas
  comparten ola solo si no se pisan. Máximo 5 agentes por team.
-->

# Plan <NN>: <nombre-corto>

- **Ola**: <N>
- **Team**: <agente> — <pieza que implementa>
- **Comparte ola con**: <plan-NN / pieza | ninguno> — <por qué no se pisan: archivos o regiones disjuntas (si comparten archivo, cada uno es dueño de una región), sin interfaces cruzadas, sin estado mutable compartido>
- **Depende de**: Ola(s) <N-1, ...> — NUNCA de otra pieza de su misma ola
- **Toca datos existentes**: sí | no
- **Especialidad sugerida**: backend | frontend | datos | infra | full-stack

## Archivos (exactos, sin globs)

- **Crea (código)**: <ruta/exacta/archivo.ext>
- **Modifica (código)**: <ruta/exacta/existente.ext>
- **Elimina (código)**: <ruta/exacta/existente.ext> | no aplica
- **Tests (los escribe test-<zona>, a la vez que los devs)**: <ruta/exacta/del/test.ext> — crea | modifica

## Interfaces

- **Consume**: <qué usa de olas anteriores — firmas exactas>
- **Produce**: <qué expone para otras piezas del team o para olas posteriores — firmas exactas, tipos, constantes>

## Objetivo

<!-- Qué queda funcionando cuando este plan termina. Una o dos líneas. -->

## Alcance

<!-- Qué se toca y qué NO se toca. Los límites son para que los agentes del
     mismo team no se pisen: cada uno conoce los archivos de los demás. -->

## Comportamiento esperado (fuente de los tests y de la revisión)

<!-- En prosa, y numerado para que cada punto tenga su test:
     - entradas y salidas exactas;
     - cada regla y cada rama (qué condición, qué resultado);
     - casos borde;
     - errores y códigos;
     - qué NO cambia (comportamiento existente que los tests tienen que
       seguir protegiendo).
     Si falta algo, el plan no está listo: el test-<zona> no tiene de dónde
     sacar el esperado y la revisión no tiene contra qué comparar. -->

1. <regla o comportamiento>
2. <caso borde>
3. <error>

## Tests esperados

<!-- Qué tiene que cubrir el test-<zona>: un punto del comportamiento
     esperado → al menos un test. Los tests existentes que este plan puede
     afectar se listan para que sigan verdes. Tope: 5 s por test, objetivo 3. -->

- **Cubre**: <punto 1, 2, 3...>
- **Tests existentes que tienen que seguir verdes**: <rutas>

## Rulings y memoria que aplican

<!-- Las líneas exactas, copiadas, que el agente necesita. Su brief las
     lleva tal cual: el agente no lee el ledger ni la memoria. -->

- <Ruling: ...> | ninguno
- <[decidido] ...> | ninguna

## Criterios de aceptación

- [ ] <criterio 1>
- [ ] <criterio 2>

## Notas para el implementador

<!-- Contexto del spec y del codebase: restricciones, convenciones, trampas
     conocidas del lenguaje/librerías, interfaces congeladas con el resto
     del team.

     Contrato del dev-<zona> (no negociable):
     - trabaja en el worktree compartido de la ola, en su zona; puede leer
       lo de sus compañeros y corregirlo solo si está roto, anotándolo en
       el tablero;
     - NO ejecuta scripts de ningún tipo: ni build, ni lint, ni tests, ni
       migraciones, ni servidores. El orquestador corre la evidencia.
     - no commitea, no toca git;
     - NO escribe tests: los escribe el equipo test-<zona>, a la vez,
       desde este plan;
     - si el plan no dice qué pasa en un caso borde, reporta
       NECESITA_CONTEXTO; no inventa comportamiento;
     - NO escribe comentarios en el código. Si el archivo que toca ya los
       trae, los borra en ese cambio (salvo directivas de herramienta,
       shebang y licencia). -->
