---
name: hd-review
description: "Fase 4 del framework Hiper-driven (HD), autónoma. Con todas las olas cerradas, despacha en una sola tanda, avisando el costo en tokens, tres lecturas independientes del trabajo: por ola, un revisor de código y un revisor de tests que juzga si los tests protegen el comportamiento o solo dan verde y propone mutaciones de control; y un auditor adversarial que levanta el proyecto en local e intenta romper lo construido como lo haría un usuario descuidado o malintencionado (entradas imposibles, archivos que no se piden, permisos salteados, carreras, ráfagas de miles de requests). Mientras tanto, el orquestador aplica las mutaciones: si los tests del área siguen verdes con el código roto, el test no sirve. Los rojos de la CI, que corre la suite completa en la nube, entran como hallazgos. Una sola corrección —un fixer de código y un escritor de tests en paralelo—, gate con los tests afectados, cobertura, tiempos y la CI en verde (la suite completa nunca corre en local), y una confirmación: las mutaciones que sobrevivieron ahora mueren y los ataques que rompían ahora no rompen. Si sale bien, hd-close se invoca solo. No hay auditoría visual ni prueba del humano."
---

# HD — Fase 4: Revisión

Sos el **orquestador**. Esta fase es la que hace que el trabajo de un LLM sea **confiable**: tres lecturas independientes del mismo trabajo, en una sola tanda.

- **El código**: ¿hace lo que dice el plan, sin agujeros?
- **Los tests**: ¿protegen ese comportamiento o solo están para dar verde?
- **El sistema vivo**: ¿qué pasa cuando alguien hace lo que el código no esperaba?

No arranca hasta que **TODAS las olas están cerradas** en `hd-implement`.

```
olas cerradas
   │
   ├─ Paso 1 · una sola tanda, en paralelo:
   │     ├─ revisor-ola-<N> ........ código de la ola ──→ hallazgos
   │     ├─ revisor-tests-ola-<N> .. tests de la ola ──→ hallazgos + mutaciones propuestas
   │     └─ auditor-adversarial .... el sistema vivo ──→ ataques que rompen
   │
   ├─ Paso 2 · orquestador: mutaciones de control ──→ mutaciones que sobreviven
   │
   ├─ Paso 3 · consolidación ──→ una lista única
   │
   ├─ Paso 4 · una corrección: fixer-review (código) ∥ test-review (tests) → commit → gate
   │
   ├─ Paso 5 · confirmación: mutaciones sobrevivientes + scripts de ataque, una vez
   │
   └─ Paso 6 · hd-close automático
```

**Por qué en una sola tanda:** las tres lecturas miran el mismo árbol y no dependen entre sí. Los revisores leen el diff; el auditor ataca el proyecto levantado; las mutaciones corren en un worktree aparte. Juntarlas permite **una sola corrección** con todos los hallazgos, y la confirmación del Paso 5 es la que prueba el árbol corregido.

**No hay humano en esta fase.** Aparece cuando el trabajo está cerrado o si hay un freno real. El aviso de tokens del Paso 1 es un aviso, no una pregunta.

## Subagentes

| Subagente | Qué hace | Qué no hace |
|---|---|---|
| **Orquestador** | Levanta el proyecto, despacha, aplica las mutaciones, consolida, commitea, corre el gate | **No escribe código de producción ni tests** |
| **Revisor de código** (`revisor-ola-<N>`) | Lee el diff de código de su ola y escribe hallazgos | No corrige, no ejecuta |
| **Revisor de tests** (`revisor-tests-ola-<N>`) | Juzga los tests de su ola contra el plan y el código, y propone mutaciones de control | No corrige, no ejecuta |
| **Auditor adversarial** (`auditor-adversarial`, o hasta 3 por superficie) | Ataca el sistema levantado en local, con scripts, y reporta lo que rompe | No edita el producto, no sale de local, no commitea |
| **Fixer** (`fixer-review`) | Corrige los hallazgos de código, uno por uno | No toca tests, no ejecuta, no commitea |
| **Escritor de tests** (`test-review`) | Corrige los hallazgos de tests, mata las mutaciones que sobrevivieron y escribe un test de regresión por cada hallazgo real | No toca producción; corre solo sus archivos de test |

