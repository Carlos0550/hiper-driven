# Hiper-driven (HD)

**HD** es un framework de trabajo con agentes. Un **orquestador** descubre, especifica, orquesta, commitea y cierra; los **subagentes** investigan, arman el prototipo, implementan, escriben tests, revisan, atacan lo construido y corrigen. El humano aparece **en discovery**: trae el pedido, responde lo que solo él puede decidir y aprueba un único resumen con el prototipo. Después la cadena corre sola, en la misma conversación, hasta el cierre. Fuera de la cadena hay tres puertas más para el humano: la suite de tests (`hd-suite-test`), la vía rápida (`hd-fast-implement`) y la lupa (`hd-logic-comprehension`), que explica visualmente cualquier flujo que se quiera entender.

Dos pilares:

- **SDD (Spec Driven Development)**: ningún código se escribe sin un contrato que diga *qué*, *por qué* y *cómo se valida*.
- **Verificación en cuatro capas**:
  - **Estática**: build, lint y estándares en cada ola.
  - **Tests**: cada ola termina con tests escritos desde el plan, con 90% o más de cobertura de líneas y ramas sobre lo que toca y ningún test por encima de 5 segundos. En local corren solo los tests afectados; **la suite completa corre en la CI**, en la nube.
  - **Semántica**: revisores independientes leen el código y juzgan si los tests protegen algo o solo dan verde, con mutaciones de control como prueba.
  - **Adversarial**: un auditor levanta el proyecto en local e intenta romperlo.

El objetivo es **poder confiar en un trabajo hecho 100% por agentes**. Esa confianza viene de contratos versionados, olas chicas con sus tests, memoria compartida, evidencia fresca y revisores que nunca son opcionales.

---

## Cómo trabaja

```
                    HUMANO
        (decide lo que importa y aprueba el resumen)
                          |
                     ORQUESTADOR
          (descubre, especifica, orquesta,
           commitea, corre gates, cierra)
                          |
     +----------+---------+---------+
     |          |                   |
 research-*  prototipo (≤5)    ──── paquete con QA ───
                                    |
                        [hd-suite-test si no hay suite]
                                    |
                        planes + QA de planes
                                    |
                 por ola: devs (2-5) → tests (1-5) → gate
                                    |
       revisores de código + revisores de tests + auditor adversarial
                     (una tanda)  +  mutaciones de control
                                    |
                    fixer (código) ∥ test-review (tests)
                                    |
                               confirmación
```

| Quién | Qué hace | Qué no hace |
|---|---|---|
| **Orquestador** | Discovery, contrato, planes, olas, despacho, integración, commits, gates, mutaciones y cierre | **No escribe código de producción ni tests** |
| `research-<área>` | Investiga el sistema y devuelve evidencia con archivo:línea | No decide, no edita, no commitea |
| `proto-<pieza>` | Arma su parte del prototipo visual (hasta 5 en paralelo) | No toca el producto, no implementa |
| `qa-artefactos` / `qa-planes` | Audita el paquete (fase 2) y los planes (fase 3) | No escribe lo que audita |
| **Dev** (`dev-<zona>`) | Implementa su zona en el worktree compartido, en paralelo, y deja sus decisiones en el tablero | **No escribe tests, no ejecuta scripts**, no commitea |
| **Test** (`test-<zona>`) | Al terminar los devs, cubre el comportamiento de la ola desde el plan; corre solo sus archivos de test | No toca producción, no commitea |
| **Revisor de código** (`revisor-ola-<N>`) | Lee el diff de código de su ola y escribe hallazgos | No corrige, no ejecuta |
| **Revisor de tests** (`revisor-tests-ola-<N>`) | Juzga si los tests de su ola protegen el comportamiento y propone mutaciones de control | No corrige, no ejecuta |
| **Auditor adversarial** | Ataca el proyecto levantado en local: entradas imposibles, archivos que no se piden, permisos salteados, carreras, ráfagas | No edita el producto, no sale de local |
| **Fixer** (`fixer-*`) / `test-review` | Corrigen hallazgos: el fixer en producción, el escritor en tests | No rediseñan, no auditan, no commitean |

**El orquestador conduce; los subagentes hacen.** Ningún cambio de código de producción ni ningún test lo escribe el orquestador.

