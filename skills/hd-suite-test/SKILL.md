---
name: hd-suite-test
description: "Skill independiente de Hiper-driven (HD): monta la suite de tests automatizados de un repo, o de un workspace con varios repos conectados entre sí, cuando no existe o no llega al 90% de cobertura. La invoca el humano a mano, o la cadena cuando el repo no tiene suite: hd-implement antes de la ola 1 y hd-fast-implement antes del cambio. El runner lo elige el humano (pytest, Jest, Vitest, Playwright, JUnit, Go test…): la skill le explica qué opciones encajan en su ecosistema, cuál conviene y por qué, y registra la decisión en la memoria. Con la decisión tomada, agentes mapeadores recorren la app de punta a punta —lógica de negocio, cada rama de cada if y cada case, helpers, errores, bugs viejos según git— y un equipo de escritores cubre cada regla con tests. Cobertura mínima de 90% de líneas y de ramas; ningún test pasa de 5 segundos (objetivo: 3). No toca código de producción."
---

# HD — `hd-suite-test`: la suite que protege la lógica de negocio

Esta skill **no es una fase**. Monta la suite de tests automatizados de un repo o de un workspace multi-repo, para que arreglar o agregar algo no rompa lo que ya funciona.

La premisa: **una función con varios `if`, varios `case` y varios helpers no es desprolijidad: es la cicatriz de los casos borde, bugs y errores que costó dejar la app andando.** Cada una de esas ramas es una regla de negocio que alguien pagó, y cada una tiene que quedar cubierta por un test que falle el día que alguien la rompa.

## Cuándo corre

| Quién la invoca | Cómo | Preguntas |
|---|---|---|
| **El humano**, a mano | sobre el repo o workspace actual | sí: el runner (Paso 1) |
| **`hd-implement`**, antes de la ola 1 | el repo del trabajo no tiene suite | **no**: la decisión ya está en `.hd/memory.md` desde discovery |
| **`hd-fast-implement`**, antes del cambio | el repo no tiene suite | la pregunta del runner va en el Paso 1 de la vía rápida |

Si la invoca la cadena y la memoria no tiene la decisión del runner, **no se pregunta**: se usa el recomendado de la tabla del Paso 1 y se anota `Ruling: runner <X> — <por qué> — <qué cuesta cambiarlo>` en el ledger.

Si el repo ya tiene suite con **90% o más** de líneas y ramas, la skill no hace nada: lo dice y termina. Si tiene suite pero no llega, **completa**: usa el runner existente (no se cambia un runner que ya funciona) y cubre los huecos.

## Subagentes

| Subagente | Qué hace | Qué no hace |
|---|---|---|
| **Orquestador** | Detecta, recomienda, instala el runner, reparte, corre la suite, mide cobertura y tiempos, commitea | No escribe los tests de las áreas |
| **Mapeador** (`mapper-<área>`, hasta 5) | Recorre su área de punta a punta y lista cada regla, rama, borde y bug histórico, con `archivo:línea` | No escribe tests, no edita |
| **Escritor** (`test-<área>`, 2 a 5) | Escribe los tests de su área desde el mapa; corre **solo sus archivos de test** para verlos pasar y medir su tiempo | No toca código de producción ni la configuración del runner, no commitea |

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

## Paso 0 — Detección

1. Leé `.hd/memory.md` si existe: el runner y los comandos pueden estar decididos.
2. Por cada repo del workspace: lenguaje, framework, gestor de paquetes, runner y tests existentes, comando de tests, herramienta de cobertura y su último número si se puede medir, CI.
3. **Workspace multi-repo**: listá los repos y **cómo se conectan** (un front que consume una API, servicios que se hablan por HTTP o colas, paquetes compartidos, eventos). Cada conexión es un contrato que la suite tiene que cubrir de los dos lados.
4. Corré la suite existente, si hay, y anotá el baseline: verdes, rojos, cobertura y tiempos. Un rojo previo no se arregla acá: se reporta.
5. **Rama**: si la invoca la cadena, trabajá en la rama de trabajo que ya existe (`hd/<trabajo>` o `hd-fast/<slug>`). Si la invoca el humano, creá siempre `hd/suite-test` desde la rama donde está parado (`dev`, `testing` o la que sea): nunca se commitea en la rama del humano.

## Paso 1 — Recomendación y elección del runner

Solo si la invoca el humano, o la vía rápida, y la memoria no tiene la decisión. **Una pregunta por repo, todas en un mismo mensaje.**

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

## Paso 2 — Mapeo de punta a punta

Despachá **hasta 5 `mapper-<área>`** en un solo mensaje, con áreas disjuntas: por módulo, dominio o repo. Modelo: el más barato o rápido que cumpla.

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
   - scripts del repo: `test` y `test:coverage` (o el equivalente del ecosistema).
3. Fixtures base: factories de datos, mock de reloj y de HTTP, base de prueba aislada.
4. Un test humo que pase, para probar que la infraestructura funciona.
5. Commit: `hd(suite): infraestructura — <runner>`.

## Paso 4 — Escritura por áreas

Despachá **entre 2 y 5 `test-<área>`** en un solo mensaje, con áreas disjuntas (cada uno escribe solo en sus archivos de test) y el modelo de mejor relación calidad/precio. Primero las áreas de `núcleo`.

Brief de cada escritor, por ruta:

- su mapa (`.hd/suite/mapa/<área>.md`), la memoria y las convenciones del repo;
- **las reglas duras de esta skill**, en especial la 1, 2, 5, 7 y 9;
- el comando para correr **solo sus archivos** y ver su tiempo;
- su reporte: `.hd/suite/reports/test-<área>.md`, con las reglas cubiertas, las que no pudo cubrir y por qué, los hallazgos (bugs aparentes, código no testeable) y los tests de más de 3 s.

