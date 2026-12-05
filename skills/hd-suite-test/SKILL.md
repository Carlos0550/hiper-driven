---
name: hd-suite-test
description: "Skill independiente de Hiper-driven (HD) con dos modos. Modo mínimo: lo usa la cadena (hd-implement antes de la ola 1, hd-fast-implement antes del cambio) solo cuando el repo no tiene runner de tests o no tiene CI: instala el runner, la cobertura y el timeout, deja el comando de tests afectados, monta la CI (GitHub Actions recomendado, el más barato) y un test humo; no mapea la app ni escribe la suite, porque los tests los escribe cada cambio. Modo completo: solo cuando el humano lo invoca a mano, para montar o completar la suite de un repo o de un workspace con varios repos: el runner lo elige el humano (la skill explica qué opciones encajan y cuál conviene), agentes mapeadores recorren la app de punta a punta —lógica de negocio, cada rama de cada if y cada case, helpers, errores, bugs viejos según git— y un equipo de escritores cubre cada regla con tests, hasta 90% de líneas y de ramas, con ningún test por encima de 5 segundos (objetivo: 3). No toca código de producción. El modo completo es el único lugar de HD donde la suite completa corre en local, porque la está creando; en el resto corre en la CI y en local solo los tests afectados."
---

# HD — `hd-suite-test`: la suite que protege la lógica de negocio

Esta skill **no es una fase**. Monta la suite de tests automatizados de un repo o de un workspace multi-repo, para que arreglar o agregar algo no rompa lo que ya funciona.

La premisa: **una función con varios `if`, varios `case` y varios helpers no es desprolijidad: es la cicatriz de los casos borde, bugs y errores que costó dejar la app andando.** Cada una de esas ramas es una regla de negocio que alguien pagó, y cada una tiene que quedar cubierta por un test que falle el día que alguien la rompa.

## Cuándo corre, y en qué modo

| Quién la invoca | Cuándo | Modo | Preguntas |
|---|---|---|---|
| **`hd-implement`**, antes de la ola 1 | el repo no tiene runner de tests o no tiene CI | **mínimo** | **no**: runner y CI salen de la memoria (discovery) o de un ruling |
| **`hd-fast-implement`**, antes del cambio | el repo no tiene runner de tests o no tiene CI | **mínimo** | las del runner y la CI van en el Paso 1 de la vía rápida |
| **El humano**, a mano | cuando quiere la suite del repo completa | **completo** | sí: el runner y la CI (Paso 1), y los modelos si no está en Claude Code |

**La cadena nunca corre el modo completo.** Que la suite del repo esté por debajo del 90% no dispara nada: en la cadena, el 90% se exige sobre lo que toca cada ola o cada cambio. Montar la suite entera de un repo es un trabajo en sí mismo, que el humano pide cuando quiere.

Si la invoca la cadena y la memoria no tiene la decisión del runner o de la CI, **no se pregunta**: se usa el recomendado (tabla del Paso 1 y GitHub Actions) y se anota `Ruling: <runner | CI> <X> — <por qué> — <qué cuesta cambiarlo>` en el ledger.

## Modo mínimo (el de la cadena)

Monta lo necesario para que cada cambio pueda escribir y correr sus tests, y para que la suite completa corra en la nube. Nada más.

1. **Detección** (Paso 0, puntos 1 a 3 y 5): runner, comandos y CI existentes. **No se corre la suite existente.**
2. **Runner, si falta**: Paso 3, puntos 1 a 4 (dependencias de desarrollo, timeout de 5 s, umbral de cobertura configurado **sobre los archivos que se miden en cada corrida**, no global, script `test:affected`, fixtures base mínimas, un test humo que pase).
3. **CI, si falta**: Paso 3, punto 5. Si el repo ya tiene runner, no se toca: se usa el que hay.
4. **Commit**: `hd(suite): infraestructura — <runner> + CI <servicio>` en la rama de trabajo de quien la llamó.
5. **`.hd/suite/estado.md`** con runner, comandos (`Tests afectados:`, `Cobertura:`, `Test:` solo CI) y CI, y una línea en el índice de la memoria.
6. Vuelve a la skill que la llamó. No mapea, no escribe tests de la app, no corre la suite completa.

