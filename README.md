# Hiper-driven (HD)

**HD** es un framework de trabajo con agentes. Un **orquestador** descubre, especifica, orquesta, commitea y cierra; los **subagentes** investigan, arman el prototipo, implementan, escriben tests, revisan, atacan lo construido y corrigen. El humano aparece **en discovery**: trae el pedido, responde lo que solo él puede decidir y aprueba un único resumen con el prototipo. Después la cadena corre sola, en tres conversaciones: discovery y spec en la primera, la implementación en una segunda y la revisión y el cierre en una tercera. Cada fase le deja al humano la línea exacta para abrir la siguiente. Fuera de la cadena hay tres puertas más para el humano: la suite de tests (`hd-suite-test`), la vía rápida (`hd-fast-implement`) y la lupa (`hd-logic-comprehension`), que explica visualmente cualquier flujo que se quiera entender.

Dos pilares:

- **SDD (Spec Driven Development)**: ningún código se escribe sin un contrato que diga *qué*, *por qué* y *cómo se valida*.
- **Verificación en cuatro capas**:
  - **Estática**: build, lint y estándares en cada ola.
  - **Tests**: cada ola termina con tests escritos desde el plan, con 90% o más de cobertura de líneas y ramas sobre lo que toca y ningún test por encima de 5 segundos. En local corren solo los tests afectados; **la suite completa corre en la CI**, en la nube.
  - **Semántica**: revisores independientes leen el código y juzgan si los tests protegen algo o solo dan verde, con mutaciones de control como prueba.
  - **Adversarial**: si el trabajo abrió superficie nueva, un auditor levanta el proyecto en local e intenta romperla.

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
 research-*  prototipo (≤5)       paquete
                                    |
             ── conversación nueva: hd-implement ──
                                    |
              [hd-suite-test modo mínimo si falta runner o CI]
                                    |
                     planes + QA del contrato (uno)
                                    |
              por ola: devs (1-5) ∥ tests (1-5) → gate.sh
                                    |
             ── conversación nueva: hd-review + hd-close ──
                                    |
      revisor de código + revisor de tests + mutaciones (≤5)
             (+ auditor adversarial si hay superficie nueva)
                                    |
               fixers (≤15 hallazgos c/u) ∥ test-review
                                    |
                         confirmación → cierre