Contrato del escritor:

1. Cubre **cada regla** de su mapa, empezando por el núcleo y las regresiones de git.
2. Corre sus archivos hasta que pasen y ninguno supere los 3 s. Si uno no baja de 5, lo parte o mockea lo que lo hace lento; no sube el timeout.
3. No toca producción, la configuración del runner ni los archivos de otro escritor.
4. Lo que parece un bug va como fallo esperado más hallazgo (regla 7).

## Paso 5 — Gate de la suite (orquestador)

Corré **la suite completa** con cobertura y duraciones, y redirigí la salida a `.hd/suite/logs/`:

1. **Verde**: todos los tests pasan, salvo los fallos esperados declarados.
2. **Cobertura**: 90% o más de líneas y de ramas por repo y por módulo de núcleo.
3. **Tiempo**: ningún test por encima de 5 s; los de más de 3 s, listados.
4. **Estabilidad**: una segunda corrida en otro orden da el mismo resultado. Un test que cambia de resultado es inestable y es rojo.
5. **Sin comentarios** agregados en los tests.

Si algo falla, hay **una sola ronda de huecos**: los mismos escritores, o uno nuevo por área, reciben la lista exacta de lo que no está cubierto (archivo, líneas y ramas del reporte de cobertura), los tests rojos, inestables o lentos, y corrigen. Después se re-corre el gate una vez.

Si sigue por debajo, **no se baja el umbral ni se excluye código para llegar**: se reporta qué quedó sin cubrir y por qué (código muerto, código no testeable sin refactor, dependencia imposible de aislar), y lo decide el humano.

## Paso 6 — Estado, commit y entrega

- **`.hd/suite/estado.md`**: runner por repo, comandos (`Test:`, `Cobertura:`), cobertura de líneas y de ramas (global y por módulo), duración de la suite, tests lentos, exclusiones con motivo, fallos esperados con su hallazgo, contratos entre repos cubiertos y fecha.
- **Memoria**: `[hecho] Suite <repo>: <runner>, comando <...>, cobertura <...> — fuente: .hd/suite/estado.md`.
- **Commits**: uno por área (`hd(suite): tests de <área>`) más el de estado y mapa (`hd(suite): estado y mapa`).
- **Push**: si la invocó el humano, al final `git push --set-upstream <remote> hd/suite-test` y quedate parado en esa rama. Si la invocó la cadena, el push lo hace la skill que la llamó. Nunca a la rama base, a la default ni a `main`/`master`, y nunca `--force`.
- **Entrega**, si la invocó el humano: cobertura alcanzada, duración de la suite, hallazgos (los bugs aparentes primero), qué quedó sin cubrir y cómo correr la suite. Si la invocó la cadena, vuelve a la skill que la llamó con la ruta de `estado.md`.

## Workspace con varios repos

- **Cada repo, su runner, su cobertura y su umbral**: un repo Python y uno TS no comparten herramienta.
- **Los contratos se prueban de los dos lados**: el consumidor contra un mock construido con el esquema real del productor, y el productor verificando que sigue entregando ese esquema. Si el esquema vive en un repo, los dos lo leen de ahí y no se copia.
- **Los flujos que cruzan repos** de punta a punta solo si todos se pueden levantar en local y el test entra en el tope de tiempo. Si no, se declaran como no cubiertos y los cubren los contratos.
- Commits por repo; `.hd/suite/` vive en el repo principal del workspace y cada repo lleva su propio `estado.md`.

## Relación con las otras skills

| Skill | Relación |
|---|---|
| `hd-discovery` | Detecta si hay suite. Si no la hay, hace la pregunta del runner y la deja en la memoria para que la cadena no tenga que volver a preguntar. |
| `hd-implement` | Si el repo no tiene suite, corre esta skill antes de la ola 1 con la decisión de la memoria. Después, cada ola escribe sus tests sobre esta suite. |
| `hd-fast-implement` | Si el repo no tiene suite, corre esta skill antes del cambio. |
| `hd-review` | Juzga los tests de cada ola con el mismo criterio que esta skill. |

## Racionalizaciones comunes (y su realidad)

| Excusa | Realidad |
|---|---|
| "Un test que recorre todos los casos es más completo" | Es más lento y, cuando falla, no dice cuál. Parametrizá: cada caso, su test. |
| "Subo el timeout a 30 s, el endpoint es lento" | El test mockea lo lento. Un test de 30 s es una suite de horas. |
| "Este `if` es raro, seguro es código muerto" | Es una cicatriz hasta que git o el humano digan lo contrario: se cubre y se pregunta en el reporte. |
| "Excluyo este módulo y llego al 90" | Excluir lógica de negocio para llegar al número es mentir con la cobertura. Se reporta lo que falta. |
| "El código está así, escribo el esperado que da" | Si parece un bug, es fallo esperado más hallazgo. Un test que certifica un bug lo protege. |
| "Mockeo la función que estoy probando, es más fácil" | Entonces el test prueba el mock. Se mockea el borde, no la unidad. |
| "Toco un poco el código para poder testearlo" | Esta skill no toca producción. Lo no testeable es un hallazgo. |
| "Con cobertura de líneas alcanza" | Las reglas viven en las ramas. Se miden las dos. |
| "Lo corro una vez y listo" | Una segunda corrida en otro orden destapa los tests que dependen de otros. |
| "El escritor no puede ejecutar, como el resto de HD" | Es la excepción de esta skill: un test que nunca corrió no es un test. Solo corre sus archivos. |
