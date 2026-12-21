# Hiper-driven (HD)

**HD** es un framework de trabajo con agentes en el que **el humano dirige y los agentes ejecutan**. Vos decidís qué se hace y por qué. La sesión (el **orquestador**) pregunta lo que haga falta, lee el código, y lo lleva hasta el final: implementación, tests, mutaciones que prueban que los tests muerden, commit en una rama propia, registro y entrega. Usa los subagentes que hacen falta y ninguno más, pero **quien escribe el código nunca escribe sus tests**. Al terminar cada pedido, abre su PR a tu rama y lo mergea cuando la CI está en verde; si el pedido es de riesgo alto, espera tu OK.

Se invoca con **`/hd`**. Además está `hd-suite-test`, que monta la suite de tests: `/hd` la usa cuando al repo le falta el runner, la medición de cobertura o la CI, y también se puede invocar a mano. Y `hd-init-memory`, que crea la memoria persistente del proyecto.

Tres pilares:

- **Las decisiones son del humano.** El orquestador no planifica por vos ni frena un cambio porque sea grande: en cada pedido pregunta lo que solo vos sabés y te muestra lo que está asumiendo, aunque el pedido parezca claro (en los triviales, sin frenar a esperar); registra el riesgo y sigue.
- **Nadie verifica su propio trabajo.** Quien implementa no escribe los tests, y quien escribe los tests no mira la implementación. Las mutaciones de control prueban que los tests detectan cuando el código se rompe, y no las elige quien los escribió.
- **Los tests no se negocian.** Cada pedido sale con sus tests: 90% o más de cobertura de las líneas del diff (medido con diff-cover), cada rama nueva con un test por lado, y ningún test por encima de 5 segundos. En local corren solo los tests afectados; **la suite completa corre en la CI**, en la nube.

> **Por qué así.** HD empezó como una cadena de 5 fases (discovery, spec, implementación con olas de subagentes, revisión y cierre). En la práctica, con el humano dirigiendo las decisiones, una vía directa daba resultados igual de buenos, tardaba unas 6 veces menos y gastaba muchos menos tokens. HD hoy es esa vía directa, con lo que valía la pena de la cadena: subagentes con contexto fresco, mutaciones de control, memoria escrita y, para el frontend, prototipo a pedido y capturas. La cadena sigue en el historial de git.

---

## Quién escribe el código y quién lo prueba

No hay modos para elegir. El tamaño del pedido decide cuántos agentes trabajan:

| Pedido | Código | Tests |
|---|---|---|
| **Trivial** (un texto, un rename) | Orquestador | Los que ya existen |
| **Normal**, uno solo | Orquestador | Un `test` |
| **Extenso**, backend o frontend | Un `dev` por parte | Un `test` por parte |
| **Varios pedidos** a la vez | Un `dev` por pedido | Un `test` por pedido |
| **Riesgo alto** | Igual que en normal | Un `test`, un `revisor` y tu OK para mergear |

- **En un pedido suelto, el orquestador escribe el código** porque ya investigó y habló con vos; un subagente tendría que leer todo de nuevo.
- **Con varios pedidos, va un dev por pedido**: si no, la sesión se alarga y cada turno relee todo lo anterior.
- **Lo extenso se parte por comportamiento** (un endpoint, una vista, un flujo) y las partes avanzan a la vez, con un contrato común. Un dev grande y después un test grande es la forma más lenta.
- **Cada comando pesado corre una sola vez, y de a uno**: tests, lint y typecheck repetidos por varios agentes tardan más que escribir el código. Si tu PC tiene pocos recursos, `Local: chica` deja en la CI los tests de los consumidores y el lint del proyecto.
- **Los tests los escribe siempre otro agente**, sin ver el código. Si los escribiera el mismo, un malentendido quedaría igual en los dos y todo daría verde. Conviene que use otro modelo.
- **Si tu herramienta no lanza subagentes**, el orquestador hace las dos cosas, con los tests primero, y la entrega avisa que no hubo verificación independiente.

## Cómo trabaja `/hd`

```
pedido
  1. preguntas ............ orquestador: siempre, con lo que asumió (hasta 10 por pedido, en rondas; siguen en el paso 2)
  2. contexto y brief ..... orquestador: código, memoria, suite, rama, registro, brief  [+ prototipo si lo pediste]
  3. implementación ....... código (orquestador o dev) ∥ test (escribe desde el brief, sin mirar el código)
                            [bug: primero el test que reproduce, en rojo; después el fix]
  4. tests y control ...... test completa la cobertura y revisa el diff → revisión del orquestador → tests afectados → commit
                            → mutaciones → las que sobreviven: un test más, una ronda
  5. entrega .............. capturas (si cambió el frontend) → memoria y registro → push → entrega
  6. cierre ............... PR a tu rama → vigilante → en verde: merge, borrar la rama → sale lo que esperaba en la cola
```