Sin subagentes: lo hace el orquestador de la skill que la llamó, en unos pocos turnos.

## Modo completo (solo a mano)

Es el resto de esta skill: Pasos 0 a 6.

## Subagentes

| Subagente | Qué hace | Qué no hace |
|---|---|---|
| **Orquestador** | Detecta, recomienda, instala el runner, reparte, corre la suite, mide cobertura y tiempos, commitea | No escribe los tests de las áreas |
| **Mapeador** (`mapper-<área>`, hasta 5) | Recorre su área de punta a punta y lista cada regla, rama, borde y bug histórico, con `archivo:línea` | No escribe tests, no edita |
| **Escritor** (`test-<área>`, 1 a 5) | Escribe los tests de su área desde el mapa; corre **solo sus archivos de test** para verlos pasar y medir su tiempo | No toca código de producción ni la configuración del runner, no commitea |

Los escritores son la **única excepción** a la regla de HD de que los subagentes no ejecutan nada: un test que nunca corrió no es un test. Solo corren el runner sobre sus propios archivos; ni build, ni servidores, ni migraciones, ni git.

## Reglas duras

1. **Ningún test pasa de 5 segundos. El objetivo es 3.** El timeout por test se configura en el runner (5 s) y un test que lo supera es rojo. Entre 3 y 5 s se anota en el reporte como lento.
2. **Un test, un comportamiento.** Nada de un test que recorre veinte casos con llamadas asíncronas en un loop: eso es lo que termina tardando de 5 a 60 minutos. Muchos casos de la misma regla van **parametrizados** (`pytest.mark.parametrize`, `test.each`, tablas en Go), así cada caso es un test aparte, con su nombre, su tiempo y su fallo.
3. **Cobertura mínima: 90% de líneas y 90% de ramas**, por repo **y** por módulo de lógica de negocio: un `utils` al 100% no puede esconder un núcleo al 70%. El umbral se configura en el runner y la suite falla si baja.
4. **Las exclusiones se declaran, no se esconden.** Solo pueden quedar fuera de la medición el código generado, las migraciones, los vendors, la configuración y el bootstrap de arranque, cada exclusión con su motivo en `.hd/suite/estado.md`. **Nunca se excluye lógica de negocio para llegar al número.**
5. **Cada rama, su test.** Cada `if`, `else`, `case`, guard, early return, `catch` y helper con decisión tiene al menos un test que la recorre **y verifica su resultado**. Una línea ejecutada sin un assert que dependa de ella no está cubierta: solo aparece como cubierta.
6. **El código de producción no se toca.** Si algo no se puede testear sin cambiarlo, es un hallazgo del reporte, no un refactor. Solo se escriben tests, fixtures, factories, mocks y la configuración del runner.
7. **Un test no certifica un bug.** Si una rama hace algo que parece un error, no se escribe el esperado copiando lo que hace: se marca como fallo esperado (`xfail`, `test.fails`, `t.Skip` con motivo) con el ID del hallazgo, y el hallazgo va al reporte para el humano.
8. **Deterministas y aislados.** Sin red real, sin `sleep`, sin reloj real (tiempo congelado o timers falsos), semillas fijas, sin orden entre tests, sin estado compartido. Los servicios externos se mockean en el borde (HTTP, SDK, cola), nunca la unidad que se está probando.
9. **Asserts que muerden.** Se verifica el comportamiento observable: valor devuelto, estado guardado, error lanzado con su tipo y mensaje, llamada al borde con sus argumentos. Están prohibidos los tests sin assert, los `expect(true)`, el snapshot como único assert, los asserts sobre el mock que el propio test configuró y el `try/catch` que se traga el fallo.
10. **Sin comentarios** en los tests, igual que en el resto del código de HD. El nombre del test dice la regla: `rechaza_el_pedido_si_la_reserva_vencio`, no `test_case_3`.
11. **La suite entera es rápida.** Corre en paralelo cuando el runner lo permite; la suite completa se mide y se reporta. Si pasa de unos minutos, se dice qué la hace lenta.
12. **Sin producción ni datos reales.** Base de prueba local, en memoria o con transacción revertida por test; terceros siempre mockeados.
13. **La suite completa corre en local solo en el modo completo de esta skill.** Fuera de acá corre en la CI, y en local solo los tests afectados (ver la sección siguiente).
14. **Modelos**: si el proyecto tiene su propia regla de delegación (`CLAUDE.md`, `AGENTS.md`, `.claude/rules/` o una skill de delegación para las `hd-*`), esa manda para los roles que cubre. Si no, en Claude Code, `haiku` para los mapeadores y `sonnet` (esfuerzo medium) para los escritores. En otro harness, los que el humano eligió (`[decidido] Modelos` en la memoria); si no están, se preguntan en el Paso 1, junto con el runner.

