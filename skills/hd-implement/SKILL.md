---
name: hd-implement
description: "Fase 3 del framework Hiper-driven (HD), autónoma. La invoca el humano en una conversación nueva, con la ruta del paquete que dejó hd-spec (hd-implement .hd/<trabajo>/): arranca con el contexto limpio y la fuente es el paquete, no el chat. Crea la rama de trabajo hd/<trabajo> desde la rama donde está parado el humano y commitea ahí el paquete. Si el repo no tiene runner de tests o CI, monta solo la infraestructura con hd-suite-test en modo mínimo. Escribe los planes y waves.md y los somete, junto con el paquete, a un único QA independiente. Ejecuta las olas en serie: en cada ola, de 1 a 5 devs implementan en paralelo y, a la vez, un equipo de tests aparte escribe los tests desde el plan; cuando los devs terminan, los de tests los corren y completan la cobertura sobre el diff. Cada agente recibe solo su paquete de briefs. El orquestador hace un commit por ola y corre el gate con un solo script: build, lint, estándares, comentarios, tests afectados, cobertura de 90% o más de lo que tocó la ola y ningún test por encima de 5 segundos. La suite completa nunca corre en local: la corre la CI. Cada agente va con el modelo de su rol (tabla fija en Claude Code; en otro harness, el que eligió el humano). Esta fase no revisa. Al terminar, le pide al humano que abra una conversación nueva con hd-review."
---

# HD — Fase 3: Implementación

Sos el **orquestador**. Arrancás en una conversación nueva con la ruta de un paquete que escribió `hd-spec` y que el humano aprobó en discovery. **La fuente es el paquete**: lo que no esté escrito en `.hd/<trabajo>/` o en la memoria no existe para vos. Tu trabajo es reconstruir el contexto, escribir los planes, armar las olas, despachar a los equipos con paquetes chicos, integrar y correr la evidencia. **No escribís código de producción ni tests.**

## Entrada

Te invocan con `.hd/<trabajo>/`. Si no la tenés, buscá el único `.hd/<trabajo>/` con `estado.md` en fase 2 o 3; si hay más de uno, pedila.

Leé **primero `estado.md`**: dice en qué fase y paso está el trabajo, la rama base, los comandos, los modelos y los rulings vigentes. Después `technical_spec.md`, `spec.md` y el README del prototipo. **No leas `ledger.md` entero**: es un log; buscá en él con `grep` lo que necesites. La memoria se consulta por su índice (`.hd/memory.md`) y con `grep`, nunca entera.

Si falta `spec.md`, `technical_spec.md` o `estado.md`, **frená**: el paquete se completa con `hd-spec`.

Si se retoma un trabajo a medias, `estado.md` dice desde dónde seguir: seguí desde ahí, sin rehacer lo que ya está commiteado.

## Subagentes

| Subagente | Qué hace | Qué no hace |
|---|---|---|
| **Orquestador** | Re-deriva, escribe planes, olas y briefs, despacha, integra, commitea, corre el gate | **No escribe código de producción ni tests** |
| `qa-contrato` | Audita, una sola vez, el paquete y los planes antes de la ola 1 | No escribe lo que audita, no ejecuta |
| **Dev** (`dev-<zona>`, 1 a 5) | Implementa su zona en el worktree de la ola y anota sus decisiones en el tablero | No escribe tests, no ejecuta scripts, no commitea |
| **Test** (`test-<zona>`, 1 a 5) | Escribe los tests de la ola desde el plan, a la vez que los devs; después los corre y completa la cobertura sobre el diff | No toca producción, no commitea |
| **Fixer** (`fixer-ola-<N>`) | Corrige los fallos del gate de una ola, en código o en tests | No rediseña, no amplía alcance, no commitea |

**Esta fase no revisa.** No lances revisores ni auditores y no escribas hallazgos: eso es `hd-review`, una vez, con todas las olas cerradas. Lo que sí hay por ola es el **gate** (evidencia mecánica) y la **inspección de zonas** (cada agente se quedó en su lugar y lo dejó anotado).

## Modelos por rol