| Paso | Qué hace |
|---|---|
| **1. Preguntas** | Propone el **tamaño** (trivial, normal o riesgo alto). **Siempre pregunta, también si el pedido parece claro** (en los triviales muestra lo asumido y sigue sin esperar): lo que entendió, lo que está asumiendo y lo que solo vos sabés o decidís: el porqué, el resultado buscado, la lógica de negocio, los casos borde. **Hasta 10 por pedido**, en rondas cortas, y también en el camino si al investigar aparece una duda. Si el pedido toca frontend, pregunta si querés un prototipo antes. Si faltan el runner o la CI, pregunta cuál usar. |
| **2. Contexto y brief** | Crea la rama del pedido (`feat/…`, `fix/…`) desde tu rama. Lee el código, las convenciones, git y la memoria; toma el baseline de los tests afectados y de la CI de la base; abre el registro y escribe los briefs. **Si no hay runner o CI, primero corre `hd-suite-test` en modo infraestructura.** Si pediste prototipo, un subagente lo arma y no se implementa hasta que lo apruebes. |
| **3. Implementación** | El orquestador (o un `dev`, si es extenso o hay varios pedidos) implementa y un `test` escribe los tests a la vez, desde el comportamiento esperado del brief. Si es un bug, el orquestador encuentra la causa raíz (`debug.md`, dentro de `hd`) y el test que lo reproduce tiene que fallar antes de escribir el fix. |
| **4. Tests y control** | El test corre, completa la cobertura y revisa el diff. El orquestador lo revisa contra el brief (alcance, tests que pasan siempre, esperados copiados del código) y corre los tests afectados: verde, 90% de las líneas del diff y nada por encima de 5 s. Commit con código y tests juntos. En riesgo alto, antes del commit lo mira también un `revisor` nuevo. Después, hasta 5 **mutaciones de control**, que elige el orquestador y aplica un script (`mutar.py`): si alguna sobrevive, el test escribe el que la mata. |
| **5. Entrega** | Si cambió el frontend, **capturas** de las vistas tocadas en tres anchos, cuando se puede. Commitea registro y memoria, pushea la rama y te dice "probalo", "está listo" o "no está listo". |
| **6. Cierre** | Abre el PR del pedido a la rama donde estabas y lo vigila en segundo plano. La CI corre la suite completa y mientras tanto podés seguir pidiendo. Con **ese PR en verde**, mergea, actualiza tu rama y borra la del pedido, sin esperar a los demás. Si es de **riesgo alto**, te muestra los puntos calientes del diff y espera tu OK. Si hay un rojo, lo corrige o te avisa. **A `main`, nunca sin que lo autorices.** |

| Quién | Qué hace |
|---|---|
| **Orquestador** (tu sesión) | Pregunta, investiga, anota, arma briefs, despacha, revisa, corre tests y mutaciones, commitea, saca capturas, entrega. Escribe el código de los pedidos normales y sueltos. Tests, nunca. |
| `dev-<slug>` | Implementa el brief, si el pedido es extenso o hay varios |
| `test-<slug>` | Escribe los tests desde el brief; después completa la cobertura y revisa el diff |
| `revisor-<slug>` | Solo en riesgo alto: revisa el diff y los tests sin haber escrito ninguno |
| `proto-<slug>` | El prototipo, solo si lo pediste |
| `research-<slug>` | Opcional, si el área es grande |

**Los modelos los elegís vos**, una vez por proyecto: qué modelo y con qué esfuerzo para implementación, tests y lo mecánico. El orquestador te ofrece los del harness (en Claude Code ya los conoce; en otro, los consulta) y, si en `.claude/`, `CLAUDE.md` o `AGENTS.md` hay skills o scripts para delegar en otros proveedores (Ollama, DeepSeek, MiniMax…), también esos: suelen ser más baratos y ahorran el límite de uso de Claude. La respuesta queda en la memoria y no se vuelve a preguntar. Si el proyecto ya tiene una regla de delegación explícita para las `hd-*`, vale como tu decisión.