```

| Quién | Qué hace | Qué no hace |
|---|---|---|
| **Orquestador** | Discovery, contrato, planes, olas, briefs, despacho, integración, commits, gates, inspección visual de la revisión y cierre | **No escribe código de producción ni tests** |
| `research-<área>` | Investiga el sistema y devuelve evidencia con archivo:línea | No decide, no edita, no commitea |
| `proto-<pieza>` | Arma su parte del prototipo visual (hasta 5 en paralelo) | No toca el producto, no implementa |
| `qa-contrato` | Audita, una vez, el paquete y los planes antes de la ola 1 | No escribe lo que audita |
| **Dev** (`dev-<zona>`) | Implementa su zona en el worktree de la ola y deja sus decisiones en el tablero | **No escribe tests, no ejecuta scripts**, no commitea |
| **Test** (`test-<zona>`) | Escribe los tests desde el plan a la vez que los devs; después los corre y completa la cobertura sobre el diff | No toca producción, no commitea |
| **Revisor de código** / **de tests** | Uno de cada uno por trabajo (hasta 3 por zona si el diff es grande); hallazgos en JSONL | No corrigen, no ejecutan |
| `mutaciones` | Hasta 5 mutaciones de control sobre las reglas de mayor riesgo | No corrige, no toca la rama |
| **Auditor adversarial** | Solo si hay superficie nueva: la ataca en local con scripts | No edita el producto, no sale de local |
| **Fixer** (`fixer-*`) / `test-review` | Corrigen hallazgos (paquetes de hasta 15): el fixer en producción, el escritor en tests; corren solo los tests de sus archivos | No rediseñan, no auditan, no commitean |

**El orquestador conduce; los subagentes hacen.** Ningún cambio de código de producción ni ningún test lo escribe el orquestador.

## La memoria del proyecto

La memoria tiene dos partes, para que leerla no cueste más que el trabajo:

- **`.hd/memory.md`, el índice**: corto (idealmente menos de 150 líneas), con los hechos y decisiones **vigentes** del proyecto —runner, CI, modelos, convenciones, preferencias—. Se lee entero.
- **`.hd/memory/<trabajo>.md`, el histórico de cada trabajo**: de solo agregar, con lo verificado (`[hecho]` con `archivo:línea`), lo decidido (`[decidido]`) y las correcciones. No se lee entero: se busca con `grep`.

La escribe solo el orquestador. Antes de investigar o preguntar, se consulta: lo que ya está no se vuelve a buscar ni a preguntar. Los subagentes no la leen: su brief trae copiadas las líneas que les aplican.

Cada trabajo tiene además **`estado.md`** (corto, se reescribe: fase, paso, comandos, modelos, rulings vigentes, riesgos) y **`ledger.md`** (log de solo agregar). Las fases arrancan leyendo `estado.md`, no el ledger.

## Tres conversaciones, sin humano en el medio

| Conversación | Fases | Cómo arranca |
|---|---|---|
| 1 | `hd-discovery` → `hd-spec` | el humano invoca discovery con su pedido |
| 2 | `hd-implement` | el humano abre una conversación nueva con `hd-implement .hd/<trabajo>/` |
| 3 | `hd-review` → `hd-close` | el humano abre una conversación nueva con `hd-review .hd/<trabajo>/` |

**Por qué se corta:** cada turno del orquestador relee todo su contexto. Con discovery y spec cargados, cada turno de las olas cuesta el doble; con las olas cargadas, cada turno de la revisión, también. Arrancar cada tramo con el contexto limpio es lo que más baja el costo. El traspaso es una línea que deja la fase anterior; el humano no decide nada.

**La fuente es el paquete, no el chat.** Antes del traspaso, la fase vuelca al paquete, a `estado.md` o a la memoria todo lo que la siguiente necesita. Lo que no está escrito no existe para ella; por eso también sobrevive a una compactación.

Después de la aprobación del resumen, el humano no vuelve a decidir nada. Solo lo despiertan un **freno real** (un cambio de alcance, un contrato roto, un diagnóstico que no converge) o el reporte final.

## Modelos por rol

**Primero manda la regla de delegación del proyecto**, si tiene una (en `CLAUDE.md`, `AGENTS.md`, `.claude/rules/` o una skill de delegación para las `hd-*`, como un proyecto que corre sus subagentes en Ollama): para los roles que cubre, se hace lo que dice ella. La tabla completa el resto.

**En Claude Code** la tabla es fija y no se pregunta:

| Rol | Modelo | Esfuerzo |
|---|---|---|
| Research, mapeo, mutaciones y tareas mecánicas | Haiku | medium |
| Prototipo, devs, tests, fixers | Sonnet | medium |
| QA del contrato, revisores, auditor adversarial | Opus | high |
| Orquestador (la sesión del humano) | Opus recomendado | medium |

Fable, o cualquier modelo por encima de Opus, solo si el humano lo pide por nombre para un rol.

**En cualquier otro harness**, el orquestador pregunta en discovery, una vez por proyecto, qué modelo usar para cada grupo de roles (mecánico, implementación y tests, auditoría) entre los que ofrece el harness, con una recomendación. La respuesta queda en el índice de la memoria y ninguna fase vuelve a preguntar.

## Las 5 fases

```
hd-discovery --> hd-spec  ||  hd-implement  ||  hd-review --> hd-close
   Fase 1         Fase 2         Fase 3            Fase 4        Fase 5
   humano         contrato       planes, QA,       código,       cierre
   decide                        olas + tests      tests, mut.   automático

            || = conversación nueva (el humano la abre con la línea que deja la fase)