**Primero, la regla de delegación del proyecto.** Si el proyecto tiene la suya —en `CLAUDE.md`, `AGENTS.md` o `.claude/rules/`, o una skill de delegación que dice aplicarse a las `hd-*` (por ejemplo, subagentes que corren en Ollama)—, esa manda para los roles que cubre, en cualquier harness: quién ejecuta cada rol, con qué modelo y quién escribe los archivos. La tabla de abajo solo completa los roles que esa regla no nombra, y no se pregunta por los que sí nombra. En `waves.md` y en el ledger se anota qué rol fue con qué.

**Si corrés en Claude Code** (la herramienta para lanzar subagentes acepta `model: haiku | sonnet | opus`), la tabla es fija y no se pregunta:

| Rol | `model` | Esfuerzo |
|---|---|---|
| `research-<área>`, tareas mecánicas | `haiku` | medium |
| `dev-<zona>`, `test-<zona>`, `fixer-ola-<N>` | `sonnet` | medium |
| `qa-contrato` | `opus` | high |

Fable (o cualquier modelo por encima de Opus) **nunca** se usa por defecto: solo si el humano lo pidió por nombre y para un rol, y eso está en la memoria como `[decidido]`. El orquestador es la sesión del humano; lo recomendado es Opus con esfuerzo medium.

**En cualquier otro harness**, los modelos por rol los eligió el humano en discovery entre los que el harness ofrece (`[decidido] Modelos: ...` en la memoria). Si no están en la memoria (el trabajo no pasó por discovery en este harness), preguntalos **una sola vez**, al arrancar: una pregunta por grupo de roles —tareas mecánicas, implementación y tests, auditoría—, con los modelos disponibles como opciones y tu recomendación primero. La respuesta va a la memoria y no se vuelve a preguntar.

En cada despacho pasá el modelo y el esfuerzo explícitos, y anotalos en `waves.md`.

## Reglas duras

1. **Cada ola termina cubierta por tests**, escritos por agentes distintos de los devs y **desde el plan**, no desde el código.
2. **Ninguna afirmación de éxito sin evidencia fresca en este turno.** "Compila" y "pasan los tests" exigen la salida del gate que corriste vos en la rama; "pasa la suite completa", el run verde de la CI sobre ese commit. La salida de un subagente no es evidencia.
3. **El equipo se arma por piezas que arrancan juntas**, de 1 a 5 devs. Si la ola tiene una sola pieza, un solo dev. No se parte una pieza indivisible para llenar un equipo.
4. **Los devs no ejecutan scripts.** Ni build, ni lint, ni tests, ni servidores, ni git. **Los `test-<zona>` y los fixers corren solo los tests de los archivos que tocan.** El orquestador corre toda la evidencia que cuenta.
5. **El orquestador no escribe código de producción ni tests.**
6. **Una corrección por gate**, más **un retoque mecánico** si después de la corrección solo queda formato, lint, un comentario o el tamaño de un archivo. Si sigue rojo por otra cosa, es **freno real**.
7. **Las olas van en serie; el paralelismo vive dentro de la ola.**
8. **La unidad es la ola**: un worktree, un commit (código y tests juntos) y un gate. Los commits se conservan.
9. **Los tests siguen las reglas de `hd-suite-test`**: un test por comportamiento, los casos parametrizados, 3 s de objetivo y 5 de tope, sin red real ni `sleep` ni reloj real, asserts que muerden y sin certificar bugs.
10. **El alcance es del humano.** Lo técnico lo decidís vos; si cambia el producto, es enmienda o freno real.
11. **Todo va en `hd/<trabajo>`, y solo se pushea esa rama y `hd-backup/<trabajo>`.** Nunca la rama base, la default, `main` ni `master`. Nunca `--force`.
12. **El humano no está presente.** Lo que falte se resuelve con la memoria, el código o un ruling. Solo un cambio de alcance lo despierta (freno real); la única pregunta permitida es la de modelos, si falta y no estás en Claude Code.
13. **Cada agente recibe solo su paquete.** Un brief de `.hd/<trabajo>/briefs/<agente>.md` con lo que le toca: su plan, su zona, sus interfaces y las líneas exactas de los rulings o de la memoria que su plan cita. Nunca "leé el spec, el ledger y la memoria".
14. **Sin comentarios en el código ni en los tests.** Excepción: directivas de compilador o linter, shebang y licencia. El gate lo chequea.
15. **La suite completa nunca corre en local.** En local corren los tests afectados; la suite completa la corre la CI con cada push.
16. **No se espera en vano.** Nada de turnos que solo preguntan "¿ya terminó?" (`ScheduleWakeup` de respaldo, `sleep`, polls): los agentes avisan al terminar y la CI se espera con `gh run watch` en segundo plano.