## La suite completa corre en la nube, nunca en local

Una suite completa puede tardar de 20 a 50 minutos y tomar todos los recursos de la máquina. Por eso, en todo HD:

- **El modo completo de esta skill es el único que corre la suite completa en local**: la está creando y tiene que medirla (Paso 0 y Paso 5). Ninguna otra skill, fase ni agente la corre en local, tampoco "una vez para estar seguros".
- **En local se corren solo los tests afectados**: los nuevos o modificados, los que cubren los archivos de producción tocados y los de sus consumidores directos. La cobertura de lo tocado y los tiempos se miden con esa misma corrida.
- **La suite completa la corre la CI** en cada push de una rama de trabajo (`hd/**`, `hd-fast/**`, `hd-backup/**`). Su resultado es la evidencia de la suite completa: se lee con `gh`, no se reemplaza con una corrida local.
- **Un rojo de la CI se triagea corriendo ese test puntual en local**, sobre el HEAD y sobre la rama base (en un worktree temporal): si también falla en la base, es previo y se registra con su firma; si no, lo rompió el trabajo.
- **Sin CI** (repo sin remote o sin servicio configurado), la suite completa no corre en ningún lado: se anota como riesgo (`Suite completa: sin CI`) y se reporta al humano. Tampoco entonces se corre en local.

### Tests afectados, por runner

| Runner | Tests afectados | Cobertura de lo tocado |
|---|---|---|
| Vitest | `vitest related <archivos> --run` | `--coverage --coverage.include=<archivos>` |
| Jest | `jest --findRelatedTests <archivos>` | `--coverage --collectCoverageFrom=<archivos>` |
| pytest | los archivos de test del área, o `pytest --testmon` si está instalado | `--cov=<módulos> --cov-branch` |
| `go test` | los paquetes tocados y los que los importan | `-coverpkg=<paquetes tocados>` |
| JUnit (Gradle / Maven) | `--tests <clases>` / `-Dtest=<clases>` del módulo | JaCoCo filtrado a las clases tocadas |
| xUnit | `dotnet test --filter <clases>` | coverlet con `Include` |
| RSpec / Pest / PHPUnit | los archivos de test del área | SimpleCov / PCOV filtrados |

El comando queda en `.hd/suite/estado.md` y en el spec como `Tests afectados:`. Si el runner no sabe calcular los afectados, la lista la arma quien corre: los tests de los archivos tocados más los de los archivos que los importan.

### La CI: dónde corre la suite completa

Recomendado: **GitHub Actions**. Es el más barato: gratis en repos públicos, con minutos mensuales incluidos en los privados, y si el repo ya vive en GitHub no suma cuentas ni integraciones. Otras opciones, según dónde viva el repo:

| Servicio | Cuándo conviene |
|---|---|
| **GitHub Actions** (recomendado) | El repo está en GitHub. |
| GitLab CI | El repo está en GitLab. |
| Bitbucket Pipelines | El repo está en Bitbucket. |
| CircleCI / Buildkite | El equipo ya los usa, o hacen falta máquinas más grandes o propias. |

El workflow (`.github/workflows/hd-tests.yml`, o el equivalente del servicio):

- se dispara en `push` a `hd/**`, `hd-fast/**` y `hd-backup/**`, en `pull_request` y a mano (`workflow_dispatch`);
- corre la suite completa con cobertura y duraciones, con los mismos umbrales que la configuración del runner, y sube el reporte como artefacto;
- cachea las dependencias, tiene `timeout-minutes` y `concurrency` por rama con `cancel-in-progress`: un push nuevo cancela la corrida vieja, que ya no importa;
- no usa secretos de producción: la suite no los necesita (regla 12).