```

### Fase 1: Discovery (la única con decisiones humanas)

El humano invoca la skill con su pedido. El orquestador:

1. **Delega un research automático** (`research-inicial`) que busca qué existe, dónde vive, quién lo consume, qué reglas de negocio y ramas tiene el código hoy, qué casos borde maneja y **si hay runner de tests y CI**. El orquestador **verifica a mano** los 3-10 hallazgos que sostienen el diseño.
2. **Pregunta solo lo que es del humano**, en **rondas de hasta 4 preguntas**: lógica de negocio, comportamiento esperado, casos borde (*"si el pago se aprueba pero el stock se agotó en el medio, ¿qué pasa?"*), qué pasa si algo no se cumple, alcance, datos en producción y costos, y si querés el **resumen visual** al cierre. Cada pregunta viene con opciones y la recomendada primero.
3. **Decide lo técnico**: nombres, estructura y defaults razonables los decide el modelo y los muestra como **auto-decisiones** en el resumen. Lo que es caro si sale mal (público o privado, se cobra, borra datos) se pregunta.
4. **Si el repo no tiene runner de tests o CI**, pregunta acá cuáles (GitHub Actions recomendado), con la recomendación de `hd-suite-test`, para que la cadena no tenga que volver a preguntar. Fuera de Claude Code, pregunta también los modelos por rol si la memoria no los tiene.
5. **Arma el prototipo visual con hasta 5 subagentes** coordinados.
6. **Muestra un resumen único**: comportamientos (qué los dispara, qué hacen, qué muestran, qué pasa si fallan, qué no cambia), auto-decisiones, tests, alcance, prototipo y modelos. **Una sola aprobación.** Con el OK, carga `hd-spec`.

Un **spike** (validación de una idea) termina en discovery con una recomendación y no genera paquete.

### Fase 2: El paquete de contrato (autónoma)

Con el resumen aprobado, el orquestador escribe `spec.md` (con los comportamientos y la estrategia de tests), `technical_spec.md` (contexto, piezas, dependencias, contratos y superficie nueva, **sin planes ni olas**), `estado.md` y el ledger. Hace un chequeo propio (el QA independiente es uno solo y corre en la fase 3), deja el paquete **sin commitear y sin crear ramas**, y le pide al humano que abra una conversación nueva con `hd-implement`.

### Fase 3: Implementación con equipos y tests (autónoma, conversación nueva)

1. **Crea la rama de trabajo** `hd/<trabajo>` desde la rama donde estás parado y hace del paquete su primer commit. Tu rama no recibe ni un commit.
2. **Re-deriva el paquete** contra el código.
3. **Si falta el runner o la CI**, carga `hd-suite-test` en **modo mínimo** (runner, cobertura, timeout, CI y un test humo). La cobertura global del repo no dispara nada: el 90% se exige sobre lo que toca cada ola.
4. **Arma `gate.sh`**, un script que corre todo el gate y devuelve una línea, y corre el baseline sobre lo que se va a tocar.
5. **Escribe los planes** y `waves.md`. Un único `qa-contrato` independiente audita el paquete y los planes juntos.
6. **Ejecuta las olas en serie.** En cada ola, todos a la vez en un mismo worktree, cada uno con su brief:
   - **Devs**: de 1 a 5, uno por pieza que arranca sin esperar a nadie, con un **tablero** compartido.
   - **Tests**: de 1 a 5 `test-<zona>` **distintos de los devs** escriben los tests **desde el plan**. Cuando los devs terminan, los corren y completan la cobertura sobre el diff.
7. **Consolida**: un commit por ola y `gate.sh`: build, lint, estándares, comentarios, **tests afectados en verde, 90% o más de cobertura de lo que tocó la ola y ningún test por encima de 5 s**. El push al respaldo dispara la CI; la ola no la espera. Si falla, una corrección con fixer y un retoque mecánico; si sigue rojo, freno real.
8. **Traspasa**: deja `estado.md` al día y le pide al humano que abra una conversación nueva con `hd-review`.

**Esta fase no revisa.** La revisión independiente es la fase 4.

### Fase 4: Revisión (autónoma, conversación nueva, proporcional)

En una sola tanda:

- **Un revisor de código y uno de tests** para todo el trabajo (hasta 3 de cada uno, por zona, si el diff pasa de ~1500 líneas). Devuelven hallazgos en JSONL.
- **Un agente de mutaciones**: hasta 5 mutaciones de control sobre las reglas de mayor riesgo. **Una mutación que sobrevive prueba que el test no protege nada.**
- **Auditor adversarial, solo si el trabajo abrió superficie nueva** (endpoints, formularios, uploads, permisos, parsers): entradas imposibles, archivos que no se piden, inyecciones, IDs ajenos, carreras y ráfagas con tope, siempre en local.
- **Inspección visual, solo si el trabajo cambió vistas del frontend.** La hace el orquestador mientras espera la tanda, sin agente aparte. Un script de Playwright recorre las vistas del trabajo en escritorio (1920), notebook (1366) y móvil (390), saca capturas y detecta solo links y botones que no llevan a ningún lado, elementos pegados al borde, scroll horizontal, imágenes rotas y errores de consola. El orquestador mira cada captura una vez contra el prototipo y el spec: alineación, márgenes, jerarquía, cosas que se pisan o se cortan. **Un defecto visible es media y se corrige**, no es "cosmético".

Un script consolida los JSONL en una lista única. **Se corrigen las alta y media; las bajas se registran** y van al cierre. Una sola corrección: fixers en paquetes de hasta 15 hallazgos y un `test-review` a la vez, **cada hallazgo corregido con su test de regresión**. Después, `gate.sh`, **una sola espera de la CI** y **confirmación**: las mutaciones que sobrevivían mueren, los ataques que rompían ya no rompen y las vistas que fallaban se ven bien (se re-corre el script y se miran solo esas capturas). Si no, freno real. Con verde, carga `hd-close` en la misma conversación.

### Fase 5: Cierre (automática)

Cuando la revisión y la confirmación están en verde:

- limpia worktrees y stashes;
- **arma el resumen visual del cambio, solo si lo pediste en discovery**: una web estática en `.hd/<trabajo>/resumen-visual/` con el antes y el después, el flujo nuevo, los arreglos, las piezas y cómo probarlo;
- actualiza la memoria (histórico del trabajo e índice) y commitea los artefactos que falten;
- **pushea siempre la rama de trabajo** `hd/<trabajo>` y **borra siempre la rama de respaldo**;
- **te deja parado en la rama de trabajo**, para que decidas cuándo integrarlo;
- rinde cuenta de los rulings y de las bajas registradas.

**Nunca `--force`.**

## El paquete de contrato

Todo vive en `.hd/`:

```
.hd/
├── memory.md                # índice de la memoria: lo vigente del proyecto (corto)
├── memory/<trabajo>.md      # histórico de cada trabajo (se busca con grep)
├── suite/                   # estado de hd-suite-test (y mapas, en modo completo)
└── <trabajo>/
    ├── spec.md              # contrato con el humano (fase 2)
    ├── technical_spec.md    # brief para la implementación (fase 2)
    ├── prototype/           # referencia visual (solo si hay UI), con README
    ├── discovery/           # notas y reporte de research
    ├── estado.md            # fase, paso, comandos, modelos, rulings vigentes (corto)
    ├── ledger.md            # log de solo agregar
    ├── plans/               # unidades de ejecución, con comportamiento esperado y tests (fase 3)
    ├── briefs/              # un brief por agente (fase 3 y 4)
    ├── herramientas/        # gate.sh, consolidar.py, visual.json (si cambian vistas)
    ├── waves.md             # suite, planes, equipos y olas (fase 3)
    ├── review-progress.md   # QA del contrato y resumen de la revisión
    ├── resumen-visual/      # web que explica el cambio (fase 5, si se pidió)
    ├── reports/             # JSONL de revisores, mutaciones y ataques; visual/ (capturas); bajas
    └── logs/                # salidas largas (no se commitea)
