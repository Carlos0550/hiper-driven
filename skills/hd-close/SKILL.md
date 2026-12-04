---
name: hd-close
description: "Fase 5 (final) del framework Hiper-driven (HD), automática y sin intervención humana. La ejecuta el orquestador cuando hd-review cerró en verde: revisores de código y de tests sin hallazgos abiertos, mutaciones de control muertas, auditoría adversarial resistida y suite completa en verde en la CI (la suite completa nunca corre en local). Elimina los worktrees y stashes del trabajo, borra por completo los restos de hd-e2e que hayan dejado trabajos anteriores (.hd/e2e/ entero, versionado e ignorado, y sus líneas de .gitignore) en un commit propio, verifica que el código quedó commiteado ola por ola, arma el resumen visual del cambio solo si el humano lo pidió en discovery —una web estática HTML/CSS/JS en .hd/<trabajo>/resumen-visual/ que explica el antes y el después, el flujo nuevo, los arreglos, las piezas y cómo probarlo—, commitea en un commit de cierre los artefactos .hd/<trabajo>/ que falten (spec, technical spec, planes, prototipo, waves, ledger, review-progress) más ese resumen si se hizo y la memoria compartida, pushea siempre la rama de trabajo hd/<trabajo>, borra siempre la rama de respaldo hd-backup/<trabajo> y deja al humano parado en la rama de trabajo. Nunca pushea a la rama base, a la default ni a main/master, y nunca usa --force. Rinde cuenta de los rulings tomados."
---

# HD — Fase 5: Cierre

**Precondición absoluta**: `hd-review` cerró en verde. Es decir, los revisores de código y de tests no dejaron hallazgos abiertos, lo que había se corrigió con su test de regresión, el gate de la rama está limpio (tests afectados, cobertura y tiempos incluidos), la CI corrió la suite completa en verde sobre el commit revisado (o el ledger dice `sin CI`) y la confirmación salió OK: las mutaciones que sobrevivían ahora mueren y los ataques que rompían ahora no rompen. **Nadie tiene que aprobar nada**: la aprobación de producto ocurrió en discovery y el comportamiento lo protegen los tests.

## Decisiones fijas (no se preguntan)

| Decisión | Regla |
|---|---|
| Artefactos `.hd/<trabajo>/` en el commit | **Van**: se commitean en el commit de cierre lo que no haya viajado ya en el commit del paquete y en los commits de ola. Solo quedan fuera si el humano lo pidió explícitamente o si git los ignora. **No preguntes.** |
| Resumen visual del cambio | **Solo si el humano lo pidió en discovery** (`Resumen visual: sí` en el spec y en la memoria). Si dijo que no, o no hay decisión, no se crea y no se pregunta. Cuando va, es una web estática (`index.html`, `styles.css` y `app.js`) en `.hd/<trabajo>/resumen-visual/` que explica el cambio final —el antes y el después, el flujo del comportamiento nuevo, los arreglos, las piezas tocadas, cómo probarlo y los rulings—, y se commitea con el cierre. |
| Push de la rama de trabajo | **Siempre**: `hd/<trabajo>` es nueva por definición (la creó `hd-implement` para este trabajo). Es la única rama de trabajo que se pushea: nunca la rama base del humano, nunca la default, jamás `main` ni `master`. |
| Rama de respaldo `hd-backup/<trabajo>` | **Se borra siempre** al cerrar: la remota, y la local si existe. |
| Rama en la que queda el humano | **La rama de trabajo** `hd/<trabajo>`. El cierre no vuelve a la rama base ni mergea: el humano ve el trabajo en `git log` y decide cuándo integrarlo. |
| Worktrees | **Se eliminan todos**: no queda ninguno. |
| Stashes | Si el trabajo usó stashes (con nombre `hd(<trabajo>)` o registrados en el ledger), se dropean. |
| Checkpoints por ola | **Se conservan**: son el historial del trabajo; el cierre no los colapsa ni los squashea. Los commits de la vía rápida (`hd-fast: ...`) también se conservan. |
| Cambios fast posteriores a la revisión | **Se conservan** y se listan en el resumen. Si los hay, el cierre corre **build + lint + estándares y los tests afectados** en local, y espera la **CI** del push del Paso 5 para la suite completa; si fallan, no se cierra. |
| Suite completa | **Nunca en local.** La evidencia es la corrida de la CI; si el repo no tiene CI, va como desviación en el resumen. |
| Restos de `hd-e2e` (`.hd/e2e/`) | **Se borran completos** en cada repo del trabajo: `hd-e2e` ya no es parte del framework. No queda nada de `.hd/e2e/`, ni versionado ni ignorado. Va en un commit propio, antes del de cierre (Paso 2b). |
| `--force` | **Nunca.** |