## La memoria del proyecto

`.hd/memory.md` es la memoria compartida del proyecto: hechos verificados y decisiones, en un archivo append-only que **escribe solo el orquestador** y **leen todos los subagentes**.

- Antes de investigar o preguntar, se consulta: lo que ya está ahí no se vuelve a buscar ni a preguntar.
- Cada hallazgo verificado entra como `[hecho]` con `archivo:línea`; cada respuesta del humano y cada auto-decisión aprobada en el resumen, como `[decidido]`.
- Si algo cambia, se agrega `[corrección]`; no se reescribe el pasado.
- Se commitea con el paquete y sobrevive a la conversación.

## Una conversación, sin humano en el medio

La cadena corre **entera en una conversación**: `hd-discovery` → `hd-spec` → `hd-implement` → `hd-review` → `hd-close`. El humano responde las preguntas y aprueba el resumen; con el paquete en QA verde, `hd-spec` carga `hd-implement` sola, sin pedirle nada.

**La fuente sigue siendo el paquete, no el chat.** Antes de encadenar, `hd-spec` vuelca al paquete o a la memoria todo lo que la implementación necesita y solo vive en la conversación. `hd-implement` re-deriva desde el paquete y el código, y lo que no está escrito ahí no existe para ella: así sobrevive a una compactación y se puede retomar en otra conversación con `hd-implement .hd/<trabajo>/`.

Después de la aprobación del resumen, el humano no vuelve a decidir nada. Solo lo despiertan un **freno real** (un cambio de alcance, un contrato roto, un diagnóstico que no converge), la **pregunta única por un modelo premium** sin permiso previo en la implementación, o el reporte final. **El presupuesto de contexto no es una pausa**: si se acorta, el orquestador delega más, lee por ruta y sigue.

## Las 5 fases

```
hd-discovery --> hd-spec --> hd-implement --> hd-review --> hd-close
   Fase 1         Fase 2       Fase 3          Fase 4        Fase 5
   humano         contrato     planes, olas    código, tests cierre
   decide         + QA         + tests + gate  + adversarial automático

                └──────── sigue sola, en la misma conversación ────────┘
```

### Fase 1: Discovery (la única con decisiones humanas)

El humano invoca la skill con su pedido. El orquestador:

1. **Delega un research automático** (`research-inicial`) que busca qué existe, dónde vive, quién lo consume, qué reglas de negocio y ramas tiene el código hoy, qué casos borde maneja y **si hay suite de tests**. El orquestador **verifica a mano** los 3-10 hallazgos que sostienen el diseño.
2. **Pregunta solo lo que es del humano**, en **rondas de hasta 4 preguntas**: lógica de negocio, comportamiento esperado, casos borde (*"si el pago se aprueba pero el stock se agotó en el medio, ¿qué pasa?"*), qué pasa si algo no se cumple, alcance, datos en producción y costos, y si querés el **resumen visual** al cierre. Cada pregunta viene con opciones y la recomendada primero.
3. **Decide lo técnico**: nombres, estructura y defaults razonables los decide el modelo y los muestra como **auto-decisiones** en el resumen. Lo que es caro si sale mal (público o privado, se cobra, borra datos) se pregunta.
4. **Si el repo no tiene suite de tests o CI**, pregunta acá el runner y el servicio de CI (GitHub Actions recomendado), con la recomendación de `hd-suite-test`, para que la cadena no tenga que volver a preguntar.
5. **Arma el prototipo visual con hasta 5 subagentes** coordinados.
6. **Muestra un resumen único**: comportamientos (qué los dispara, qué hacen, qué muestran, qué pasa si fallan, qué no cambia), auto-decisiones, tests, alcance, prototipo y modelos. **Una sola aprobación.** Con el OK, carga `hd-spec`.

Si el harness expone un catálogo de modelos (`list_subagent_models`), discovery arma la estrategia por tipo de tarea y la aprueba con el resumen: research con el más barato o rápido, implementación y tests con el mejor calidad/precio, QA y revisión con el de mayor calidad. **El catálogo no publica precios**: se buscan en internet. Los modelos de más de 5 USD por millón de tokens solo se usan con permiso explícito.

Un **spike** (validación de una idea) termina en discovery con una recomendación y no genera paquete.