Cómo se lee, con GitHub Actions:

- corrida de un commit: `gh run list --branch <rama> --workflow hd-tests.yml --commit <sha> -L 1`;
- esperar el resultado: `gh run watch <id> --exit-status`, en segundo plano o con un chequeo cada varios minutos; **nunca** un poll corto, y nunca se para el resto del trabajo para esperarla si hay algo útil que hacer mientras;
- fallos: `gh run view <id> --log-failed` redirigido a un log; al contexto, solo los tests rojos y su firma;
- cobertura global: el reporte que subió la corrida (`gh run download <id>`).

## Paso 0 — Detección

1. Leé `.hd/memory.md` (el índice) si existe: el runner y los comandos pueden estar decididos.
2. Por cada repo del workspace: lenguaje, framework, gestor de paquetes, runner y tests existentes, comando de tests, herramienta de cobertura y su último número si se puede medir, CI.
3. **Workspace multi-repo**: listá los repos y **cómo se conectan** (un front que consume una API, servicios que se hablan por HTTP o colas, paquetes compartidos, eventos). Cada conexión es un contrato que la suite tiene que cubrir de los dos lados.
4. Solo en modo completo: corré la suite existente, si hay, y anotá el baseline: verdes, rojos, cobertura y tiempos. Un rojo previo no se arregla acá: se reporta.
5. **Rama**: en modo mínimo, trabajá en la rama de trabajo que ya existe (`hd/<trabajo>` o `hd-fast/<slug>`). En modo completo, creá siempre `hd/suite-test` desde la rama donde está parado (`dev`, `testing` o la que sea): nunca se commitea en la rama del humano.

## Paso 1 — Recomendación y elección del runner

Solo si la invoca el humano, o la vía rápida, y la memoria no tiene la decisión. Fuera de Claude Code, en modo completo y sin modelos en la memoria, en el mismo mensaje va la pregunta de modelos por rol (mapeo y escritura) entre los disponibles. **Una pregunta por repo, todas en un mismo mensaje.**

Por cada repo, presentá 2 o 3 opciones con:

- **cuál recomendás y por qué** encaja en ese ecosistema: lenguaje, framework, herramientas que ya están instaladas, velocidad, soporte de paralelismo, mocks, cobertura de ramas, timers falsos;
- qué cubre cada una: lógica de negocio (unitario e integración) o flujos de punta a punta en el navegador;
- el costo: dependencias nuevas, configuración, velocidad.

Referencia (la recomendación final sale del repo, no de esta tabla):

| Ecosistema | Lógica e integración | Cobertura | Flujos en navegador |
|---|---|---|---|
| TS/JS con Vite | **Vitest** (rápido, nativo de Vite, compatible con Jest) | `@vitest/coverage-v8` | Playwright |
| TS/JS sin Vite, Node | **Jest** o Vitest | `--coverage` (istanbul / v8) | Playwright |
| Python | **pytest** + `pytest-timeout` + `pytest-xdist` | `pytest-cov` (`--cov-branch`) | Playwright para Python |
| Go | **`go test`** con tablas | `-cover -covermode=atomic` | Playwright |
| Java / Kotlin | **JUnit 5** + Mockito / MockK | JaCoCo | Playwright |
| .NET | **xUnit** | coverlet | Playwright |
| Ruby | **RSpec** | SimpleCov (`enable_coverage :branch`) | Capybara / Playwright |
| PHP | **Pest** o PHPUnit | Xdebug / PCOV | Playwright |

Los flujos de punta a punta en el navegador son **pocos y cortos**: solo los críticos, con el estado sembrado por API y la sesión reusada (sin loguearse por la UI en cada test), y con el mismo tope de 5 segundos. La cobertura de la lógica se consigue abajo, no con el navegador.

La respuesta va a la memoria como `[decidido] Suite <repo>: <runner> + <cobertura> (+ <flujos en navegador>) — humano, <fecha>`.