Una decisión ya tomada no se vuelve a consultar: preguntar por lo que el framework ya resolvió solo le agrega ruido al humano.

## Paso 1 — Confirmar el estado

- `hd-review` cerró en verde (precondición): revisores sin hallazgos abiertos, corrección commiteada y confirmación OK.
- Leé del `spec.md` y del ledger, por repo: `Rama base`, `Rama de trabajo`, `Remote`, `Respaldo` y `Resumen visual`. Verificá que estás parado en `hd/<trabajo>`; si no, cambiate con el árbol limpio o frená.
- **Comentarios**: el diff del trabajo (`git diff <commit base>..HEAD -- . ':(exclude).hd'`) no agrega líneas de comentario, salvo directivas de herramienta, shebang y licencia. Si aparecieron, se corrigen con un `fixer` antes de cerrar y se anota en el ledger; si el humano pidió dejarlos, se reporta como desviación aceptada.
- Verificá que el **código** está commiteado en la rama (los commits por ola) y que lo único pendiente, si hay algo, son artefactos `.hd/`. `git status` no debe mostrar cambios de código sin commitear.
- Verificá que `review-progress.md` tiene el veredicto global en verde, con el bloque de revisión por ola (código y tests), las mutaciones, la auditoría adversarial, la corrección y la confirmación.
- Buscá **residuos del entorno de revisión**: si `git status` muestra algo fuera de `.hd/` que no venga de las olas ni de las correcciones —un `package-lock.json`, un `node_modules`, un `.env` de prueba, archivos subidos por el auditor adversarial, un reporte de cobertura—, **FRENÁ** y averiguá de dónde salió antes de commitear nada. El repo no es del auditor.
- Si encontrás cambios de código en un worktree que no están en la rama: **FRENÁ** y avisá al humano antes de tocar nada.
- Mirá `git worktree list` y `git stash list` para saber qué hay que limpiar.
- Buscá commits `hd-fast: ...` posteriores a la revisión (solo pueden venir de un pedido directo del humano en otra conversación). Si hay, anotalos: el cierre corre los checks antes de terminar y los lista en el resumen.
- Mirá si algún repo del trabajo tiene `.hd/e2e/` o líneas de `.hd/e2e/` en `.gitignore`: el Paso 2b los retira.
- Si `Resumen visual: sí`, reuní su material: el diff del trabajo (`git diff <commit base>..HEAD`, en cada repo), `spec.md`, `ledger.md`, `waves.md`, `review-progress.md` y los reportes de la revisión (incluida la auditoría adversarial). **Sin el diff no se explica el cambio**: la página no se escribe de memoria.

## Paso 2 — Limpieza automática

- **Worktrees**: antes de borrar, verificá que ninguno tenga cambios sin consolidar (`git -C <wt> status --short`); si hay, **FRENÁ**. Después eliminá todos los del trabajo (`git worktree remove --force` + `git worktree prune`) y confirmá con `git worktree list` que no queda **ninguno** del trabajo.
- **Directorio**: borrá `.git/hd-wt/<trabajo>/` si quedó, sin seguir los symlinks de dependencias.
- **Stashes**: dropeá los del trabajo —los que tengan mensaje `hd(<trabajo>)` y los anotados en el ledger (`Stash:`)—. Dropealos por su mensaje, no por ref (las refs se corren). `git stash list` no debe mostrar ninguno del trabajo; no toques stashes ajenos, y si queda alguno sin relación, reportalo.
- **Temporales**: limpiá `logs/` salvo que el humano haya pedido conservarlos.

## Paso 2b — Limpieza de restos de `hd-e2e`

`hd-e2e` ya no forma parte del framework. Trabajos anteriores pudieron dejar en el repo su catálogo de casos, el mapa de la app, scripts de utilidad, corridas, credenciales y dumps. Eso ya no lo mantiene nadie, así que **`.hd/e2e/` se borra completo**: no queda nada, ni versionado ni ignorado.

Por **cada repo del trabajo**:

1. **Detectá**: ¿existe `.hd/e2e/`? ¿hay líneas de `.hd/e2e/` en `.gitignore`? Si no hay ninguna de las dos cosas, anotá `Limpieza e2e: no aplica` y seguí.
2. **Listá antes de borrar**: `git ls-files .hd/e2e` para lo versionado y `git status --ignored --short .hd/e2e` para lo ignorado. La lista va al ledger: es la constancia de qué se borró.
3. **Lo versionado** (`app-map.md`, `casos.md`, `estado.md`, `mapa/`, `utilidades/`, `runs/`): `git rm -r -q .hd/e2e`. Nunca `git add -A`.
4. **Lo ignorado y lo que quede**: credenciales, evidencia de las corridas, dumps de `respaldo/`, cualquier otro archivo. Borrá la carpeta entera (`rm -rf .hd/e2e`) y verificá que `.hd/e2e` ya no existe.
5. **`.gitignore`**: sacá **todas** las líneas que apuntan a `.hd/e2e/`. No toques ninguna otra línea.
6. **Commit propio**, antes del de cierre: `hd(<trabajo>): limpieza — borra los restos de hd-e2e`. Lo versionado se puede recuperar revirtiendo ese commit; lo ignorado no estaba en git y no vuelve.
7. **Memoria**: agregá a `.hd/memory.md` una entrada `[corrección] hd-e2e se retiró del framework; las entradas sobre su catálogo y sus corridas quedan sin efecto — <fecha>`. La memoria es append-only: no se borran las entradas viejas.

Qué **no** toca esta limpieza:

- **Bases de datos**: las cuentas `e2e-*` y los datos que sembraron las corridas viven en la base local, no en `.hd/e2e/`. El cierre no toca bases: si `estado.md` decía que se crearon (leelo antes de borrar), se mencionan en el resumen de cierre.
- **Artefactos de trabajos anteriores** (`.hd/<otro-trabajo>/`, `.hd/fast/`): son historia. Si mencionan el catálogo e2e, se dejan como están.
- **Tests de la suite**: un test de Playwright o de cualquier runner es parte de la suite de `hd-suite-test`, aunque su archivo diga `e2e`. Solo se retira `.hd/e2e/`.

## Paso 3 — Resumen visual del cambio (solo si se pidió)

**Se hace solo si el humano lo pidió en discovery**: el spec y la memoria dicen `Resumen visual: sí`. Si dijo que no, o no hay decisión registrada, este paso se saltea entero, se anota `Resumen visual: no (decidido en discovery)` en el ledger y no se pregunta: el humano ya no está en el loop. Cuando se pidió, el cierre no termina sin la página, sea cual sea el tamaño del trabajo.

### Qué es

Tres archivos, una carpeta, cero infraestructura:

```
.hd/<trabajo>/resumen-visual/
├── index.html   # estructura y secciones
├── styles.css   # estilos (claro y oscuro automáticos)
└── app.js       # window.HD_RESUMEN con los datos + render
```

Sin build, sin dependencias, sin CDN, sin red, sin servidor. Se abre con doble clic. La página no forma parte del producto: vive en `.hd/` y se commitea con el cierre.

### Contenido obligatorio

1. **El cambio en una frase.** El `titulo` del resumen: qué cambió para el humano, sin nombres de archivos. La `entradilla` agrega el problema que resuelve.
2. **Antes y después.** Dos columnas: qué hacía el sistema, qué hace ahora y qué se conserva igual. Es la sección que responde "¿qué cambió con respecto al funcionamiento anterior?".
3. **El flujo del comportamiento nuevo.** El camino real, paso por paso: disparador, decisiones con sus caminos, errores y resultado. Cada paso marcado `nuevo`, `cambiado` o `igual`. Si el flujo anterior existe, va en el toggle "Flujo anterior" para comparar; si el comportamiento no existía, se dice.
4. **Qué se arregló.** Si hubo bugs o correcciones: síntoma, causa y arreglo, uno por tarjeta. Si no hubo, "No aplica" con el motivo.
5. **Piezas que cambiaron.** Los archivos que explican el cambio (no el listado completo), agrupados por repo y ola: qué hacen ahora, por qué y qué hacían antes. Los menores, en la lista plegable. Un ejemplo de uso solo si aclara.
6. **Cómo probarlo.** Pasos concretos con el resultado esperado, tomados de los criterios de aceptación del spec, más el comando de tests afectados, qué tests cubren el comportamiento nuevo y el link de la corrida de la CI con la suite completa. El humano tiene que poder reproducirlo.
7. **Decisiones y límites.** Todos los `Ruling:` del ledger con qué cuesta si estuvo mal, más los residuales, lo que el auditor adversarial no llegó a probar, lo no verificado y lo que quedó fuera de alcance.
8. **Artefactos.** Links relativos a `spec.md`, `technical_spec.md`, `plans/`, `waves.md`, `ledger.md` y `review-progress.md`.