**Independencia:** ningún revisor ni auditor participó de las olas, y el que corrige no revisa. El fixer y el escritor trabajan a la vez porque tocan archivos disjuntos: producción por un lado y tests por el otro.

## Catálogo de modelos: la revisión va con el mejor

1. **Leé la estrategia de `.hd/memory.md`**: el modelo por tipo de tarea y los permisos premium se aprobaron en discovery (o con la pregunta única de `hd-implement`). No se vuelve a preguntar.
2. **Consultá el catálogo** con `list_subagent_models` si el harness lo permite, para confirmar que los modelos siguen disponibles y elegir el esfuerzo de razonamiento. Si no está disponible, usá el default y anotalo en el ledger. **El catálogo no publica precios**: si hace falta uno, se busca en internet (páginas oficiales); un precio no verificable se trata como desconocido.
3. **Asigná**: los revisores y el auditor adversarial van con el de **mayor calidad disponible**; el fixer y el escritor de tests, con la mejor relación calidad/precio.
4. **Premium (más de 5 USD/M en cualquier precio publicado)**: solo con permiso ya registrado en la memoria. **Esta fase no pregunta.** Sin permiso, se usa el mejor dentro del presupuesto y se anota el ruling.
5. **Dispatch explícito**: pasá `provider`, `model` y `reasoning_effort` en cada `subagent` y anotá en el ledger qué modelo llevó cada uno.

## La severidad

Significa lo mismo para revisores, auditor y mutaciones:

- **alta**: el flujo no se completa; se pierden, se filtran o se duplican datos; un permiso deja hacer lo que no corresponde; el sistema se cae o deja de responder; toca dinero o seguridad; **o un test de una regla de núcleo no detecta que la regla se rompió**.
- **media**: el flujo se completa pero el resultado es incorrecto; falta una validación que deja pasar datos malos; un error devuelve un 500 en vez de un 4xx con mensaje; un test débil en una regla que no es de núcleo.
- **baja**: cosmético, texto, orden, nombre de test poco claro.

La fija quien reporta. La consolidación puede **subirla**, nunca bajarla: bajarla es descartar un hallazgo, y eso solo con `Ruling:` en el ledger y mención en el cierre. La duda se resuelve **hacia arriba**. Un `alta` **no se parkea nunca**: se corrige o se frena el trabajo.

## Reglas duras

1. **Una sola tanda.** Revisores de código, revisores de tests y auditor adversarial se despachan en el mismo mensaje, hasta el máximo de agentes simultáneos del harness. No se parte en tandas por comodidad.
2. **El costo en tokens se avisa.** Antes de despachar, una línea al humano con cuántos agentes se lanzan y por qué; no se espera respuesta.
3. **Los revisores escriben solo hallazgos.** `archivo:línea`, severidad, por qué y cómo verificarlo. Nada de prosa ni arreglos.
4. **Un test que no detecta que el código se rompió no protege nada.** La mutación sobreviviente es la prueba, y es un hallazgo aunque la cobertura diga 100%.
5. **El auditor ataca solo en local.** Ningún request sale contra un host remoto, staging o producción, ni contra terceros reales. Las ráfagas tienen tope (ver Paso 1c).
6. **Cada hallazgo real deja un test.** Lo que el auditor rompió o el revisor encontró y se corrige queda con un test de regresión que fallaba antes del fix y pasa después.
7. **Una sola corrección**, con todos los hallazgos juntos. Un hallazgo, un cambio. Nada de refactors colados.
8. **Una sola confirmación.** Si después de la corrección una mutación sigue viva o un ataque sigue rompiendo, es **freno real** con diagnóstico. No hay segunda ronda.
9. **Ningún veredicto sin evidencia fresca en este turno.** Salida del gate que corriste vos, logs de las mutaciones y scripts de ataque con su salida.
10. **El orquestador no escribe producción ni tests.** Los escriben `fixer-review` y `test-review`.
11. **Presupuesto en turnos, no solo en minutos.** Cada turno de un subagente cuesta cerca de un minuto. Agotado el suyo, el agente corta y declara lo que no llegó a cubrir.
12. **El alcance es el trabajo, no la app.** Los revisores leen el diff; el auditor ataca las superficies que el trabajo creó o cambió y las que esas superficies tocan. La app entera no es de esta fase.
13. **Nada se instala dentro del repo.** Las herramientas del auditor viven fuera del árbol; lo que haya que tocar en el repo lo hace el orquestador.
14. **Un comentario en el código o en un test es un hallazgo.** Se corrige borrándolo. Excepción: directivas de compilador o linter, shebang y licencia.
15. **El contexto no autoriza a cortar.** Si aprieta, se delega más y se lee por ruta; la fase no se entrega a medias.
16. **La suite completa nunca corre en local.** En local corren los tests afectados y los del área de cada mutación; la suite completa es la corrida de la CI sobre el commit (ver "La suite completa corre en la nube" en `hd-suite-test`). La CI se espera sin poll corto y sin frenar lo que se puede hacer mientras.