### Fase 2: El paquete de contrato (autónoma)

Con el resumen aprobado, el orquestador escribe `spec.md` (con los comportamientos y la estrategia de tests), `technical_spec.md` (contexto, piezas, dependencias y contratos, **sin planes ni olas**), el ledger y el QA. Un **subagente QA** independiente audita el paquete. Con verde, deja el paquete listo **sin commitear y sin crear ramas**, y **carga `hd-implement` sola**, en la misma conversación.

### Fase 3: Implementación con teams y tests (autónoma, arranca sola después del spec)

1. **Crea la rama de trabajo** `hd/<trabajo>` desde la rama donde estás parado (`dev`, `testing` o la que sea) y hace del paquete su primer commit. Tu rama no recibe ni un commit.
2. **Re-deriva el paquete** contra el código.
3. **Monta la suite o la CI si faltan**: carga `hd-suite-test` con el runner y la CI que el humano eligió en discovery, sin preguntar.
4. **Corre el baseline**: build, lint, estándares, tests afectados, cobertura y tiempos en local, más la última corrida de la CI en la rama base.
5. **Escribe los planes**, con el comportamiento esperado numerado y los tests esperados, y `waves.md`. Un `qa-planes` independiente los audita.
6. **Ejecuta las olas en serie.** Cada ola tiene dos tiempos en un mismo worktree:
   - **Devs**: entre 2 y 5 trabajan a la vez, cada uno en su zona, con un **tablero** compartido donde anotan qué hicieron y por qué.
   - **Tests**: al terminar los devs, entre 1 y 5 `test-<zona>` **distintos de los devs** cubren el comportamiento de la ola **desde el plan, no desde el código**. Corren solo sus archivos de test.
7. **Consolida**: el orquestador hace dos commits (código y tests) y corre el gate: build, lint, estándares, comentarios, **tests afectados en verde, 90% o más de cobertura de líneas y ramas sobre lo que tocó la ola y ningún test por encima de 5 s**. El push al respaldo dispara la CI con la suite completa; la ola no la espera y sus rojos entran al gate siguiente o a la revisión. Si falla, hay una corrección con fixer; si sigue rojo, freno real.

**Esta fase no revisa.** La revisión independiente es la fase 4.

### Fase 4: Revisión (autónoma, una tanda)

En una sola tanda, avisando el costo en tokens:

- **Revisores de código**, uno por ola: seguridad, lógica, desviaciones del plan, estándares.
- **Revisores de tests**, uno por ola: ¿si alguien rompe esta regla, algún test se pone rojo? Buscan reglas sin test, tests que dan verde igual (sin assert real, mock de la unidad, esperado copiado del código), cobertura engañosa y tests lentos. Además proponen **mutaciones de control**: cambios mínimos que deberían romper un test.
- **Auditor adversarial**: levanta el proyecto en local e intenta romperlo como lo haría un usuario descuidado o malintencionado:
  - entradas imposibles;
  - archivos que no se piden;
  - inyecciones;
  - IDs ajenos, tokens vencidos y roles sin permiso;
  - doble envío y carreras;
  - **ráfagas de requests** para ver si hay límite de tasa y si el servidor aguanta, con tope y solo contra local.

Mientras tanto, el orquestador **aplica las mutaciones** en un worktree aparte: **una mutación que sobrevive con los tests de su área en verde prueba que el test no protege nada**. Antes de consolidar, lee la CI del trabajo: sus rojos son hallazgos.

Una sola corrección: el `fixer-review` toca producción y el `test-review` toca tests, a la vez. **Cada hallazgo corregido deja su test de regresión.** Después, gate (tests afectados en local y suite completa en la CI) y **confirmación**: las mutaciones que sobrevivieron ahora tienen que morir y los ataques que rompían, no romper. Si no, freno real. **No hay auditoría visual en la cadena.**

### Fase 5: Cierre (automática)

Cuando la revisión y la confirmación están en verde:

- limpia worktrees y stashes;
- **borra por completo los restos de `hd-e2e`** que hayan dejado trabajos anteriores: `.hd/e2e/` entero, versionado e ignorado, y sus líneas de `.gitignore`, en un commit propio;
- **arma el resumen visual del cambio, solo si lo pediste en discovery**: una web estática en `.hd/<trabajo>/resumen-visual/` con el antes y el después, el flujo nuevo, los arreglos, las piezas y cómo probarlo;
- commitea los artefactos que falten;
- **pushea siempre la rama de trabajo** `hd/<trabajo>` y **borra siempre la rama de respaldo**;
- **te deja parado en la rama de trabajo**, para que veas el trabajo en `git log` y decidas cuándo integrarlo a tu rama;
- rinde cuenta de los rulings.

**Nunca `--force`.**

## El paquete de contrato

Todo vive en `.hd/`:

```
.hd/
├── memory.md                # memoria del proyecto: hechos y decisiones (compartida)
├── suite/                   # mapa de reglas, estado y reportes de hd-suite-test
└── <trabajo>/
    ├── spec.md              # contrato con el humano (fase 2)
    ├── technical_spec.md    # brief para la implementación (fase 2)
    ├── prototype/           # referencia visual (solo si hay UI), con README
    ├── discovery/           # notas y reporte de research
    ├── plans/               # unidades de ejecución, con comportamiento esperado y tests (fase 3)
    ├── waves.md             # suite, planes, olas y teams (fase 3)
    ├── ledger.md            # decisiones, evidencia, rulings
    ├── review-progress.md   # QA del paquete, QA de planes, revisión, mutaciones, adversarial
    ├── resumen-visual/      # web que explica el cambio (fase 5, si se pidió)
    ├── reports/             # reportes de agentes, tableros, mutaciones, ataques
    └── logs/                # salidas largas (no se commitea)
```

| Archivo | Para quién | Qué contiene |
|---|---|---|
| `memory.md` | todos | hechos verificados y decisiones; se consulta antes de investigar o preguntar |
| `spec.md` | humano y revisores | qué, por qué, alcance, comportamientos, criterios, tests, Q&A, auto-decisiones, riesgos, datos, prototipo, enmiendas |
| `technical_spec.md` | implementación | misión, contexto verificado, piezas y dependencias, contratos, verificación y tests, trampas |
| `plans/` | devs, tests y revisores | archivos exactos, interfaces, comportamiento esperado numerado, tests esperados, criterios |
| `prototype/` | humano, revisores e implementadores | referencia visual y de comportamiento; no se copia al producto |
| `waves.md` | orquestador | re-derivación, suite, planes, teams de devs y de tests, olas, rulings |
| `ledger.md` | todos | baseline, suite, olas, cobertura, evidencia, pushes, rulings, enmiendas |
| `review-progress.md` | todos | QA del paquete y de planes, revisión de código y de tests por ola, mutaciones, auditoría adversarial, corrección y confirmación |
| `resumen-visual/` | humano | web estática que explica el cambio final (solo si se pidió en discovery) |

Los **worktrees** van en `.git/hd-wt/<trabajo>/`, fuera del árbol de trabajo. Los **logs** no se commitean.

## Los modos y el tamaño del trabajo

| | Directo | Cambio chico | Mega cambio |
|---|---|---|---|
| Señales típicas | 1-2 archivos, sin contratos nuevos, sin datos | Unas pocas piezas acotadas | Refactor masivo, módulos enteros, contratos compartidos, datos sensibles o en masa |
| Research | 1 área | 1 área | 1-3 áreas |
| Spec / technical spec | Breve | Breve | Completo |
| Planes (fase 3) | Uno, mínimo | Uno | Varios |
| Olas | Una, team chico | Una, team chico | Varias, en serie; hasta 5 devs y 5 de tests por ola |
| Tests | Por ola, 90% de lo tocado | Por ola, 90% de lo tocado | Por ola, 90% de lo tocado |
| Prototipo | Si hay UI | Si hay UI | Si hay UI |
| Revisión | Código + tests + adversarial | Código + tests + adversarial | Código + tests por ola + adversarial |
| Datos en producción | No aplica: si toca datos, sube a mega | Preguntar si aplica | Preguntar siempre; ola de datos al final, sola, con respaldo y prueba en seco |

**El default es el modo más chico que no mienta.** La señal decisiva para mega es **"¿puede dejar el sistema inconsistente a mitad de camino?"**.