### Cómo armarla

- Copiá los tres archivos de `templates/resumen-visual/` (relativo a este SKILL.md) a `.hd/<trabajo>/resumen-visual/`.
- Editá **solo `app.js`**: reemplazá `window.HD_RESUMEN` con los datos reales. Los campos y su forma están documentados en el encabezado del archivo.
- Poné `demo: false` o borrá la clave. Si queda `demo: true`, la página muestra el cartel de "datos de ejemplo" y **no sirve**.
- Escribí en el idioma del trabajo (el del `spec.md`); si no es español, traducí también `<html lang="es">`, los textos fijos de `index.html` y el cartel de ejemplo de `app.js`.
- **El diff manda.** Si el spec dice una cosa y el código hace otra, explicá el código y anotá la desviación; no repitas la promesa.
- **Datos reales, nada inventado.** El flujo sale del código; "Cómo probarlo", de los criterios del spec y de los tests; "Decisiones", del ledger. Si no sabés por qué un paso funciona así, leelo antes de escribirlo.
- **Multi-repo:** una sola página. Cada repo es un grupo en "Piezas" y un chip en el encabezado; el diff de todos los repos se explica igual.
- **Sin jerga de proceso:** nombres de archivos y funciones sí; "ola", "gate" y "ruling" se explican o se traducen ("decisión", "revisión").
- **No es el prototipo.** El prototipo muestra lo que se iba a hacer; esta página, lo que quedó.

### Verificación antes del commit

- Abrí `index.html` (doble clic o el navegador disponible) y recorré las siete secciones: el título real, el flujo completo, el toggle "Flujo anterior", los acordeones y los links relativos a los artefactos.
- Consola sin errores y sin pedidos a la red (no debe haber `fetch`, CDN, fuentes ni imágenes remotas).
- `node --check .hd/<trabajo>/resumen-visual/app.js` si hay Node disponible.
- Si el navegador no arranca: validá el JS, revisá el HTML a mano y **anotá en el resumen de cierre** que la página no se pudo abrir. No la declares verificada sin evidencia; no frenes el cierre por eso.

### Prohibido