**Si el repo no tiene CI que corra la suite**, en el mismo mensaje va la pregunta del servicio: GitHub Actions recomendado (el más barato y, si el repo está en GitHub, sin cuentas nuevas) y las alternativas de la tabla que encajen con dónde vive el repo. La respuesta va como `[decidido] CI <repo>: <servicio> — humano, <fecha>`. Si el humano no quiere CI, se anota igual (`[decidido] CI <repo>: ninguna — la suite completa no corre fuera de esta skill`) y es un riesgo que cada fase reporta.

## Paso 2 — Mapeo de punta a punta

Despachá **hasta 5 `mapper-<área>`** en un solo mensaje, con áreas disjuntas: por módulo, dominio o repo. Modelo: el de tareas mecánicas (regla 14).

Cada mapeador entrega `.hd/suite/mapa/<área>.md` con, por unidad (función, clase, endpoint, handler, job):

- **Reglas**: cada rama (`if`, `case`, guard, early return, `catch`), en una línea: condición y resultado, con `archivo:línea`.
- **Bordes**: vacío, nulo, límite, duplicado, formato inválido, permisos, concurrencia, zona horaria, redondeo.
- **Errores**: qué lanza o devuelve y con qué código o mensaje.
- **Historia**: `git log -L` o `git blame` sobre las ramas raras y `git log --grep` de fix, bug, hotfix y revert. Cada bug arreglado es un **test de regresión obligatorio**, con el commit como fuente.
- **Contratos entre repos**: qué consume y qué produce, con su esquema.
- **Dependencias externas** que hay que mockear.
- **Prioridad**: `núcleo` (dinero, permisos, datos, estados del negocio), `soporte` o `periferia`.

El orquestador junta los mapas en `.hd/suite/mapa.md` (índice y prioridades) sin pegarlos en su contexto: los pasa por ruta.

## Paso 3 — Infraestructura (orquestador)

1. Instalá el runner, la cobertura y el plugin de timeout como **dependencias de desarrollo**, con el gestor del repo.
2. Configurá:
   - timeout por test: **5 s**; umbral de "lento": 3 s;
   - umbral de cobertura: **90% de líneas y 90% de ramas**, global y por módulo de núcleo;
   - exclusiones declaradas (regla 4);
   - paralelismo, orden aleatorio si el runner lo soporta, y reporte de duraciones (`--durations`, reporter JSON o equivalente);
   - scripts del repo: `test`, `test:coverage` y `test:affected` (o el equivalente del ecosistema), este último con el comando de tests afectados de la tabla.
3. Fixtures base: factories de datos, mock de reloj y de HTTP, base de prueba aislada.
4. Un test humo que pase, para probar que la infraestructura funciona.
5. **CI**: el workflow del servicio decidido, con lo que pide la sección de la CI. Si el repo ya tiene CI, se le suma el job de la suite en vez de crear otra.
6. Commit: `hd(suite): infraestructura — <runner> + CI <servicio>`.

## Paso 4 — Escritura por áreas

Despachá **de 1 a 5 `test-<área>`** en un solo mensaje, con áreas disjuntas (cada uno escribe solo en sus archivos de test) y el modelo de implementación (regla 14). Primero las áreas de `núcleo`.

Brief de cada escritor, por ruta:

- su mapa (`.hd/suite/mapa/<área>.md`) y las convenciones del repo (las líneas que aplican, copiadas; no la memoria entera);
- **las reglas duras de esta skill**, en especial la 1, 2, 5, 7 y 9;
- el comando para correr **solo sus archivos** y ver su tiempo;
- su reporte: `.hd/suite/reports/test-<área>.md`, con las reglas cubiertas, las que no pudo cubrir y por qué, los hallazgos (bugs aparentes, código no testeable) y los tests de más de 3 s.

Contrato del escritor:

1. Cubre **cada regla** de su mapa, empezando por el núcleo y las regresiones de git.
2. Corre sus archivos hasta que pasen y ninguno supere los 3 s. Si uno no baja de 5, lo parte o mockea lo que lo hace lento; no sube el timeout.
3. No toca producción, la configuración del runner ni los archivos de otro escritor.
4. Lo que parece un bug va como fallo esperado más hallazgo (regla 7).

## Paso 5 — Gate de la suite (orquestador)