**El modo sigue al alcance, en las dos direcciones.** Sube si aparece complejidad oculta. Baja si el alcance se achica: por ejemplo, era mega porque sumaba un módulo de autenticación y el humano decidió que eso no entra. Cada cambio de modo se anota con su motivo; "ya casi está" no es un motivo.

## Los gates

| Gate | Quién | Qué mira | Si falla |
|---|---|---|---|
| **G0: Paquete** | `qa-artefactos` | coherencia con lo aprobado, comportamientos completos, criterios verificables, technical spec suficiente, estrategia de tests, prototipo | una corrección; si sigue rojo, no se implementa |
| **G0b: Planes** | `qa-planes` | cobertura del spec, comportamiento esperado completo, tests previstos, zonas, olas | una corrección; si sigue rojo, freno real |
| **G1: Ola** | orquestador | build, lint, estándares, comentarios, **tests afectados, cobertura ≥ 90% de lo tocado, ningún test > 5 s** (la suite completa, en la CI) | una corrección con fixer y `hd-debug`; si sigue rojo, freno real |
| **G2: Revisión** | revisores de código y de tests por ola + auditor adversarial, en una tanda; mutaciones del orquestador | seguridad, lógica, desviaciones, tests que no protegen, mutaciones que sobreviven, ataques que rompen | una corrección (fixer ∥ test-review), cada hallazgo con su test de regresión |
| **G3: Confirmación** | orquestador | las mutaciones sobrevivientes mueren, los ataques ya no rompen, gate verde, CI verde | freno real con diagnóstico |
| **G4: Cierre** | orquestador | todo lo anterior en verde + rama de trabajo pusheada + resumen visual abierto sin errores (si se pidió) | freno real con diagnóstico al humano |

**Los revisores nunca son opcionales.** La independencia es parte del gate: el dev no escribe sus tests, el que revisa no corrige y el que corrige no audita.

## Reglas de oro (no negociables)