- **Los pedidos independientes corren en paralelo**, hasta 3 a la vez, cada uno en su rama y su worktree: si no dependen entre sí, no tocan los mismos módulos y no crean migraciones los dos.
- **Los que dependen de otro esperan en la cola** hasta que ese otro se mergee. Ante la duda, también esperan. El orden de llegada no frena: el quinto puede salir antes que el cuarto.
- **El tamaño ajusta el proceso.** Trivial (rename, texto, config, sin lógica nueva): sin brief, subagentes ni mutaciones, y no frena a esperar respuesta. Normal: el flujo completo. Riesgo alto (auth, pagos, permisos, migraciones destructivas, datos masivos): el flujo completo, un revisor aparte y el merge espera tu OK.
- **La guardia hace cumplir las reglas de git.** Hooks de git (y, en Claude Code, un hook de herramientas) frenan al agente si intenta pushear a `main`, forzar un push, reescribir historia o saltear los hooks. Sin la guardia en OK, `/hd` no arranca.
- **Nada bloquea, salvo la falta de tests.** Entra cualquier cambio: un rename, un bug, una migración, una dependencia, una feature o un rediseño. Si es grande, riesgoso o mezcla objetivos, se registra el riesgo y se sigue. Si conviene partirlo, se te propone una vez.
- **Seguridad de ejecución.** No se aplican migraciones ni comandos contra producción sin tu autorización, y no se reescribe la historia de git.
- **Comentarios, solo de *por qué*.** Lo nuevo no lleva comentarios que digan *qué* hace; sí los de *por qué* (un workaround, una restricción externa). Los que ya existen no se tocan.
- **Honestidad en la entrega.** No dice que compila, que pasa el lint ni que "pasa la suite" si no lo corrió: en local corrieron los tests afectados, y la suite completa es lo que diga la CI. Las capturas muestran cómo se ve, no prueban el comportamiento.

### El registro

Cada pedido deja su registro: qué se pidió y en qué palabras, por qué, las preguntas, el alcance, el riesgo, los agentes, la revisión, los tests, las mutaciones y el resultado. El chat se pierde; el registro queda.

### El avance

Mientras un pedido está en curso, el orquestador anota en `.git/hd-avance/` en qué paso está, qué agentes corren y qué sigue (`avance.py`). Si la conversación se compacta o la retomás otro día, en Claude Code un hook se lo muestra solo y le pide releer la skill; en otro harness, lo mira al empezar. También mide cuánto llevó cada paso. Se borra al mergear.

### Métricas

Cada registro lleva una línea de **Métricas** (duración, tamaño, quién escribió el código, preguntas, correcciones, mutaciones, CI en rojo y commits). `hdm.py stats` resume los últimos pedidos: mediana de duración por tamaño, orquestador contra dev, preguntas por pedido, mutaciones sobrevivientes y **posibles escapes** (commits `fix` o `revert` en los 14 días siguientes sobre los mismos archivos). Sirve para saber si un cambio al framework mejora algo, en vez de adivinarlo.

### La memoria: Hiper-Driven-Memory

La memoria persistente del proyecto, en archivos JSONL de texto. La escribe solo el orquestador, **el mismo turno en que pasa cada cosa**.

- **Una por proyecto**, en `.hd/memoria.jsonl` y `.hd/documentos.jsonl`. No hay una memoria común, así que el trabajo y lo personal no se mezclan. Se versiona con el repo: la tiene cualquiera que lo clone, y se revisa en los PR como cualquier diff.
- **Sin conflictos entre ramas**: cada cambio agrega líneas (`merge=union`), así que dos pedidos en paralelo que anotan a la vez se mergean solos.
- **Lo vencido sale cuando querés**: dar de baja una entrada agrega una línea y deja de aparecer; `hdm.py compactar` la saca del archivo (queda en el historial de git).
- **Guarda solo lo que importa**: tus decisiones, las reglas de negocio, los hechos verificados en el código, qué se cambió y el registro de cada pedido. Ni conversaciones ni comandos.
- **Lee poco**: en cada conversación, las entradas fijas (8 KB como mucho). El resto se busca y vuelven las pocas que tienen que ver.
- **Lo vencido no confunde**: una decisión nueva reemplaza a la anterior, que deja de aparecer.
- **Sin servidor ni dependencias**: un script de Python con la biblioteca estándar.

**Se crea con `/hd-init-memory`**, una vez por proyecto y solo a mano. Lee los `.md` de memoria, registros, briefs y reportes, los pasa a la memoria, verifica que no falte nada y, **con tu OK**, los borra. Quedan enteros en un archivo histórico aparte.