```

| Archivo | Para quién | Qué contiene |
|---|---|---|
| `memory.md` | orquestador | índice de hechos y decisiones vigentes; se lee antes de investigar o preguntar |
| `spec.md` | humano y revisores | qué, por qué, alcance, comportamientos, criterios, tests, Q&A, auto-decisiones, riesgos, datos, prototipo, enmiendas |
| `technical_spec.md` | implementación | misión, contexto verificado, piezas y dependencias, contratos, superficie nueva, verificación y tests, trampas |
| `estado.md` | cada fase, al arrancar | dónde está el trabajo y qué sigue |
| `plans/` | devs, tests y revisores | archivos exactos, interfaces, comportamiento esperado numerado, tests esperados, rulings que aplican |
| `briefs/` | cada agente | solo lo suyo: plan, zona, interfaces y las líneas de rulings y memoria que le aplican |
| `waves.md` | orquestador | re-derivación, suite, modelos, equipos, olas |
| `review-progress.md` | todos | QA del contrato, consolidación de la revisión, corrección y confirmación |
| `resumen-visual/` | humano | web estática que explica el cambio final (solo si se pidió en discovery) |

Los **worktrees** van en `.git/hd-wt/<trabajo>/`, fuera del árbol de trabajo. Los **logs** no se commitean.

## Los modos y el tamaño del trabajo

| | Directo | Cambio chico | Mega cambio |
|---|---|---|---|
| Señales típicas | 1-2 archivos, sin contratos nuevos, sin datos | Unas pocas piezas acotadas | Refactor masivo, módulos enteros, contratos compartidos, datos sensibles o en masa |
| Research | 1 área | 1 área | 1-3 áreas |
| Spec / technical spec | Breve | Breve | Completo |
| Planes (fase 3) | Uno, mínimo | Uno | Varios |
| Olas | Una, de 1 dev | Una, equipo chico | Varias, en serie; hasta 5 devs y 5 de tests por ola |
| Tests | Por ola, 90% de lo tocado | Por ola, 90% de lo tocado | Por ola, 90% de lo tocado |
| Prototipo | Si hay UI | Si hay UI | Si hay UI |
| Revisión | 1 revisor de código + 1 de tests + mutaciones; adversarial si hay superficie nueva | igual | igual; hasta 3 zonas si el diff es grande |
| Datos en producción | No aplica: si toca datos, sube a mega | Preguntar si aplica | Preguntar siempre; ola de datos al final, sola, con respaldo y prueba en seco |

**El default es el modo más chico que no mienta.** La señal decisiva para mega es **"¿puede dejar el sistema inconsistente a mitad de camino?"**.

**El modo sigue al alcance, en las dos direcciones.** Sube si aparece complejidad oculta. Baja si el alcance se achica: por ejemplo, era mega porque sumaba un módulo de autenticación y el humano decidió que eso no entra. Cada cambio de modo se anota con su motivo; "ya casi está" no es un motivo.

## Los gates

| Gate | Quién | Qué mira | Si falla |
|---|---|---|---|
| **G0: Contrato y planes** | `qa-contrato` (fase 3, antes de la ola 1) | coherencia con lo aprobado, comportamientos completos, criterios verificables, cobertura del spec en los planes, tests previstos, zonas, olas | una corrección; si sigue rojo, freno real |
| **G1: Ola** | orquestador, con `gate.sh` | build, lint, estándares, comentarios, **tests afectados, cobertura ≥ 90% de lo tocado, ningún test > 5 s** (la suite completa, en la CI) | una corrección con fixer y `hd-debug`, más un retoque mecánico; si sigue rojo, freno real |
| **G2: Revisión** | revisores de código y de tests + mutaciones (+ auditor si hay superficie nueva), en una tanda; inspección visual del orquestador si cambiaron vistas | seguridad, lógica, desviaciones, tests que no protegen, mutaciones que sobreviven, ataques que rompen, vistas que se ven mal o tienen links sin destino en algún ancho | una corrección (fixers ∥ test-review) de alta y media, cada una con su test de regresión; las bajas, registradas |
| **G3: Confirmación** | orquestador | las mutaciones sobrevivientes mueren, los ataques ya no rompen, gate verde, CI verde | freno real con diagnóstico |
| **G4: Cierre** | orquestador | todo lo anterior en verde + rama de trabajo pusheada + resumen visual abierto sin errores (si se pidió) | freno real con diagnóstico al humano |

**Los revisores nunca son opcionales.** La independencia es parte del gate: el dev no escribe sus tests, el que revisa no corrige y el que corrige no audita.

## Reglas de oro (no negociables)

1. **El contrato manda.** Ningún código sin paquete aprobado. Ni el spec ni los planes contienen lógica; única excepción: firmas, tipos, constantes y formatos cuando son contrato (Ola 0).
2. **Al humano se le pregunta lo que es suyo**: negocio, comportamiento, casos borde, qué pasa si no se cumple, alcance, datos y costos. En rondas de hasta 4 preguntas, con la recomendada primero y la opción *"Necesito más contexto antes de decidir"*. Lo técnico lo decide el modelo y lo declara en el resumen.
3. **Un resumen, una aprobación.** Comportamientos, auto-decisiones y prototipo se aprueban juntos. El resumen es el contrato real del humano.
4. **El comportamiento esperado va antes que el código.** El plan fija en prosa, numerado, qué debe hacer el código. De ahí salen los tests y contra eso revisan los revisores.
5. **Los tests son obligatorios.** Cada ola termina con tests escritos por agentes distintos de los devs, desde el plan, a la vez que el código. Si el repo no tiene runner o CI, primero `hd-suite-test` en modo mínimo. **Cada test dura 5 segundos como máximo (objetivo: 3)**: un test por comportamiento, los casos parametrizados, sin red real, sin `sleep`, sin reloj real.
6. **Cobertura mínima: 90% de líneas y de ramas** sobre lo que toca cada ola o cada cambio. La cobertura global del repo no dispara nada en la cadena. No se excluye lógica de negocio para llegar al número.
7. **Un test no certifica un bug.** El esperado sale del plan o del pedido, nunca de lo que el código devuelve.
8. **La cobertura no prueba nada sola.** En la revisión, las mutaciones de control muestran si los tests detectan una regla rota.
9. **Ola 0 (contratos) va primero y se cierra antes de seguir**, con sus tests. No es un checkpoint humano.
10. **El paralelismo vive dentro de la ola.** Devs y tests a la vez en el mismo worktree, con zonas, interfaces congeladas y tablero. **Las olas van en serie.**
11. **La ola de datos va última, sola, nunca en paralelo**: confirmación de datos en producción, respaldo y prueba en seco.
12. **El orquestador no escribe código de producción ni tests.** **Los devs no ejecutan scripts.** Quien escribe o corrige tests o código en una corrección corre los tests de sus archivos: los escritores de tests, los fixers, el agente de mutaciones, el auditor adversarial y el agente de la vía rápida.
13. **Una corrección por gate, más un retoque mecánico** (formato, lint, un comentario). Si después sigue rojo, es **freno real**. Para bugs, **3 fixes fallidos = cuestionar la arquitectura**.
14. **La unidad es la ola**: un worktree, un commit (código y tests) y un gate. El commit va **antes** del gate.
15. **Todo trabajo va en una rama nueva, creada desde donde estás parado**: `hd/<trabajo>` en la cadena, `hd-fast/<slug>` en la vía rápida. Tu rama no recibe commits. **Solo se pushea la rama de trabajo y `hd-backup/<trabajo>`**: nunca la rama base, nunca la default, jamás `main` ni `master`, nunca `--force`.
16. **Ninguna afirmación de éxito sin evidencia fresca en ese turno.**
17. **La independencia no se negocia.** El dev no escribe sus tests; el revisor no implementó su ola; el auditor no participó de la implementación; el fixer no audita.
18. **El auditor adversarial ataca solo en local**, con tope en las ráfagas, y cada cosa que rompe y se corrige deja su test de regresión.
19. **La memoria se consulta y se actualiza**: el índice corto se lee entero; el histórico, con `grep`. Nada se busca dos veces ni se pregunta dos veces.
20. **`estado.md` es la memoria corta del trabajo**, y el ledger su log. Sobreviven a la compactación y a los traspasos.
21. **Los artefactos `.hd/` van al commit**, salvo que el humano lo pida o git los ignore.
22. **Los commits por ola se conservan.** Nadie los colapsa ni los reescribe.
23. **El orquestador no le narra el día a día al humano.** El humano recibe el reporte final o un freno real.
24. **Tres conversaciones, y la fuente es el paquete.** Discovery y spec; implementación; revisión y cierre. Cada tramo arranca con el contexto limpio y trabaja desde el paquete y el código, no desde el chat.
25. **El modo sigue al alcance**: sube con la complejidad y baja cuando el alcance se achica, siempre con el motivo anotado.
26. **El contexto es el costo, no un tope.** Cada agente recibe solo su brief; planes, diffs y logs se pasan por ruta; los scripts devuelven una línea; nadie espera con turnos vacíos.
27. **El cierre deja el repo limpio**: sin worktrees ni stashes del trabajo. Te deja parado en la rama de trabajo y, si lo pediste en discovery, entrega el cambio explicado en `.hd/<trabajo>/resumen-visual/`.
28. **Cada tarea delegada lleva el modelo de su rol**: la tabla fija en Claude Code; en otro harness, el que eligió el humano. Fable, solo pedido por nombre.
29. **Entender no es tocar.** La lupa (`hd-logic-comprehension`) es solo lectura y se invoca solo a mano.
30. **Ningún comentario en el código ni en los tests.** Excepciones: directivas de compilador, linter o formatter, shebang y licencias.
31. **La suite completa nunca corre en local**, salvo en el modo completo de `hd-suite-test`, que la está creando: puede tardar de 20 a 50 minutos y tomar toda la máquina. En local corren los tests afectados; la suite completa la corre la CI en cada push de una rama de trabajo. Sin CI, no corre en ningún lado y es un riesgo que se reporta.

## La suite de tests: `hd-suite-test`

`hd-suite-test` tiene dos modos:

- **Mínimo**, el de la cadena: cuando el repo no tiene runner o no tiene CI, `hd-implement` (antes de la ola 1) o `hd-fast-implement` (antes del cambio) lo usan para montar el runner, la cobertura, el timeout, el comando de tests afectados, la CI y un test humo. No mapea ni escribe la suite: cada cambio escribe sus tests.
- **Completo**, solo a mano: el humano lo invoca cuando quiere la suite entera de un repo o de un workspace con varios repos conectados. Es lo que describe el resto de esta sección.

- **El runner lo elige el humano.** La skill le explica qué opciones encajan en su ecosistema (pytest, Jest, Vitest, Playwright, JUnit, `go test`…), cuál recomienda y por qué. En la cadena, la pregunta se hace en discovery y no se repite.
- **La premisa**: una función con muchos `if`, `case` y helpers es la cicatriz de bugs y casos borde que costó resolver. Cada rama es una regla y tiene su test.
- **Agentes mapeadores** recorren la app de punta a punta: reglas, ramas, bordes, errores, contratos entre repos y **bugs viejos según git**, que se convierten en tests de regresión obligatorios.
- **Escritores por área** cubren cada regla, en paralelo, y corren solo sus archivos.
- **90% de líneas y ramas**, por repo y por módulo de núcleo. **Ningún test pasa de 5 segundos** (objetivo: 3): nada de un test que recorre veinte casos asíncronos en un loop.
- **No toca código de producción.** Lo que parece un bug queda como fallo esperado más hallazgo para el humano; lo no testeable sin refactor, también.
- **El modo completo es el único que corre la suite completa en local**, porque la está creando. Deja montados el comando de **tests afectados** (lo único que corre en local en el resto de HD) y la **CI** que corre la suite completa en cada push de `hd/**`, `hd-fast/**` y `hd-backup/**`. Recomendada: **GitHub Actions**, la más barata (gratis en repos públicos y con minutos incluidos en privados); alternativas: GitLab CI, Bitbucket Pipelines, CircleCI o Buildkite, según dónde viva el repo.

## La vía rápida: `hd-fast-implement`

Para cambios directos sobre algo ya construido está `hd-fast-implement`, una **vía rápida fuera de la cadena de 5 fases**. **La invoca el humano**, en cualquier conversación, cuando quiere velocidad y no trazabilidad.

Tiene **cinco pasos por cambio**:

1. **Preguntas cortas**: solo si el pedido es ambiguo, más el runner o la CI si faltan.
2. **Contexto y suite**: el agente crea la rama `hd-fast/<slug>` desde donde estás parado, lee el código, las convenciones, git y la memoria, toma el baseline de los tests afectados y de la CI de la base, y abre el registro. **Si no hay runner o CI, primero `hd-suite-test` en modo mínimo**, sin excepción.
3. **Implementación**: el **mismo agente** hace el cambio, sin subagentes de trabajo.
4. **Tests**: el mismo agente escribe los tests que cubren el cambio y corre los tests afectados: verde, 90% de lo tocado y nada por encima de 5 s. La suite completa la corre la CI cuando se pushea la rama; la entrega lleva el link de esa corrida. El commit lleva código y tests juntos.
5. **Entrega**: pushea `hd-fast/<slug>`, te deja parado en ella y te dice "probalo", "está listo" o "no está listo".

| | HD (flujo completo) | Vía rápida |
|---|---|---|
| Spec, technical spec y planes | Sí | No |
| Prototipo | Si hay UI | No |
| Rama y worktree | Rama nueva `hd/<trabajo>` y un worktree por ola | Rama nueva `hd-fast/<slug>`, sin worktree |
| Tests | Por ola, escritos por agentes aparte | Por cambio, escritos por el mismo agente |
| Commit | Uno por ola (código + tests) | Uno por cambio (código + tests), más el del registro |
| Revisión | Código + tests + mutaciones (+ adversarial si hay superficie nueva; + inspección visual del orquestador si cambiaron vistas) | No hay agente visual: la inspección la hace el orquestador. El comportamiento lo cubren los tests |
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

El costo es, sobre todo, **turnos del orquestador × su contexto**, más **cantidad de agentes × su contexto × el precio de su modelo**. Cada turno relee todo lo que el orquestador tiene cargado. Las reglas que lo mantienen acotado:

- **Tres conversaciones**: la implementación y la revisión arrancan con el contexto limpio.
- **Un brief por agente**: cada uno recibe su plan, su zona y las líneas que le aplican, nunca "leé el spec, el ledger y la memoria".
- **Memoria e histórico partidos**: el índice es corto; el histórico se busca con `grep`. `estado.md` reemplaza releer el ledger.
- **Scripts de una línea**: `gate.sh`, `consolidar.py` e `inspeccion-visual.mjs` corren todo y devuelven una línea; los logs quedan en disco.
- **Nadie espera con turnos vacíos**: los agentes avisan al terminar y la CI se espera una sola vez, con `gh run watch` en segundo plano.
- **Revisión proporcional**: un revisor de cada tipo por trabajo, no por ola; auditor solo con superficie nueva; inspección visual solo con vistas que cambian, hecha por el orquestador y mirando cada captura una vez; mutaciones con tope; bajas registradas, no corregidas.
- **Modelos por rol**: Haiku para lo mecánico, Sonnet para implementar, Opus para auditar. Fable solo pedido por nombre.
- **La suite completa, en la nube**, y la suite del repo no se completa dentro de la cadena.
- **Tests rápidos por diseño**: 5 s de tope por test, así los tests afectados entran en cada gate y las mutaciones cuestan segundos.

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
    ├── hd-spec/               # Fase 2: paquete autónomo; traspasa a una conversación nueva
    │   ├── SKILL.md
    │   └── templates/         # spec, technical spec
    ├── hd-implement/          # Fase 3: planes, QA del contrato, olas con devs y tests en paralelo, gate.sh
    │   ├── SKILL.md
    │   ├── reference.md       # atajos habituales y por qué no valen
    │   └── templates/         # plan, waves.md, briefs por rol, gate.sh
    ├── hd-review/             # Fase 4: revisión proporcional, mutaciones, auditor si hay superficie nueva
    │   ├── SKILL.md
    │   └── templates/         # review-progress.md, consolidar.py, inspeccion-visual.mjs
    ├── hd-close/              # Fase 5: cierre automático, push de la rama de trabajo, limpieza y resumen visual opcional
    │   ├── SKILL.md
    │   └── templates/         # web del resumen visual (index.html, styles.css, app.js)
    ├── hd-suite-test/         # Independiente: modo mínimo (cadena) y completo (a mano)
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

Las skills que usan templates los llevan **empaquetados en su propia carpeta** (`<skill>/templates/`, referenciados relativos al SKILL.md): copiando la carpeta de la skill alcanza. `hd-review` usa los briefs de `hd-implement/templates/briefs.md`, así que conviene copiar las dos juntas. Cada skill de la cadena trae un `reference.md` con los atajos habituales y por qué no valen; no hace falta leerlo para correrla.

## Contribuir

HD nace de la práctica diaria; si lo iterás y mejorás, los PRs son bienvenidos. Las skills están escritas en español a propósito (es el idioma de trabajo de su autor); una traducción al inglés es una contribución válida.

## Licencia

[MIT](LICENSE).