1. **El contrato manda.** Ningún código sin paquete aprobado. Ni el spec ni los planes contienen lógica; única excepción: firmas, tipos, constantes y formatos cuando son contrato (Ola 0).
2. **Al humano se le pregunta lo que es suyo**: negocio, comportamiento, casos borde, qué pasa si no se cumple, alcance, datos y costos. En rondas de hasta 4 preguntas, con la recomendada primero y la opción *"Necesito más contexto antes de decidir"*. Lo técnico lo decide el modelo y lo declara en el resumen.
3. **Un resumen, una aprobación.** Comportamientos, auto-decisiones y prototipo se aprueban juntos. El resumen es el contrato real del humano.
4. **El comportamiento esperado va antes que el código.** El plan fija en prosa, numerado, qué debe hacer el código. De ahí salen los tests y contra eso revisan los revisores.
5. **Los tests son obligatorios.** Cada ola termina con tests escritos por agentes distintos de los devs, desde el plan. Si el repo no tiene suite, primero `hd-suite-test`. **Cada test dura 5 segundos como máximo (objetivo: 3)**: un test por comportamiento, los casos parametrizados, sin red real, sin `sleep`, sin reloj real.
6. **Cobertura mínima: 90% de líneas y de ramas** sobre lo que toca cada ola; la global, que mide la CI, no baja. No se excluye lógica de negocio para llegar al número.
7. **Un test no certifica un bug.** El esperado sale del plan o del pedido, nunca de lo que el código devuelve.
8. **La cobertura no prueba nada sola.** En la revisión, las mutaciones de control muestran si los tests detectan una regla rota.
9. **Ola 0 (contratos) va primero y se cierra antes de seguir**, con sus tests. No es un checkpoint humano.
10. **El paralelismo vive dentro de la ola.** Devs a la vez en el mismo worktree con zonas, interfaces congeladas y tablero; después, el equipo de tests. **Las olas van en serie.**
11. **La ola de datos va última, sola, nunca en paralelo**: confirmación de datos en producción, respaldo y prueba en seco.
12. **El orquestador no escribe código de producción ni tests.** **Los devs y los fixers no ejecutan scripts.** Ejecutan para probar: los escritores de tests (solo sus archivos), el auditor adversarial y el agente de la vía rápida.
13. **Una corrección por gate.** Si después de corregir sigue rojo, es **freno real**. Para bugs, **3 fixes fallidos = cuestionar la arquitectura**.
14. **La unidad es la ola**: un worktree, dos commits (código y tests) y un gate. Los commits van **antes** del gate.
15. **Todo trabajo va en una rama nueva, creada desde donde estás parado**: `hd/<trabajo>` en la cadena, `hd-fast/<slug>` en la vía rápida. Tu rama no recibe commits. **Solo se pushea la rama de trabajo y `hd-backup/<trabajo>`**: nunca la rama base, nunca la default, jamás `main` ni `master`, nunca `--force`.
16. **Ninguna afirmación de éxito sin evidencia fresca en ese turno.**
17. **La independencia no se negocia.** El dev no escribe sus tests; el revisor no implementó su ola; el auditor no participó de la implementación; el fixer no audita.
18. **El auditor adversarial ataca solo en local**, con tope en las ráfagas, y cada cosa que rompe y se corrige deja su test de regresión.
19. **La memoria compartida se consulta y se actualiza.** Nada se busca dos veces ni se pregunta dos veces.
20. **El ledger es la memoria del trabajo.** Sobrevive a la compactación de contexto.
21. **Los artefactos `.hd/` van al commit**, salvo que el humano lo pida o git los ignore.
22. **Los commits por ola se conservan.** Nadie los colapsa ni los reescribe.
23. **El orquestador no le narra el día a día al humano.** El humano recibe el reporte final o un freno real.
24. **Una conversación, y la fuente es el paquete.** `hd-spec` carga `hd-implement` sola; la implementación trabaja desde el paquete y el código, no desde el chat.
25. **El modo sigue al alcance**: sube con la complejidad y baja cuando el alcance se achica, siempre con el motivo anotado.
26. **El contexto es el costo, no un tope.** Planes, diffs y logs se pasan por ruta.
27. **El cierre deja el repo limpio**: sin worktrees, sin stashes del trabajo y sin restos de `hd-e2e`. Te deja parado en la rama de trabajo y, si lo pediste en discovery, entrega el cambio explicado en `.hd/<trabajo>/resumen-visual/`.
28. **Cada tarea delegada lleva el modelo que le corresponde.** Los precios se verifican en internet; los premium (más de 5 USD/M) solo con permiso explícito.
29. **Entender no es tocar.** La lupa (`hd-logic-comprehension`) es solo lectura y se invoca solo a mano.
30. **Ningún comentario en el código ni en los tests.** Excepciones: directivas de compilador, linter o formatter, shebang y licencias.
31. **La suite completa nunca corre en local**, salvo dentro de `hd-suite-test`, que la está creando: puede tardar de 20 a 50 minutos y tomar toda la máquina. En local corren los tests afectados; la suite completa la corre la CI en cada push de una rama de trabajo. Sin CI, no corre en ningún lado y es un riesgo que se reporta.

## La suite de tests: `hd-suite-test`

`hd-suite-test` monta la suite de tests automatizados de un repo, o de un workspace con varios repos conectados, cuando no existe o no llega al 90%, y la CI que la corre en la nube. **La invoca el humano a mano**, o la cadena cuando el repo no tiene suite o CI: `hd-implement` antes de la ola 1 y `hd-fast-implement` antes del cambio.

- **El runner lo elige el humano.** La skill le explica qué opciones encajan en su ecosistema (pytest, Jest, Vitest, Playwright, JUnit, `go test`…), cuál recomienda y por qué. En la cadena, la pregunta se hace en discovery y no se repite.
- **La premisa**: una función con muchos `if`, `case` y helpers es la cicatriz de bugs y casos borde que costó resolver. Cada rama es una regla y tiene su test.
- **Agentes mapeadores** recorren la app de punta a punta: reglas, ramas, bordes, errores, contratos entre repos y **bugs viejos según git**, que se convierten en tests de regresión obligatorios.
- **Escritores por área** cubren cada regla, en paralelo, y corren solo sus archivos.
- **90% de líneas y ramas**, por repo y por módulo de núcleo. **Ningún test pasa de 5 segundos** (objetivo: 3): nada de un test que recorre veinte casos asíncronos en un loop.
- **No toca código de producción.** Lo que parece un bug queda como fallo esperado más hallazgo para el humano; lo no testeable sin refactor, también.
- **Es la única skill que corre la suite completa en local**, porque la está creando. Deja montados el comando de **tests afectados** (lo único que corre en local en el resto de HD) y la **CI** que corre la suite completa en cada push de `hd/**`, `hd-fast/**` y `hd-backup/**`. Recomendada: **GitHub Actions**, la más barata (gratis en repos públicos y con minutos incluidos en privados); alternativas: GitLab CI, Bitbucket Pipelines, CircleCI o Buildkite, según dónde viva el repo.