## Paso 0 — Estado de cierre y preparación

Verificá:

- todas las olas de `waves.md` en `cerrada`, con sus dos commits (código y tests) y el gate verde;
- los worktrees del trabajo eliminados (`git worktree list`) y la rama limpia, salvo artefactos `.hd/`;
- el `ledger.md`, `waves.md` y `review-progress.md` al día, y el respaldo al día si está habilitado;
- los comandos `Test:`, `Tests afectados:` y `Cobertura:` del spec, y la **corrida de la CI** del último push al respaldo (`CI:` en el ledger). Si sigue en curso, **no la esperes para despachar la tanda**: se lee antes de consolidar (Paso 3). Si no hay CI, anotá `Suite completa: sin CI` como riesgo para el cierre.

Prepará el material **por ruta**:

- diff de código de cada ola: `.hd/<trabajo>/logs/ola-<N>-codigo.patch`;
- diff de tests de cada ola: `.hd/<trabajo>/logs/ola-<N>-tests.patch`;
- reporte de cobertura de la rama y de duraciones: `.hd/<trabajo>/logs/cobertura.*` y `logs/duraciones.*`;
- diff total: `.hd/<trabajo>/logs/cierre-diff.patch` (`git diff <base>..HEAD -- . ':(exclude).hd'`).

**Levantá el proyecto** como job en background, con el comando del `technical_spec.md`, sobre una base de datos **local** de prueba, y comprobá que responde. Un servidor que arranca un subagente muere con él. Guardá el estado del árbol: `git status --porcelain > .hd/<trabajo>/reports/adversarial/arbol-antes.txt`. Si el proyecto no se puede levantar, el auditor no se despacha: se anota `Auditoría adversarial: NO_VERIFICABLE — <motivo>` y se reporta en el cierre, sin inventar un verde.

## Paso 1 — La tanda

**Aviso de tokens, antes de despachar**, en una línea y sin esperar respuesta:

> "Lanzo <N> agentes en paralelo: un revisor de código y uno de tests por cada una de las <M> olas, más <K> auditor(es) adversarial(es) sobre el proyecto levantado. Consume más tokens que revisar por partes; si preferís tandas, decilo ahora."

Anotá en el ledger: `Revisión: <N> agentes en una tanda (<modelos>)`.

### 1a — `revisor-ola-<N>`: el código

Recibe por ruta: el diff de código de su ola, el tablero de la ola (`reports/ola-<N>-tablero.md`), `spec.md`, `technical_spec.md`, los planes de la ola, el prototipo, las convenciones y la memoria.

Busca, contra el spec y el plan:

1. **Seguridad**: inyecciones, secretos, validaciones faltantes, auth esquivable, IDs ajenos accesibles.
2. **Bugs lógicos**: bordes, flujos incompletos, errores silenciados.
3. **Trampas del lenguaje y librerías**: concurrencia, recursos sin cerrar, errores típicos del stack.
4. **Desviaciones**: todo lo implementado se traza al spec y a un plan, y todo lo prometido está implementado.
5. **Comportamiento esperado**: entradas, salidas, casos borde y errores del plan.
6. **Prototipo**: si hay UI, flujos, estados y componentes aprobados.
7. **Estándares**: convenciones, manejo de errores, duplicación, complejidad, dependencias sin justificar, restos de debug y **comentarios** (hallazgo: se borran).
8. **Footprints**: archivos fuera del plan sin entrada en el tablero.

### 1b — `revisor-tests-ola-<N>`: los tests

Recibe por ruta: el diff de tests **y** el diff de código de su ola, los planes de la ola (sobre todo el **Comportamiento esperado**), el reporte de cobertura y el de duraciones.

La pregunta que responde: **si mañana alguien rompe esta regla, ¿algún test se pone rojo?** Busca:

1. **Reglas sin test**: cada rama, caso borde y error del comportamiento esperado, y cada `if`, `case`, guard o `catch` nuevo del diff, tiene un test que lo recorre **y verifica su resultado**. Lo que no lo tiene es hallazgo, con la regla y el `archivo:línea`.
2. **Tests que dan verde igual**: sin assert o con un assert que no depende del código (`expect(true)`, igualdad consigo mismo), asserts sobre el mock que el propio test configuró, mock de la unidad bajo prueba, snapshot como único assert, `try/catch` que se traga el fallo, promesas sin `await`, `skip` u `only` olvidados, esperados copiados de lo que el código devuelve en vez del plan.
3. **Cobertura engañosa**: líneas que el reporte da por cubiertas sin que ningún assert dependa de ellas, y ramas sin cubrir en los archivos del diff.
4. **Velocidad y estabilidad**: tests de más de 3 s (más de 5 s es alta), `sleep` o reloj real, red real, dependencia del orden, estado compartido, un test que recorre muchos casos en un loop en vez de parametrizarlos.
5. **Nombres**: el nombre dice la regla que protege.

Además, propone **entre 3 y 5 mutaciones de control** por ola, sobre las reglas de mayor riesgo: un cambio mínimo y concreto en el código de producción que **debería** poner rojo algún test (invertir una condición, cambiar `<` por `<=`, borrar un early return, cambiar una constante, saltear una validación, devolver vacío). Cada mutación lleva el archivo, la línea, el cambio exacto (antes y después) y qué test debería detectarla.

### 1c — `auditor-adversarial`: intentar romperlo

Recibe por ruta: la URL y el puerto del proyecto levantado, cómo crear usuarios de prueba (o los ya sembrados), `spec.md`, `technical_spec.md`, la lista de superficies del trabajo (endpoints, formularios, uploads, jobs, webhooks) y la memoria.

**Cuántos**: uno por defecto. Si el trabajo expone superficies muy distintas, hasta 3 (`auditor-adversarial-<superficie>`: por ejemplo API, archivos y auth), todos en la misma tanda y sin compartir estado.

Prueba lo que un usuario normal no haría y lo que uno malintencionado sí:

1. **Entradas imposibles**: tipos equivocados, campos de más y de menos, nulos, vacíos, strings gigantes, números negativos, cero, enormes o con decimales donde van enteros, fechas imposibles, unicode, emojis, caracteres de control, JSON malformado, `Content-Type` mentiroso.
2. **Archivos que no se piden**: otra extensión, extensión que miente sobre el contenido, archivo vacío, archivo por encima del límite, nombre con `../`, nombre con caracteres raros, muchos archivos a la vez, el mismo archivo dos veces.
3. **Inyección**: SQL, NoSQL, comandos, plantillas, XSS almacenado y reflejado, cabeceras, path traversal, SSRF en todo campo que termine en una URL.
4. **Auth y permisos**: sin token, token vencido o alterado, el recurso de otro usuario cambiando el ID (IDOR), un rol sin permiso, saltear un paso del flujo, repetir un paso que debía ser único.
5. **Carreras y repeticiones**: doble envío, el mismo pedido en paralelo, reintentos, pasos fuera de orden, cancelar a mitad de camino.
6. **Abuso de volumen**: una ráfaga contra los endpoints del trabajo para ver si hay límite de tasa (`429`), si el servidor sigue respondiendo, si se degradan los demás endpoints y si se generan datos basura. **Con tope**: como máximo 2000 requests por ráfaga, 50 concurrentes y 60 segundos, **siempre contra local**. Lo que se buscaba se ve con eso; más es atacar la máquina, no la app.
7. **Errores que filtran**: stack traces, consultas SQL, rutas internas o secretos en la respuesta; 500 donde corresponde un 4xx.

