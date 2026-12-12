---
name: hd-suite-test
description: "Monta los tests automáticos de un repo en Hiper-driven (HD), sin tocar código de producción. Modo mínimo: lo usa hd antes del cambio cuando al repo le falta el runner, la medición de cobertura o la CI; instala solo lo que falta y deja el comando de tests afectados. Modo completo: solo cuando el humano lo pide a mano, para crear o completar la suite de un repo o de un workspace con varios repos, con agentes que mapean las reglas, las cubren y las prueban con mutaciones."
---

# HD — `hd-suite-test`

Monta los tests automáticos de un repo, para que arreglar o agregar algo no rompa lo que ya funciona. No toca código de producción.

## De dónde parte

**Una suite sirve si avisa cuando se rompe algo que le importa al negocio.** No por la cantidad de tests ni por el porcentaje de cobertura. De ahí salen cuatro ideas:

1. **El código dice qué hace la app, no qué debería hacer.** Un test que copia lo que devuelve el código aprueba también sus bugs. El esperado sale de una fuente: el humano, la documentación, un contrato, un commit que arregló algo.
2. **Una rama rara es una pista, no una regla ni basura.** Suele ser la cicatriz de un bug o de un caso borde que costó resolver, así que no se descarta. Pero también puede ser código muerto o un bug vigente: se busca de dónde salió y, si importa y no se sabe, se pregunta.
3. **Primero lo que más cuesta si se rompe**: dinero, permisos, datos y estados del negocio.
4. **La cobertura muestra lo que falta, no prueba lo que está.** El 90% es el piso. Lo que prueba que un test protege una regla es romper la regla y ver que el test falla.

## Qué modo corre

| Quién la invoca | Cuándo | Modo |
|---|---|---|
| **`hd`**, antes del cambio | falta el runner, la medición de cobertura o la CI | **mínimo**: este archivo |
| **`hd-init`**, al arrancar un proyecto | se está creando la base | **mínimo**: este archivo |
| **El humano**, a mano | quiere crear o completar la suite del repo | **completo**: leé `completo.md` (en esta misma carpeta) y seguilo |

**`hd` nunca corre el modo completo.** Que el repo tenga poca cobertura no dispara nada: en `hd`, el 90% se exige sobre lo que toca cada cambio.

## Modo mínimo

Lo hace el orquestador de `hd`, sin subagentes y en pocos turnos, en la rama de trabajo que ya abrió `hd`. **Se instala solo lo que falta**; la configuración que el repo ya tiene no se cambia.

1. **Detectá** lenguaje, gestor de paquetes, runner, cobertura, comandos y CI. No corras la suite existente. El runner y la CI ya los eligió el humano en el Paso 1 de `hd`, o están en la memoria.
2. **Runner, si falta**: como dependencia de desarrollo, con timeout de 5 s por test y un test humo. Si el repo ya tiene runner, no le impongas el timeout: puede poner en rojo tests que hoy pasan.
3. **Cobertura, si falta**: la herramienta que corresponde al runner.
4. **Comando de tests afectados** (`test:affected` o el equivalente), con el umbral de 90% **en ese comando**, no en la configuración compartida.
5. **CI, si falta**: ver "La CI". Exige los tests en verde e **informa** la cobertura, sin umbral: un repo que recién empieza no llega al 90% y quedaría siempre en rojo.
6. **Probá lo que montaste**: el test humo pasa con el comando de tests afectados.
7. **Anotá y commiteá**: `.hd/suite/estado.md` (runner, `Tests afectados:`, `Cobertura:`, `Suite completa:` solo en CI, y la CI), una entrada fija en la memoria, y el commit `hd(suite): infraestructura — <lo que se montó>`.

Con `hd-init`, el commit y la rama son los que dice esa skill, y la suite completa se corre una vez: todavía es solo el test humo.

Después volvé a la skill que te llamó. No se mapea la app, no se escriben sus tests y no se corre la suite completa.

Si la memoria dice `CI <repo>: ninguna`, la CI no falta: el humano decidió no tenerla. No se vuelve a montar ni a preguntar.

## Dónde se guarda

Si el proyecto usa **Hiper-Driven-Memory** (`hdm.py estado`, de la skill `hd`), no se escriben archivos en `.hd/suite/`:

- `.hd/suite/estado.md` es el documento `suite/estado`: `hdm.py leer suite/estado` y `hdm.py guardar suite/estado`.
- Los mapas, briefs, reportes y logs del modo completo van en `<trabajo>/suite/`. Al terminar, cada mapa se guarda como `suite/mapa/<área>`; lo demás se borra.

Sin la base, todo va en `.hd/suite/`, como dicen los pasos.

## Elegir el runner

Lo elige el humano, una vez por repo. Presentale 2 o 3 opciones con la que recomendás, por qué encaja con lo que el repo ya usa y qué costo tiene. La recomendación sale del repo, no de esta tabla:

| Ecosistema | Lógica e integración | Cobertura |
|---|---|---|
| TS/JS con Vite | **Vitest** | `@vitest/coverage-v8` |
| TS/JS sin Vite, Node | **Vitest** o Jest | v8 / istanbul |
| Python | **pytest** + `pytest-timeout` + `pytest-xdist` | `pytest-cov` con `--cov-branch` |
| Go | **`go test`** con tablas | `-coverprofile`; mide sentencias, **no ramas** |
| Java / Kotlin | **JUnit 5** + Mockito / MockK | JaCoCo |
| .NET | **xUnit** | coverlet |
| Ruby | **RSpec** | SimpleCov (`enable_coverage :branch`) |
| PHP | **Pest** o PHPUnit | Xdebug; PCOV **no mide ramas** |

Para flujos en el navegador, Playwright, y solo si el humano los quiere.

- **Si la herramienta no mide ramas**, el 90% se exige sobre lo que mide y se anota en `estado.md`. Las ramas se controlan con la lista de reglas y las mutaciones.
- **Si el runner no tiene timeout por test** (Go lo tiene por paquete), el tope de 5 s se controla con el reporte de duraciones.

La respuesta va a la memoria: `[decidido] Suite <repo>: <runner> + <cobertura> — humano, <fecha>`.

## Tests afectados

Es lo único que corre en local: los tests nuevos o modificados, los que cubren los archivos tocados y los de sus consumidores directos. La cobertura de lo tocado y las duraciones salen de esa misma corrida.

| Runner | Tests afectados | Cobertura de lo tocado |
|---|---|---|
| Vitest | `vitest related <archivos> --run` | `--coverage --coverage.include=<archivo>` (uno por archivo) `--coverage.thresholds.lines=90 --coverage.thresholds.branches=90` |
| Jest | `jest --findRelatedTests <archivos>` | `--coverage --collectCoverageFrom=<archivo>` (uno por archivo) `--coverageThreshold='{"global":{"lines":90,"branches":90}}'` |
| pytest | los archivos de test del área | `--cov=<módulo> --cov-branch --cov-fail-under=90` (un solo número, líneas y ramas juntas) |
| `go test` | los paquetes tocados y los que los importan | `-coverpkg=<paquetes tocados>` |
| JUnit (Gradle / Maven) | `--tests <clases>` / `-Dtest=<clases>` | JaCoCo filtrado a las clases tocadas |
| xUnit | `dotnet test --filter <clases>` | coverlet con `Include` |
| RSpec / Pest / PHPUnit | los archivos de test del área | SimpleCov / Xdebug, filtrados |

Si el runner no calcula los afectados, la lista la arma quien corre: los tests de los archivos tocados más los de los archivos que los importan. No uses herramientas que necesiten una primera corrida completa para armar su índice (`pytest --testmon`).

## La suite completa corre en la nube

Puede tardar de 20 a 50 minutos y tomar toda la máquina. Por eso, **en local no la corre nadie**, tampoco "una vez para estar seguros". La única excepción es el modo completo, que la está creando.

- **La corre la CI** en el PR de la rama de trabajo. Ese resultado es la evidencia, y sin verde no se mergea.
- **Un rojo de la CI** se investiga corriendo ese test puntual en local, en el HEAD y en la rama base (en un worktree temporal). Si también falla en la base, es previo y se registra; si no, lo rompió el trabajo.
- **Sin CI**, la suite completa no corre en ningún lado: se anota como riesgo (`Suite completa: sin CI`) y se le avisa al humano.

## La CI

El servicio lo elige el humano. Recomendá **GitHub Actions** si el repo está en GitHub: es gratis en repos públicos, incluye minutos en los privados y no suma cuentas. Si el repo está en otro lado, GitLab CI o Bitbucket Pipelines; CircleCI o Buildkite, si el equipo ya los usa. La respuesta va a la memoria: `[decidido] CI <repo>: <servicio | ninguna> — humano, <fecha>`.

Con GitHub Actions, copiá `templates/hd-tests.yml` a `.github/workflows/` y completá los `<parámetros>`, con la última versión mayor de cada action. En otro servicio, lo mismo con su sintaxis. Si el repo ya tiene CI que corre los tests, no crees otra: sumale lo que le falte de esta lista.

- **Corre solo en dos PR**: el de cada rama de trabajo a la rama base y el de la rama base a la productiva. Prueba la mezcla de las dos ramas, que es lo que queda después del merge.
- **No corre en los push.** Un commit nuevo en el PR cancela la corrida vieja.
- **Corre la suite completa** con cobertura y duraciones, y sube el reporte aunque falle.
- **Umbral de cobertura**: ninguno después del modo mínimo; el que deja el modo completo, si corrió.
- **Sin secretos de producción.**

Cómo se lee, con `gh`:

- corrida de un commit: `gh run list --workflow hd-tests.yml --commit <sha> -L 1`;
- esperarla: el vigilante del Paso 6 de `hd` (`templates/pr.sh vigilar <pr>`), nunca con un poll corto;
- fallos: `gh run view <id> --log-failed` redirigido a un log; al contexto, solo los tests rojos y su firma;
- cobertura: `gh run download <id>`.

## Si dudás de un atajo

Las excusas habituales, y por qué no valen, están en `reference.md` (en esta misma carpeta). No hace falta leerlo para correr la skill.