## La vía rápida: `hd-fast-implement`

Para cambios directos sobre algo ya construido está `hd-fast-implement`, una **vía rápida fuera de la cadena de 5 fases**. **La invoca el humano**, en cualquier conversación, cuando quiere velocidad y no trazabilidad.

Tiene **cinco pasos por cambio**:

1. **Preguntas cortas**: solo si el pedido es ambiguo, más el runner si el repo no tiene suite.
2. **Contexto y suite**: el agente crea la rama `hd-fast/<slug>` desde donde estás parado, lee el código, las convenciones, git y la memoria, toma el baseline de los tests afectados y de la CI de la base, y abre el registro. **Si no hay suite o CI, primero `hd-suite-test`**, sin excepción.
3. **Implementación**: el **mismo agente** hace el cambio, sin subagentes de trabajo.
4. **Tests**: el mismo agente escribe los tests que cubren el cambio y corre los tests afectados: verde, 90% de lo tocado y nada por encima de 5 s. La suite completa la corre la CI cuando se pushea la rama; la entrega lleva el link de esa corrida. El commit lleva código y tests juntos.
5. **Entrega**: pushea `hd-fast/<slug>`, te deja parado en ella y te dice "probalo", "está listo" o "no está listo".

| | HD (flujo completo) | Vía rápida |
|---|---|---|
| Spec, technical spec y planes | Sí | No |
| Prototipo | Si hay UI | No |
| Rama y worktree | Rama nueva `hd/<trabajo>` y un worktree por ola | Rama nueva `hd-fast/<slug>`, sin worktree |
| Tests | Por ola, escritos por agentes aparte | Por cambio, escritos por el mismo agente |
| Commit | Código y tests por ola | Uno por cambio (código + tests), más el del registro |
| Revisión | Código + tests + mutaciones + adversarial | No hay, ni auditoría visual: el comportamiento lo cubren los tests |
| Artefactos `.hd/` | Paquete, planes, waves, ledger | Un registro por cambio en `.hd/fast/` |
| Para qué | Trabajo que tiene que ser confiable | Cambio que el humano asume, con su red de tests |

**Nada bloquea, salvo la falta de tests**: si el cambio es grande, riesgoso o mezcla objetivos, se registra el riesgo y se sigue. La decisión de usar la vía rápida es del humano, y la responsabilidad también.

## La lupa: `hd-logic-comprehension`

Cuando el humano la invoca a mano, **`hd-logic-comprehension`** convierte el pedido («armá el mapa del flujo de pago») en una **web estática** que muestra:

- el mapa de capas;
- el flujo paso a paso;
- las reglas de negocio;
- los casos borde;
- los hallazgos (bugs, validaciones faltantes, riesgos);
- el impacto.

Se guarda en `.hd/logic/<fecha>-<slug>/` y se abre con doble clic.

- **Se invoca solo a mano, nunca sola.** «Explicame» o «cómo funciona» se contestan en el chat.
- **Es solo lectura.** No modifica código, no crea rama, spec, olas ni tests, y no arregla lo que encuentra.
- **Cada afirmación lleva `archivo:línea`.**

## El costo: dónde se va el tiempo

El costo crece con **el contexto del orquestador**, no con el de sus subagentes. Cinco reglas lo mantienen acotado:

- **Subagentes para el trabajo pesado**: investigación, prototipo, implementación, tests, revisión, ataque y corrección. La vía rápida es la excepción.
- **Sin traspaso manual**: la implementación arranca sola después del spec, pero trabaja desde el paquete, no desde el chat de discovery.
- **Sin scripts en los devs**: el orquestador corre el gate una vez sobre la rama. Los escritores de tests corren solo sus archivos.
- **Tests rápidos por diseño**: 5 s de tope por test, así los tests afectados entran en cada gate y las mutaciones cuestan segundos.
- **La suite completa, en la nube**: nunca en local fuera de `hd-suite-test`. La máquina queda libre y la CI corre mientras el trabajo sigue.
- **Rutas, no contenido**: planes, diffs y logs se leen por ruta.