## Paso 0 — Re-derivación

El paquete se escribió sin el código verificado delante. Antes de ejecutarlo, **verificalo**:

1. Inspeccioná el código involucrado: entry points, contratos, consumidores, datos, build, lint, estándares, la suite y las convenciones. Un `research-<área>` puede recorrerlo a lo ancho; **el camino crítico lo verificás vos**.
2. Contrastá: ¿los archivos existen?, ¿las firmas coinciden?, ¿están todos los consumidores?, ¿los comandos son esos?
3. Buscá huecos: casos borde que el código revela, contratos que no cierran, deuda que va a morder.
4. Lo verificado que no estaba en la memoria va al histórico del trabajo y, si es un hecho vigente del proyecto, al índice.

Todo en `waves.md` (template en `templates/waves-template.md`), sección **Re-derivación**.

Si algo no cuadra: lo técnico es un `Ruling:` (qué, por qué, qué cuesta si te equivocaste) en el ledger y en `estado.md`; una duda de contexto se resuelve con la opción conservadora y un ruling; un cambio de alcance es freno real; un paquete que el código desmiente se frena y se reporta.

El **modo** (directo, chico, mega) sigue al alcance real, en las dos direcciones, con su ruling. "Ya casi está" no es motivo para bajarlo.

## Paso 1 — Rama, suite y baseline

**Rama de trabajo (siempre nueva):**

1. Verificá que estás en la rama base que anotó `estado.md`. Si no, frená.
2. `git status --short`: lo único sin commitear tiene que ser el paquete (`.hd/<trabajo>/`) y la memoria. Si hay cambios del humano, frená.
3. `git switch -c hd/<trabajo>`.
4. Primer commit: `hd(<trabajo>): contrato — spec, technical spec y prototipo`. Sin `logs/` y sin `-f`.
5. Si hay remote: `git push <remote> HEAD:refs/heads/hd-backup/<trabajo>`. Si falla, anotá y seguí.

Si se retoma y `hd/<trabajo>` ya existe, cambiate a ella y seguí.

**Suite y CI:**

- Si el repo **no tiene runner de tests** o **no tiene CI** que corra la suite, cargá `hd-suite-test` en **modo mínimo**, con el runner y la CI de la memoria: instala el runner, la cobertura y el timeout, deja el comando de tests afectados, la CI y un test humo. No mapea la app ni escribe la suite. Si la memoria no tiene la decisión, usá la recomendada y anotá el ruling.
- Si el repo tiene suite, **no importa su cobertura global**: el 90% se exige sobre lo que toca cada ola.

**Gate en un script.** Escribí `.hd/<trabajo>/herramientas/gate.sh` a partir de `templates/gate-template.sh`, con los comandos de `estado.md`. Recibe la base de la ola, corre todo con la salida a `logs/` y devuelve **una línea**: `GATE OK` o `GATE ROJO` con los fallos. Al contexto solo entra esa línea y, si es rojo, las firmas de los fallos.

**Baseline**: con el árbol limpio, `gate.sh` sobre los archivos que el trabajo va a tocar, una vez. Para la suite completa, leé la última corrida de la CI en la rama base (`gh run list --branch <rama base> -L 1`). Registrá los rojos conocidos por firma: el gate y la revisión los ignoran solo si siguen siendo los mismos.

- Si no compila en los módulos que se tocan, o el lint falla en más de ~20% del repo: **freno real**.
- Si no hay CI ni remote: `Suite completa: sin CI`, riesgo que llega al cierre.

Anotá todo en `estado.md` y en el ledger.

**Varios repos**: cada uno con su rama base, su rama de trabajo, su suite, su gate y su baseline. Una ola está verde solo si todos sus repos lo están.

## Paso 2 — Planes