- Publicarla, servirla o copiarla al producto.
- Usar CDN, fuentes o imágenes de red, o `fetch()` para leer `../spec.md` (file:// lo bloquea): el contenido se escribe embebido.
- Dejar `demo: true`, textos de plantilla o datos de ejemplo.
- Omitirla por tiempo, por tamaño del trabajo o porque no hubo UI, si el humano la pidió.
- Crearla si el humano dijo que no, o preguntar en el cierre si hay que crearla: la decisión se tomó en discovery.
- Usar `git add -f` si `.hd/` está ignorado: creala igual y reportá que quedó fuera del commit.

## Paso 4 — Commit de cierre

- Si hubo cambios fast posteriores a la revisión, corré **build + lint + estándares y los tests afectados por esos cambios** antes de commitear; **nunca la suite completa en local**, que la corre la CI después del push (Paso 5). Si fallan, corregí con un subagente fixer, commiteá la corrección (o frená); no cierres con checks rojos.
- Commiteá **lo que falte**: los artefactos `.hd/<trabajo>/` que no hayan viajado (por ejemplo `review-progress.md`, `waves.md` y el ledger actualizado), el resumen visual si se hizo (`.hd/<trabajo>/resumen-visual/`) y cualquier ajuste sin commitear. **No squashees**: los commits por ola del código se conservan tal cual.
- El stage incluye los artefactos `.hd/<trabajo>/` y el resumen visual si se hizo, con tres exclusiones objetivas: `logs/` no va; si el humano pidió excluirlos, no van; si git los ignora, quedan fuera y **no los fuerces** con `git add -f`.
- Si hubo resumen visual, verificá que sus tres archivos entraron al commit y que `demo` quedó en `false` o ausente.
- Escribí el mensaje vos: derivado del spec y siguiendo las convenciones del repo. No hay a quién proponérselo: el humano no está en el loop.
- Si el repo tiene hooks o convenciones de formato de commit, respetalas.
- Anotá el SHA del commit de cierre en el ledger.

## Paso 5 — Push de la rama de trabajo (siempre)

- Para cada repo con remote: `git push --set-upstream <remote> hd/<trabajo>`. **Es automático: no pidas autorización.** La rama la creó `hd-implement` para este trabajo, así que siempre se puede pushear.
- **Antes de pushear, verificá el nombre**: tiene que ser `hd/<trabajo>`. Si la rama actual es la rama base del humano, la default, `main` o `master`, **no pushees**: frená y reportalo. Esas ramas no se pushean nunca desde HD.
- **Nunca `--force`.** Si el remoto tiene historia distinta o el push falla, reportalo con el motivo; no lo fuerces.
- Sin remote: `Push: no aplica (sin remote)`.
- **CI**: el push dispara la suite completa. Anotá el link en el ledger. Si hubo cambios fast posteriores a la revisión, **esperala** (`gh run watch <id> --exit-status`, sin poll corto): si sale roja, una corrección con fixer, push y una espera más; si sigue roja, freno real reportado al humano. Si no hubo cambios fast, el código es el revisado: no la esperes y dejá el link en el resumen.

## Paso 6 — Borrar la rama de respaldo (siempre) y quedarse en la rama de trabajo

- Borrá la remota (`git push <remote> --delete hd-backup/<trabajo>`) y la local si existe (`git branch -D hd-backup/<trabajo>`). Se borra **siempre**, haya salido bien o no el push del Paso 5.
- Si el push del Paso 5 falló, el trabajo queda **solo en local**, en `hd/<trabajo>`: decilo en las desviaciones del resumen de cierre, para que el humano lo suba.
- Si la rama de respaldo no existe, no es un error: anotá `no aplica`.
- Verificá con `git ls-remote --heads <remote> hd-backup/<trabajo>` que no quedó.
- **Quedate parado en `hd/<trabajo>`**: no vuelvas a la rama base ni mergees. El humano ve el trabajo en `git log` y decide cómo integrarlo (merge local, PR o lo que use).

## Paso 7 — Resumen de cierre

El orquestador le entrega el proyecto al humano, **corto y con lo que importa**. Es un reporte, no una pregunta: el trabajo ya está cerrado.

1. **Qué se hizo** — dos renglones, desde el spec.
2. **Desviaciones que requieren tu decisión** — problemas graves, algo no contemplado que afecta el comportamiento final, fallos conocidos que se ignoraron, residuales aceptados, decisiones que tomaste en su lugar, y lo que quedó fuera de alcance. Cada punto en tres líneas: qué pasó, por qué importa, qué se hizo o qué necesitás. Si no hay nada: *"Sin desviaciones que requieran tu decisión"*. El humano puede corregir después; el cierre ya está hecho.
3. **Estado del trabajo** — modo, cantidad de olas y planes, rama, hash del commit de cierre, commits por ola (N, el historial del trabajo), cambios fast (N, commits `hd-fast: ...`), **limpieza e2e**: borrado completo (<sha>, <n> archivos versionados, <n> ignorados; cuentas `e2e-*` en la base local: <sí/no>) | no aplica, worktrees eliminados (0), stashes dropeados (N), **rama**: estás parado en `hd/<trabajo>`, que salió de `<rama base>` @ <sha>; para integrarlo, merge o PR hacia `<rama base>` cuando quieras, **push**: hecho (`hd/<trabajo>`) | no aplica (sin remote) | falló (<motivo>; el trabajo está solo en local), **respaldo**: borrado | no aplica, **resumen visual**: `.hd/<trabajo>/resumen-visual/index.html` (abrilo con doble clic) | no pedido, **artefactos** en `.hd/<nombre-del-trabajo>/` (spec, technical spec, planes, prototipo, waves, ledger, review-progress) más `.hd/memory.md`, **tests**: <n> tests nuevos, afectados <verdes>/<total>, cobertura <n>% líneas / <n>% ramas, test más lento <s>, **suite completa (CI)**: verde en <sha> (<link>) | en curso sobre el cierre (<link>) | sin CI (desviación), y **revisión**: <N> revisores sin hallazgos abiertos, mutaciones <muertas>/<total>, auditoría adversarial RESISTE | corregida | NO_VERIFICABLE y confirmación OK (<fecha>).
4. **Rulings tomados en tu lugar** — la lista exhaustiva, una línea cada uno.

### Rulings que tomaste en nombre del humano (obligatorio)

Recolectá **TODAS** las líneas `Ruling:` del `ledger.md` (decisiones de adjudicación, hallazgos parkeados, conflictos resueltos, residuales aceptados) y listalas en la sección 4, en el orden en que las tomaste, cada una con **qué cuesta si te equivocaste**. La lista es exhaustiva: si está en el ledger, está en tu mensaje. Es el único lugar donde esas decisiones llegan al humano — él las lee y re-trabaja lo que hayas resuelto mal. En el resumen visual van las mismas, con el mismo costo.

Acá, y solo acá, el trabajo HD se da por terminado.