## Ramas, respaldo y push

Todo trabajo va en **una rama nueva, creada desde donde estás parado**: `dev`, `testing`, la default o la que sea. Tu rama no recibe ni un commit.

| Pregunta | Respuesta |
|---|---|
| **Quién crea la rama** | `hd-implement` (`hd/<trabajo>`), `hd-fast-implement` (`hd-fast/<slug>`) o `hd-suite-test` invocada a mano (`hd/suite-test`). `hd-spec` deja el paquete sin commitear: es el primer commit de la rama de trabajo. |
| **Qué se pushea** | Solo la rama de trabajo y `hd-backup/<trabajo>`. **Nunca** la rama base, la default, `main` ni `master`. **Nunca `--force`.** |
| **Respaldo** | Mientras corre la cadena, cada commit se sube a `hd-backup/<trabajo>` (si hay remote). Si falla, no frena: queda en el ledger. |
| **Al cerrar** | `hd-close` pushea `hd/<trabajo>`, borra siempre `hd-backup/<trabajo>` y te deja parado en la rama de trabajo. |
| **Integrar** | Lo decidís vos: merge local o PR hacia tu rama. HD no mergea. |
| **Sin remote** | No hay respaldo ni push: todo queda en la rama local. |

## Estructura del repo

```
hiper-driven/
├── README.md
├── LICENSE
└── skills/                    # cada skill es autocontenida: copiás la carpeta y listo
    ├── hd-discovery/          # Fase 1: research, preguntas en rondas, auto-decisiones, prototipo, aprobación única
    │   ├── SKILL.md
    │   └── templates/         # notas, research, README de prototipo
    ├── hd-spec/               # Fase 2: paquete autónomo y QA; carga hd-implement sola
    │   ├── SKILL.md
    │   └── templates/         # spec, technical spec
    ├── hd-implement/          # Fase 3: suite, planes, olas con devs y equipo de tests, gate con cobertura
    │   ├── SKILL.md
    │   └── templates/         # plan, waves.md
    ├── hd-review/             # Fase 4: revisores de código y de tests, mutaciones, auditor adversarial
    │   ├── SKILL.md
    │   └── templates/         # review-progress.md
    ├── hd-close/              # Fase 5: cierre automático, push de la rama de trabajo, limpieza y resumen visual opcional
    │   ├── SKILL.md
    │   └── templates/         # web del resumen visual (index.html, styles.css, app.js)
    ├── hd-suite-test/         # Independiente: monta la suite de tests (90%, 5 s por test)
    ├── hd-debug/              # Transversal: causa raíz y test de regresión antes que fix
    ├── hd-fast-implement/     # Vía rápida (fuera de la cadena): pedido directo del humano, con tests
    └── hd-logic-comprehension/ # Fuera de la cadena: explica un flujo con una web
        ├── SKILL.md
        └── templates/          # mapa de lógica (index.html, styles.css, app.js)
```

## Instalación

Las skills usan el formato portable `SKILL.md` (frontmatter YAML + markdown), compatible con la mayoría de agentes:

- **Claude Code / agentes con skills nativas**: copiá cada carpeta de `skills/` a tu directorio de skills (p. ej. `~/.claude/skills/`).
- **DeepSeek Harness**: copiá las carpetas a tu directorio de skills y cargalas con la herramienta `skill`.
- **Cualquier otro agente**: el contenido es markdown puro; referenciarlo o pegarlo al inicio del trabajo funciona igual.

Las skills que usan templates los llevan **empaquetados en su propia carpeta** (`<skill>/templates/`, referenciados relativos al SKILL.md): copiando la carpeta de la skill alcanza.

## Contribuir

HD nace de la práctica diaria; si lo iterás y mejorás, los PRs son bienvenidos. Las skills están escritas en español a propósito (es el idioma de trabajo de su autor); una traducción al inglés es una contribución válida.

## Licencia

[MIT](LICENSE).