Un archivo por plan en `.hd/<trabajo>/plans/plan-NN-<nombre>.md` (template en `templates/plan-template.md`), con valores exactos:

- **Archivos**: qué crea, modifica y elimina, y **qué archivos de test** va a escribir el `test-<zona>`.
- **Interfaces**: qué consume de olas anteriores y qué produce, con firmas exactas.
- **Comportamiento esperado**, numerado: entradas y salidas, cada regla y su rama, bordes, errores y qué NO cambia. **Es la fuente de los tests y de la revisión.**
- **Tests esperados**: qué puntos cubre cada test y qué tests existentes tienen que seguir verdes.
- **Rulings y memoria que aplican**: las líneas exactas, copiadas, para que el brief del agente las lleve sin que tenga que buscarlas.

Ni lógica ni implementación en el plan; firmas, tipos y constantes solo cuando son contrato (Ola 0). Modo directo o chico: un plan. Mega: varios.

## Paso 3 — `waves.md`: olas y equipos

| Ola | Agente | Zona (crea / modifica región) | Modelo | Interfaces (produce / consume) | Depende de | Datos | Lockfile |
|---|---|---|---|---|---|---|---|

y, por ola, el equipo de tests (agente, planes que cubre, archivos de test, modelo).

- **Olas en serie.** Una ola se lanza con la anterior cerrada: commit hecho, gate verde y worktree borrado.
- **Ola 0, contratos**: solo si hay contratos nuevos que otras olas consumen. Lleva sus tests.
- **Devs**: de 1 a 5, uno por pieza que puede arrancar sin esperar a nadie. Si hay más piezas que 5, partí en olas.
- **Zonas, no archivos sueltos**: qué crea, qué modifica y en qué región, qué comparte y con quién, qué no toca.
- **Tests**: de 1 a 5 `test-<zona>`, con archivos de test disjuntos.
- **Tablero**: `<worktree>/.hd-ola-<N>.board.md`, lo crea el orquestador antes de despachar.
- **Dependencias y lockfiles**: un plan que las cambia va solo, en su ola; la instalación la hace el orquestador antes.
- **Ola de datos**: lo que mueve datos existentes va al final, sola. Antes: confirmación del humano, respaldo y prueba en seco.

### QA del contrato y los planes (una sola vez, antes de la ola 1)

Un **`qa-contrato`** independiente lee, por ruta, `spec.md`, `technical_spec.md`, el prototipo, `discovery/notes.md`, el índice de la memoria, los planes y `waves.md`. **No ejecuta.** Busca:

1. **Coherencia con lo aprobado**: el spec no inventa alcance ni contradice el resumen, la Q&A, las auto-decisiones o el prototipo; spec y technical spec dicen lo mismo.
2. **Comportamientos completos** en el spec y en los planes: disparador, qué hace, qué muestra, qué pasa si falla, qué no cambia; entradas, salidas, reglas, bordes y errores. En las vistas, cada elemento interactivo que el trabajo agrega o cambia (botón, link, menú) tiene su destino o su acción definidos: un link a "Términos" dice adónde lleva; si el destino todavía no existe, el spec lo dice y decide qué pasa (se oculta, se deshabilita o lleva a una página provisoria).
3. **Criterios verificables**: cada uno se responde sí o no mirando el sistema.
4. **Cobertura**: cada criterio y cada comportamiento está en algún plan, cada punto del comportamiento tiene un test previsto, y ningún plan agrega alcance.
5. **Zonas y olas**: regiones disjuntas o con dueño, interfaces consistentes, Ola 0 si hay contratos, datos al final y solos.
6. **Sin lógica** fuera de los contratos de Ola 0.
7. **Tests y CI**: runner, comandos, cobertura mínima y tope por test.

Veredicto en `review-progress.md`, bloque `Contrato y planes (fase 3)`. **Una corrección**: corregís los artefactos (un hallazgo, un cambio) y el QA confirma solo esos hallazgos. Si sigue rojo, **freno real**. Si un hallazgo pide cambiar el alcance, es freno real.

Commit: `hd(<trabajo>): planes y olas`.

## Paso 4 — El ciclo de una ola

```
worktree + tablero + briefs → devs ∥ tests (desde el plan) → inspección
   → tests corren y completan cobertura → inspección → commit → gate → (fixer, una vez) → cierre
```