Reglas del auditor:

- **Un script por superficie** (`.sh` con `curl`, o un script de Node o Python), que hace todo el recorrido en una pasada y vuelca un log. Nada de un request por turno: cada turno cuesta cerca de un minuto. El script se guarda: es la evidencia y es lo que corre la confirmación.
- **Presupuesto**: 10 minutos o 10 turnos por auditor. Agotado, corta y declara lo que no probó.
- **Solo local y datos de prueba.** No toca código de producción, no instala nada dentro del repo, no commitea. Los terceros (pagos, mail, storage, IA) solo en sandbox o mockeados; si no se puede saber, no se tocan.
- **Lo que el sistema maneja bien también se anota** (rechazó con 4xx y mensaje claro): es la evidencia de que se probó.

Formato (`.hd/<trabajo>/reports/adversarial/<superficie>.md`):

```md
# Auditoría adversarial — <superficie>
Veredicto: RESISTE | SE_ROMPE | NO_VERIFICABLE
- [alta|media|baja] <ataque> — request o pasos exactos — esperado — obtenido — evidencia (log/ruta)

## Resistió
- <ataque> — <cómo respondió>

## No probado
- <ataque>: <motivo>
```

Evidencia: `.hd/<trabajo>/reports/adversarial/<superficie>/ataque.<ext>` y su log.

**Formato de los revisores** (`reports/revision-ola-<N>.md` y `reports/revision-tests-ola-<N>.md`):

```md
# Revisión <código|tests> ola <N>
Veredicto: SIN_HALLAZGOS | CON_HALLAZGOS
1. [alta|media|baja] <hallazgo> — archivo:línea — <por qué> — <cómo verificarlo>

## Mutaciones propuestas   (solo el revisor de tests)
M1. archivo:línea — antes: `<...>` — después: `<...>` — debería detectarla: <test>
```

## Paso 2 — Mutaciones de control (orquestador)

Mientras corre la tanda, apenas llega cada reporte de tests:

1. Creá un worktree de mutaciones desde el HEAD de la rama: `.git/hd-wt/<trabajo>/mutaciones`. **Nunca se muta el árbol de la rama**: el proyecto que ataca el auditor corre ahí.
2. Por cada mutación: aplicala, corré **los tests del área afectada** (no la suite entera), anotá el resultado y revertila con `git -C <wt> checkout -- <archivo>`.
3. **Muere** si algún test se pone rojo: bien. **Sobrevive** si todo sigue verde: hallazgo con la severidad de la regla (alta si es de núcleo). Una mutación que no compila no cuenta: se anota como inválida.
4. Resultado en `.hd/<trabajo>/reports/mutaciones.md`: mutación, test esperado, muere o sobrevive, log.
5. Borrá el worktree de mutaciones al terminar.

Presupuesto: las mutaciones son baratas porque cada una corre solo los tests de su área, con el tope de 5 s por test. Si una corrida pasa de 2 minutos, el problema es la suite: anotalo como hallazgo.

## Paso 3 — Consolidar

Cuando terminan **todos**:

- **Leé la CI del HEAD del trabajo**: si todavía corre, esperala (`gh run watch <id> --exit-status`). Cada test rojo, triageado contra la base como dice `hd-suite-test`, es un hallazgo de código con origen `CI`, salvo los rojos del baseline con la misma firma. Bajá también el reporte de cobertura global: si bajó respecto de la CI de la base, es un hallazgo de tests.
- Leé los reportes (no los pegues en el chat) y consolidá una lista única, deduplicada y ordenada por severidad, con el origen de cada hallazgo (código, tests, mutación, ataque o CI).
- **Verificá el árbol**: `git status --porcelain` contra `reports/adversarial/arbol-antes.txt`. Una diferencia **fuera de `.hd/`** es residuo del auditor: se revierte, se anota y se corrige en su origen.
- Un ataque o un hallazgo sin pasos reproducibles no se manda a corregir: se devuelve **una vez** a quien lo reportó.
- Volcá todo a `review-progress.md` (template en `templates/review-progress-template.md`).
- **Commiteá la evidencia** antes de corregir: `hd(<trabajo>): revisión — reportes, mutaciones y ataques`. Scripts, logs y reportes; nada de video.

**Sin hallazgos → Paso 6.** Con hallazgos → Paso 4.

## Paso 4 — Una corrección

Dos agentes **a la vez**, en el mismo worktree (`.git/hd-wt/<trabajo>/review-fix`, desde el HEAD de la rama), con zonas disjuntas:

**`fixer-review`**: todos los hallazgos de **código** y todos los **ataques que rompieron**.

- por hallazgo: archivo, comportamiento esperado, qué falló, severidad y, si es un ataque, el request exacto y su log;
- `hd-debug` obligatorio: causa raíz primero, un cambio por hipótesis;
- un hallazgo, un cambio; si revela un problema más grande, se anota y no se expande;
- sin comentarios; no ejecuta scripts; no toca tests; no commitea. Reporta en `reports/fixer-review.md`.

**`test-review`**: todos los hallazgos de **tests**, las **mutaciones que sobrevivieron** y un **test de regresión por cada hallazgo de código y cada ataque** que se corrige.

- los esperados salen del plan y del spec, nunca de lo que el código devuelve;
- cada test de regresión reproduce el hallazgo o el ataque (el mismo input) y verifica la respuesta correcta;
- mismas reglas que `hd-suite-test`: un test por comportamiento, 3 s de objetivo y 5 s de tope, sin red real ni `sleep`, asserts que muerden y sin comentarios;
- corre **solo sus archivos de test**; los de regresión van a estar rojos hasta que el fix esté, y eso se espera;
- no toca producción; no commitea. Reporta en `reports/test-review.md`.

El orquestador:

1. Revisa con `git status` y `diff --stat` que cada hallazgo tenga su cambio y ninguno de más, y que cada uno se quedó en su zona.
2. Consolida con `cherry-pick -n` y hace dos commits: `hd(<trabajo>): corrección de revisión` (código) y `hd(<trabajo>): tests de la revisión`. Después respalda.
3. Corre **el gate en la rama**: build, lint, estándares, comentarios, **tests afectados en verde** (los del trabajo, los de regresión y los que cubren lo que tocó la corrección), **cobertura de 90% o más de líneas y ramas** sobre el código del trabajo **y ningún test por encima de 5 s**. Después **pushea al respaldo y espera la CI de ese commit: la suite completa tiene que salir verde**. Mientras la CI corre, avanzá con la confirmación (Paso 5); el veredicto verde exige las dos. Si algo sigue rojo, **freno real**: no hay segunda corrección.
4. Anota en el ledger y en `review-progress.md` qué hallazgo se corrigió con qué commit.

## Paso 5 — Confirmación (una sola vez)

Con el gate verde, sobre el árbol corregido:

- **Re-aplicá las mutaciones que sobrevivieron**, en un worktree de mutaciones nuevo: ahora tienen que morir.
- **Re-levantá el proyecto** y re-corré **enteros** los scripts de ataque de las superficies que rompieron, no solo los requests que fallaron: un fix puede abrir otro hueco en el mismo endpoint.
- Resultado en `reports/confirmacion.md` y commit: `hd(<trabajo>): confirmación de la revisión`.