Si el proyecto tenía la memoria vieja en SQLite, `/hd` lo detecta y te propone pasarla a JSONL con `hdm.py migrar`. No migra si hay pedidos sin cerrar o ramas sin mergear que anotaron en la base vieja: te dice cuáles, porque esas notas se perderían. Si no tiene memoria, `/hd` no la crea: sigue con los `.md` de `.hd/` y te recomienda correr `/hd-init-memory`.

## La suite de tests: `hd-suite-test`

**La premisa**: una suite sirve si avisa cuando se rompe algo que le importa al negocio, no por la cantidad de tests ni por el porcentaje. El código dice qué hace la app, no qué debería hacer: el resultado esperado de cada test sale de una fuente (vos, la documentación, un contrato, un commit que arregló algo). Una rama rara es una pista: suele ser la cicatriz de un bug, pero se investiga o se pregunta antes de darla por regla.

Tiene dos modos:

- **Infraestructura**, el de `/hd`: cuando al repo le falta el runner, la medición de cobertura o la CI, `/hd` monta solo eso antes del cambio y deja el comando de tests afectados. No escribe la suite: cada cambio escribe sus tests.
- **Completo**, solo a mano: crea o completa la suite de un repo, o de varios repos conectados.

Cómo trabaja el completo:

1. **Elegís** el runner, la CI y los modelos, con una recomendación.
2. **Los mapeadores** listan las reglas de la app con su prioridad y su fuente, y los bugs viejos según git, que pasan a ser tests de regresión.
3. **Ves el mapa antes de gastar en escribir**: elegís el alcance (todo el repo o solo el núcleo: dinero, permisos, datos y estados) y contestás hasta 10 dudas sobre reglas que el código no explica.
4. **Los escritores** cubren cada regla, por área y en paralelo.
5. **El control** corre la suite, mide la cobertura y rompe a propósito reglas del núcleo para verificar que algún test falle. Lo que falta se corrige en una sola ronda.

- **90% de líneas y ramas** en cada módulo de núcleo y, si el alcance es todo el repo, también en el total. **Ningún test pasa de 5 segundos** (objetivo: 3).
- **No toca código de producción.** Lo que parece un bug te llega como hallazgo.
- **La suite completa corre en la CI**, solo en los PR: de cada rama de trabajo a tu rama y de tu rama a producción. Nunca en cada push. El modo completo es el único que la corre en local, porque la está creando. Recomendada: **GitHub Actions** (gratis en repos públicos y con minutos incluidos en privados); también sirven GitLab CI, Bitbucket Pipelines, CircleCI o Buildkite.

## Ramas, PR y `main`

Cada pedido va en **su propia rama**, con un nombre que dice de qué trata (`feat/exportar-facturas`), creada desde donde estás parado: `dev`, `testing` o la que sea (la rama base). Se borra al mergearse.

| Pregunta | Respuesta |
|---|---|
| **Quién crea la rama** | `/hd`, o `hd-suite-test` invocada a mano. Si quedó una de antes con trabajo sin integrar, te pregunta qué hacer. |
| **Qué se pushea** | Solo las ramas de los pedidos. **Nunca** directo a la rama base, y **nunca `--force`.** |
| **Cómo se integra** | Con un PR por pedido a la rama base, que se mergea solo cuando sus checks están en verde (y con tu OK, si es de riesgo alto). Los merges van de a uno: los PR que siguen abiertos se actualizan y vuelven a pasar la CI. |
| **`main` o `master`** | **Ni PR, ni merge, ni push sin que lo autorices en esa conversación.** Ningún documento ni autorización anterior alcanza. |
| **Paso a producción** | Solo si lo pedís: PR de tu rama a `main`, vigilante y merge en verde. Mientras esa CI corre no se cambia nada y los pedidos nuevos se apilan, salvo que pidas no esperar. |
| **Sin CI** | El PR queda abierto y decidís vos. |
| **Sin remote** | No hay PR: el cambio queda en su rama local. |

## Estructura del repo