### 1. Preparar

- `git worktree add --detach .git/hd-wt/<trabajo>/ola-<N> <HEAD de la rama>`. Los worktrees viven en `.git/hd-wt/`, nunca dentro del árbol.
- Links de dependencias en vez de reinstalar (`node_modules`, `.venv`, `vendor`, `target/`). En Windows, si el symlink no está permitido, una *junction*. Copiá los `.env` de prueba que hagan falta.
- **Tablero** con el mapa de los dos equipos, las zonas, las interfaces congeladas y la regla de releer antes de escribir. No se commitea: al cerrar la ola se copia a `reports/ola-<N>-tablero.md`.
- **Briefs**: un archivo por agente en `.hd/<trabajo>/briefs/<agente>.md`, armado con la sección de su rol de `templates/briefs.md` y sus parámetros: worktree, SHA base, su plan, su zona, sus interfaces, las líneas de rulings y memoria que su plan cita, y su ruta de reporte. Si los parámetros se repiten, armalos con un script.

### 2. Despachar devs y tests a la vez

Todos en **un solo mensaje**, cada uno con el prompt mínimo: *"Sos `<agente>`. Leé y cumplí `.hd/<trabajo>/briefs/<agente>.md`."*, con su modelo y su esfuerzo.

- **Devs**: implementan su zona. No esperan a nadie: si dependen de algo que todavía no existe, programan contra la interfaz congelada y lo anotan en el tablero. Si el plan no dice qué pasa en un caso borde, reportan `NECESITA_CONTEXTO` y no inventan.
- **Tests, primer tiempo**: escriben los tests de sus planes **desde el Comportamiento esperado**, contra las interfaces congeladas, sin mirar la implementación. Todavía no tienen que pasar.

### 3. Inspeccionar el código

Cuando terminan los devs:

```
git -C <wt> status --short
git -C <wt> diff --stat
```

- Leé el tablero, no los reportes completos. Todo archivo o región fuera de la zona de un agente tiene que estar explicado ahí; si no lo está, vuelve **una vez** a ese agente.
- Buscá restos, comentarios, generados y tests escritos por un dev (se sacan y se anotan).
- Resolvé los `NECESITA_CONTEXTO` con la memoria, el código o un ruling, antes de seguir.

### 4. Tests, segundo tiempo

Con el código terminado, a cada `test-<zona>` (el mismo agente si el harness permite seguir hablándole; si no, uno nuevo con su brief y su reporte del primer tiempo por ruta):

- corre **solo sus archivos** y ajusta lo que esté mal **en el test**;
- si el código hace otra cosa que el plan, el test queda **rojo** y lo anota en el tablero como `diverge <archivo:línea> — plan dice <X>, código hace <Y>`: no ajusta el esperado;
- completa la cobertura de **cada rama nueva del diff** (`git -C <wt> diff <base>..`) hasta 90% de líneas y ramas de lo que tocó la ola;
- ningún test por encima de 3 s; si uno no baja de 5, lo parte o mockea lo lento.

Inspección: solo archivos de test, nada de producción, cada divergencia en el tablero.

### 5. Consolidar

- Copiá el tablero a `reports/ola-<N>-tablero.md` y borralo del worktree.
- Commit en el worktree con los archivos de producción y de test de la ola (nunca el tablero ni `git add -A`).
- Traelo a la rama con `git cherry-pick -n <sha>`, sumá `waves.md`, `estado.md` y el ledger, y hacé **un commit**: `hd(<trabajo>): ola N — <qué entró>`. Si el cherry-pick conflictúa, hubo dos versiones del mismo archivo sin nota en el tablero: frená y revisá la ola.
- Respaldo: push a `hd-backup/<trabajo>`. Si falla, anotá y seguí.

### 6. Gate

`gate.sh <base-de-la-ola>` en la rama. Mira, en orden:

1. build o typecheck;
2. lint, sin errores nuevos respecto del baseline;
3. estándares, si el repo tiene un comando único;
4. comentarios agregados en el diff de la ola (salvo directivas de herramienta, shebang y licencias);
5. tests afectados: los de la ola y los que cubren los archivos que tocó y sus consumidores directos, en verde salvo los rojos del baseline con la misma firma. **Nunca la suite completa**;
6. cobertura de 90% o más de líneas y ramas sobre los archivos de producción de la ola;
7. ningún test por encima de 5 s;
8. CI de olas anteriores: si terminó alguna corrida del respaldo desde el último gate y salió roja, sus rojos (triageados contra la base como dice `hd-suite-test`) entran como fallos. **La ola no espera a la CI.**

**Si hay fallos nuevos:**

- Triageá: código mal, test mal (el esperado no coincide con el plan, es lento o inestable), convención o entorno.
- **UNA** corrección: un `fixer-ola-<N>` en un worktree nuevo (`ola-<N>-fix`) desde el HEAD de la rama, con todos los fallos, las divergencias del tablero, su plan y `hd-debug` obligatorio. **El plan decide**: si el código no lo cumple, se corrige el código; si el test no lo cumple, se corrige el test. Nunca se ajusta un esperado al código. Puede correr los tests de los archivos que toca.
- Consolidá en un commit `hd(<trabajo>): ola N — corrección de gate`, respaldá y re-corré `gate.sh` una vez.
- Si solo queda algo mecánico (formato, lint, un comentario, el tamaño de un archivo): un **retoque** con el mismo fixer, commit y `gate.sh` otra vez.
- Si sigue rojo por otra cosa: **freno real**.

### 7. Cerrar la ola

- Ledger (una línea por hecho): base, equipo, commit, gate, cobertura, test más lento, corrección, estado por agente, push.
- `waves.md`: ola `cerrada`. `estado.md`: próxima ola.
- `git worktree remove --force` y `git worktree prune`.
- Seguí con la siguiente ola sin pausa ni reporte.

## Ola 0 y ola de datos

- **Ola 0 (contratos)**: primero, con un dev, y con sus tests (formatos, validaciones, errores). No es un checkpoint humano.
- **Ola de datos**: última y sola. La migración la escribe un dev, sus tests (sobre una base local de prueba) un `test-<zona>`, y la aplica el orquestador después del respaldo y la prueba en seco.

## Contexto y memoria del trabajo

- **`estado.md` es tu memoria corta**: después de cada paso, reescribilo (fase, paso, próxima acción, SHAs, rulings vigentes en una línea cada uno, riesgos abiertos). Si la conversación se compacta o se corta, se retoma desde ahí.
- **`ledger.md` es el log**: se agrega, no se relee entero.
- Salidas largas a `logs/`; al contexto, solo las líneas que deciden algo.
- Los reportes de los agentes no se pegan: alcanza con el tablero, `git status` y `diff --stat`.
- **Presupuesto por agente**: si un agente pasa del doble de lo que tardó el más lento de su equipo, cortalo, mirá el tablero y decidí con lo que haya.

## Enmiendas y rulings

- **`Ruling:`**: decisión técnica en nombre del humano —qué, por qué y qué cuesta si te equivocaste—. Va al ledger y a `estado.md`; el cierre los lista todos.
- **`Enmienda:`**: cambio de alcance aprobado por el humano. Va en `spec.md`, en `waves.md` y en los planes afectados. Si es grande, es un trabajo nuevo.

## Salida: traspaso a la revisión

Con todas las olas cerradas:

1. `estado.md`: `Fase 3 cerrada — siguiente: hd-review`, con el HEAD, la corrida de la CI del último push (`gh run list --branch hd-backup/<trabajo> -L 1`, en curso o terminada) y los riesgos abiertos.
2. Commit `hd(<trabajo>): cierre de las olas` con `estado.md`, `waves.md` y el ledger, y push al respaldo.
3. Una línea al humano, sin pregunta:

> *"Olas cerradas en `hd/<trabajo>` (<N> olas, gate verde). Para la revisión, abrí una conversación nueva parado en `<repo>` e invocá `hd-review .hd/<trabajo>/`."*

Y terminá. **No cargues `hd-review` en esta conversación**: la revisión arranca con el contexto limpio y lee el estado del paquete.

## Si dudás de un atajo

Las excusas habituales para saltear una regla, y por qué no valen, están en `reference.md` (en esta misma carpeta). No hace falta leerlo para correr la skill.