Corré **la suite completa** con cobertura y duraciones, y redirigí la salida a `.hd/suite/logs/`. Es la única corrida local de la suite completa que permite HD:

1. **Verde**: todos los tests pasan, salvo los fallos esperados declarados.
2. **Cobertura**: 90% o más de líneas y de ramas por repo y por módulo de núcleo.
3. **Tiempo**: ningún test por encima de 5 s; los de más de 3 s, listados.
4. **Estabilidad**: una segunda corrida en otro orden da el mismo resultado. Un test que cambia de resultado es inestable y es rojo.
5. **Sin comentarios** agregados en los tests.

Si algo falla, hay **una sola ronda de huecos**: los mismos escritores, o uno nuevo por área, reciben la lista exacta de lo que no está cubierto (archivo, líneas y ramas del reporte de cobertura), los tests rojos, inestables o lentos, y corrigen. Después se re-corre el gate una vez.

Si sigue por debajo, **no se baja el umbral ni se excluye código para llegar**: se reporta qué quedó sin cubrir y por qué (código muerto, código no testeable sin refactor, dependencia imposible de aislar), y lo decide el humano.

## Paso 6 — Estado, commit y entrega

- **`.hd/suite/estado.md`**: runner por repo, comandos (`Test:`, `Tests afectados:`, `Cobertura:`), CI (servicio, workflow y cómo se lee), cobertura de líneas y de ramas (global y por módulo), duración de la suite, tests lentos, exclusiones con motivo, fallos esperados con su hallazgo, contratos entre repos cubiertos y fecha.
- **Memoria**: `[hecho] Suite <repo>: <runner>, comando <...>, afectados <...>, cobertura <...>, CI <servicio y workflow> — fuente: .hd/suite/estado.md`.
- **Commits**: uno por área (`hd(suite): tests de <área>`) más el de estado y mapa (`hd(suite): estado y mapa`).
- **Push**: si la invocó el humano, al final `git push --set-upstream <remote> hd/suite-test` y quedate parado en esa rama. Si la invocó la cadena, el push lo hace la skill que la llamó. Nunca a la rama base, a la default ni a `main`/`master`, y nunca `--force`.
- **Primera corrida de la CI**, si la invocó el humano: el push la dispara. Esperala sin poll corto; tiene que dar el mismo verde que el gate local. Si da otro resultado (entorno, dependencias, timeouts), se corrige el workflow, no los tests, y se anota.
- **Entrega**, si la invocó el humano: cobertura alcanzada, duración de la suite, link de la corrida de la CI y su resultado, hallazgos (los bugs aparentes primero), qué quedó sin cubrir, cómo correr los tests afectados y que la suite completa corre en la CI. Si la invocó la cadena, vuelve a la skill que la llamó con la ruta de `estado.md`.

## Workspace con varios repos

- **Cada repo, su runner, su cobertura y su umbral**: un repo Python y uno TS no comparten herramienta.
- **Los contratos se prueban de los dos lados**: el consumidor contra un mock construido con el esquema real del productor, y el productor verificando que sigue entregando ese esquema. Si el esquema vive en un repo, los dos lo leen de ahí y no se copia.
- **Los flujos que cruzan repos** de punta a punta solo si todos se pueden levantar en local y el test entra en el tope de tiempo. Si no, se declaran como no cubiertos y los cubren los contratos.
- Commits por repo; `.hd/suite/` vive en el repo principal del workspace y cada repo lleva su propio `estado.md`.

## Relación con las otras skills

| Skill | Relación |
|---|---|
| `hd-discovery` | Detecta si hay runner y CI. Si faltan, hace las preguntas y las deja en la memoria para que la cadena no vuelva a preguntar. |
| `hd-implement` | Si falta el runner o la CI, corre el modo mínimo antes de la ola 1. Después, cada ola escribe sus tests. |
| `hd-fast-implement` | Si falta el runner o la CI, corre el modo mínimo antes del cambio. |
| `hd-review` | Juzga los tests del trabajo con el mismo criterio que esta skill. |

## Si dudás de un atajo

Las excusas habituales para saltear una regla, y por qué no valen, están en `reference.md` (en esta misma carpeta). No hace falta leerlo para correr la skill.