```
hiper-driven/
├── README.md
├── LICENSE
├── tests/                      # tests del propio framework (unittest)
└── skills/                     # cada skill es autocontenida: copiás la carpeta y listo
    ├── hd/                     # El flujo
    │   ├── SKILL.md            # el núcleo: se carga en cada /hd
    │   ├── memoria.md          # cómo se usa la memoria
    │   ├── extenso.md          # partir un pedido grande, backend o frontend
    │   ├── paralelo.md         # varios pedidos a la vez y la cola
    │   ├── verificacion.md     # tests, revisión y mutaciones; qué corre en local
    │   ├── cierre.md           # qué hacer con lo que devuelve la CI
    │   ├── debug.md            # bugs: causa raíz y test de regresión antes que el fix
    │   ├── frontend.md         # prototipo y capturas
    │   ├── modelos.md          # qué modelo usa cada rol
    │   ├── produccion.md       # paso de la rama base a producción
    │   ├── memoria-md.md       # la memoria en .md, para proyectos sin base
    │   ├── reference.md        # atajos habituales y por qué no valen
    │   └── templates/          # briefs, registro, entrega, memoria (hdm.py), avance (avance.py), mutaciones (mutar.py), capturas (inspeccion-visual.mjs), PR (pr.sh), guardia/
    ├── hd-init-memory/         # Crea la Hiper-Driven-Memory del proyecto, a mano
    │   ├── SKILL.md
    │   └── templates/          # importador de los .md (importar.py)
    └── hd-suite-test/          # Los tests automáticos del repo
        ├── SKILL.md            # premisa, modo infraestructura (lo usa hd), tests afectados y CI
        ├── completo.md         # modo completo, a mano
        ├── reglas.md           # reglas de los tests, para los agentes del modo completo
        ├── reference.md        # atajos habituales y por qué no valen
        └── templates/          # workflow de GitHub Actions (hd-tests.yml)
```

## Instalación

Las skills usan el formato portable `SKILL.md` (frontmatter YAML + markdown), compatible con la mayoría de agentes:

- **Claude Code / agentes con skills nativas**: copiá cada carpeta de `skills/` a tu directorio de skills (p. ej. `~/.claude/skills/`).
- **DeepSeek Harness**: copiá las carpetas a tu directorio de skills y cargalas con la herramienta `skill`.
- **Cualquier otro agente**: el contenido es markdown puro; referenciarlo o pegarlo al inicio del trabajo funciona igual.

**La guardia (obligatoria)**: la primera vez que corre `/hd` en un repo, instala los hooks de git con `python <skills>/hd/templates/guardia/guardia.py instalar` (quedan en `.git/`, no se versionan, y un hook que ya existía se sigue corriendo como `<hook>.local`). Los hooks solo actúan con `HD_AGENTE=1` en el entorno del agente: vos, usando git a mano, no te enterás.

- **Claude Code**: `guardia.py claude` deja `HD_AGENTE=1`, el hook PreToolUse y el aviso de avance (SessionStart) en `.claude/settings.local.json`; reiniciá la sesión.
- **Otro harness**: arrancá el agente con `HD_AGENTE=1` en el entorno.
- **Con husky u otro gestor que usa `core.hooksPath` versionado**, el instalador no pisa nada. En cada hook (`pre-push`, `pre-rebase`, `reference-transaction`) sumá al principio, para `pre-push` y `reference-transaction`: `entrada=$(cat); if [ "$HD_AGENTE" = 1 ]; then printf '%s\n' "$entrada" | sh "$(git rev-parse --git-common-dir)/hd-guardia/<hook>" "$@" || exit 1; fi` (y usá `$entrada` en lugar de la entrada estándar en el resto del hook); para `pre-rebase`: `[ "$HD_AGENTE" = 1 ] && { sh "$(git rev-parse --git-common-dir)/hd-guardia/pre-rebase" || exit 1; }`. La lógica la copia `guardia.py instalar`.

**Si tenías instalada una versión anterior**, borrá de tu directorio de skills `hd-discovery`, `hd-spec`, `hd-implement`, `hd-review`, `hd-close`, `hd-logic-comprehension`, `hd-fast-implement` (que ahora es `hd`) y `hd-debug` (que ahora está dentro de `hd`).

## Tests del framework

`python -m unittest discover tests` (solo la biblioteca estándar, más git y bash). Cubren la memoria (`hdm.py`, incluido el merge entre ramas y la migración desde SQLite), el importador, la guardia, el hook de Claude Code, el avance (`avance.py`), el script de mutaciones (`mutar.py`) y las puertas de `pr.sh`. La CI los corre en cada PR.

## Contribuir

HD nace de la práctica diaria; si lo iterás y mejorás, los PRs son bienvenidos. Las skills están escritas en español a propósito (es el idioma de trabajo de su autor); una traducción al inglés es una contribución válida.

## Licencia

[MIT](LICENSE).