- **Todo muere y todo resiste**: verde, al Paso 6.
- **Algo sobrevive o rompe**: **freno real** con diagnóstico al humano: qué se intentó y por qué no alcanzó. No hay segunda ronda.

El código corregido **no se re-revisa**: la confirmación y el gate son la evidencia.

## Paso 6 — Cierre y encadenado

1. Actualizá `review-progress.md`: bloque por ola (código y tests), mutaciones, auditoría adversarial, corrección, confirmación y veredicto global.
2. Actualizá el ledger: `Revisión: <N> agentes, <n> hallazgos (<código>/<tests>/<mutaciones>/<ataques>), corregidos <shas>`, `Mutaciones: <muertas>/<total>`, `Adversarial: RESISTE | SE_ROMPE corregido | NO_VERIFICABLE`, `Gate: build <r>, lint <r>, estándares <r>, afectados <r>, cobertura <n>%, test más lento <s>`, `CI: <link> — <verde | roja | sin CI> sobre <sha>`.
3. Bajá el proyecto levantado.
4. **Cargá la skill `hd-close` VOS MISMO** y ejecutá la fase 5. No esperes aprobación humana.

## Lo que no se hace en esta fase

- No hay auditoría visual: el comportamiento lo protegen los tests y la resistencia la prueba el auditor adversarial.
- No se mutan ni se atacan cosas fuera del trabajo.
- No se ataca nada que no sea local, ni se superan los topes de la ráfaga.
- No se corrige un hallazgo sin dejar su test de regresión.
- No se ajusta un esperado para que coincida con lo que el código hace.
- No se re-revisa el código después de la corrección: la confirmación es la evidencia.
- No se squashean los commits.
- No se descarta un hallazgo en silencio: si es falso positivo, se marca con motivo en el ledger.
- No se invoca `hd-fast-implement` desde acá.

## Racionalizaciones comunes (y su realidad)

| Excusa | Realidad |
|---|---|
| "La cobertura está en 95%, los tests están bien" | La cobertura dice qué líneas corrieron, no qué se verificó. La mutación que sobrevive es la prueba de que el test no protege. |
| "Con un revisor por ola que mire código y tests alcanza" | Son dos preguntas distintas. El revisor de tests se pregunta qué pasa si se rompe la regla, no si el código está bien. |
| "Las mutaciones son caras" | Cada una corre los tests de su área, con tope de 5 s por test: segundos. Lo caro es el bug que pasa con la suite en verde. |
| "Corro la suite completa en local después de la corrección, así no espero la CI" | Son 20 a 50 minutos con la máquina tomada, y la CI la corre igual. Mientras tanto se avanza con la confirmación. |
| "Ningún usuario va a subir un .exe en el campo de avatar" | El auditor no prueba al usuario promedio: prueba al descuidado y al malintencionado. |
| "La ráfaga de requests es un DoS" | Es contra tu propio proyecto en local, con tope. Lo que muestra es si hay límite de tasa y si el servidor aguanta. |
| "Le pego a staging que ya está levantado" | Solo local. Staging tiene datos, terceros y otros usuarios. |
| "El auditor encontró algo raro pero no lo puede reproducir" | Sin pasos reproducibles no se corrige: vuelve una vez al auditor. |
| "Lo corrijo y listo, el test es burocracia" | Lo que se rompió una vez se rompe de nuevo. El test de regresión es lo que evita la segunda vez. |
| "El test de regresión lo escribe el fixer, total sabe qué arregló" | El fixer toca producción y el escritor toca tests: trabajan a la vez y ninguno valida su propio trabajo. |
| "Ajusto el esperado del test para que pase" | El esperado sale del plan. Si el código no lo cumple, el que se corrige es el código. |
| "Una ronda más y converge" | Una corrección y una confirmación. Si no alcanza, el diagnóstico está mal o el problema es estructural: freno real. |
| "Me quedé sin contexto: entrego la mitad" | Se delega más y se lee por ruta. La fase no se entrega a medias. |
