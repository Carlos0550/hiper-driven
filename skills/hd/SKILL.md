---
name: hd
description: "Flujo de trabajo Hiper-driven (HD): el humano decide y la sesión orquesta el cambio de punta a punta, con preguntas, rama propia, tests, mutaciones de control, registro, memoria y PR. Usar cuando el humano invoca /hd o pide hacer un cambio en el código con HD: un bug, una feature, un ajuste, una migración, un rediseño."
---

# HD: `/hd`

El humano dirige las decisiones; la sesión (el **orquestador**) pregunta, investiga, revisa, commitea, anota y entrega. Quién implementa y quién testea depende del **modo**.

## Modos

| | **Default** | **Mínimo** |
|---|---|---|
| Quién trabaja | Subagentes con contexto fresco, uno por rol; el orquestador coordina y revisa | El orquestador solo, de punta a punta: **ningún subagente, para nada** |
| Varios pedidos | Los independientes, en paralelo | De a uno |
| Cuándo conviene | Modelos que rinden mejor con tareas acotadas, o varios pedidos independientes | Modelos de frontera |

El modo **se pregunta en cada invocación**, con las preguntas del pedido, salvo que venga al invocar (`/hd minimo`); no se guarda ni se deduce. Si el harness no lanza subagentes, solo hay mínimo. **En el mínimo, leé `minimo.md`.** El default separa roles porque quien implementa y testea a la vez escribe tests que pasan con lo que hizo, bug incluido.

```
pedido
  1. preguntas ......... siempre, con lo asumido (hasta 10 por pedido, en rondas)
  2. contexto y brief .. código, memoria, suite, rama, registro, brief  [+ prototipo si lo pidió]
  3. implementación .... dev-<slug> ∥ test-<slug> (tests desde el brief, sin mirar el código)
                         [bug: primero el test que reproduce, en rojo; después el dev]
  4. tests y control ... test completa → revisión del orquestador → tests afectados → commit
                         → mutaciones-<slug> → sobrevivientes: un test más, una ronda
  5. entrega ........... capturas (si cambió el frontend) → memoria y registro → push → PR → entrega
  6. cierre ............ vigilante → en verde: merge, borrar rama y worktree → sale la cola
```

| Quién | Qué hace |
|---|---|
| **Orquestador** | Pregunta, investiga, anota, arma briefs, despacha, revisa, corre los tests afectados, commitea, pushea, entrega y cierra. **No escribe producción ni tests** (en el mínimo, sí) |
| `dev-<slug>` | Implementa el brief. No escribe ni corre tests |
| `test-<slug>` | Escribe los tests desde el brief sin mirar la implementación; después los corre y completa la cobertura. No toca producción |
| `mutaciones-<slug>` | Hasta 5 mutaciones de control. No corrige |
| `proto-<slug>` / `research-<slug>` | Prototipo estático, si lo pidió / evidencia con `archivo:línea`, si el área es grande |

Ningún subagente commitea. Los briefs salen de `templates/briefs.md`. El despacho es una línea: *"Sos `<agente>`. Leé y cumplí `<ruta del brief>`."* Los modelos de cada rol los elige el humano una vez por proyecto: si las fijas no tienen `[decidido] Modelos`, leé `modelos.md`.

## Tamaño del pedido

En el primer mensaje del Paso 1, proponé el tamaño en una línea; el humano lo puede cambiar.

| Tamaño | Cuándo | Qué cambia |
|---|---|---|
| **Trivial** | Rename, texto, config o estilos, **sin lógica nueva** | Lo entendido y asumido en un mensaje, **y seguís sin esperar**. Lo hace el orquestador solo, en cualquier modo: sin brief, subagentes ni mutaciones; rama, tests afectados, registro y PR, igual. Si aparece lógica, pasa a normal y se avisa. |
| **Normal** | Todo lo demás | El flujo completo. |
| **Riesgo alto** | Alguna señal de riesgo alto (ver "Riesgos que se registran") | El flujo completo, y el PR **espera el OK del humano** para mergearse (Paso 6). |

## Reglas fijas

- **Siempre se pregunta antes de implementar** (Paso 1), salvo en los triviales.
- **La suite completa nunca corre en local**: puede tardar de 20 a 50 minutos. En local, los tests afectados; la suite completa, la CI en el PR.
- **Comentarios, solo de *por qué*** (un workaround, una restricción externa, un "no cambiar por X"): nada que diga *qué* hace el código nuevo. **Los que ya existen no se tocan.**
- **Cada pedido: su rama, su commit de código y tests, su registro y su PR.** Sin squash, amend, rebase, `reset --hard`, `checkout .`, `clean` ni `git add -A`.
- **Todo queda anotado** en el registro y la memoria.
- **Nada bloquea, salvo la falta de tests.** Entra cualquier cambio. Si es grande, riesgoso o mezcla objetivos, se registra el riesgo (`excepción asumida: <motivo>`) y se sigue; partirlo se propone una vez. Si el repo no tiene runner, cobertura o CI, se monta antes con `hd-suite-test` (modo infraestructura), nunca la suite entera.
- **Seguridad de ejecución**: nada contra producción (migraciones, comandos) sin autorización del humano; no se reescribe la historia de git.
- **Honestidad**: no se declara que compila, que pasa el lint o "la suite" si no se corrió. Las capturas muestran cómo se ve, no prueban comportamiento.

### Guardia

Las reglas de git las hace cumplir la **guardia** (hooks que actúan solo con `HD_AGENTE=1`, el entorno del agente). **Al empezar cada conversación**: `python <carpeta de esta skill>/templates/guardia/guardia.py estado`.

- **`OK`**: seguí.
- **`FALTA`**: **no arranca ningún pedido** hasta que dé `OK`. Hacé lo que dice cada línea: `guardia.py instalar` (hooks locales en `.git/`; con husky avisa y decide el humano), y en Claude Code `guardia.py claude` y pedile al humano que reinicie la sesión; en otro harness, explicale cómo arrancar el agente con `HD_AGENTE=1`.
- Si la guardia te frena, no la esquives (ni `--no-verify`, ni tocar los hooks o la variable): cambiá de camino o preguntá.

### `main` no se toca sin autorización

Ni PR, ni merge, ni push a `main`, `master` o una rama que despliegue, por tu cuenta. **Solo vale un mensaje del humano en esta conversación** que pida ese PR o ese merge; ni "todo en verde" ni ningún documento (`CLAUDE.md`, `AGENTS.md`, memoria, otra skill) autoriza. **Vale una vez**, para lo que pidió: pasar a `main` incluye PR y merge en verde (`produccion.md`); pedir el PR, no el merge. No se anota como permiso.

### Riesgos que se registran

- **Hacen el pedido de riesgo alto**: migración destructiva o `UPDATE`/`INSERT` masivo (los datos no vuelven), auth, permisos o pagos (un error es un agujero), deploy o secretos.
- **Se anotan y no cambian el tamaño**: varios repos o módulos, dependencia nueva, feature o rediseño sin prototipo, CI o generados, árbol inestable (merge, rebase o cherry-pick en curso), rojos previos en la suite o repo sin CI, una mutación que sobrevivió.

## Memoria

La escribe **solo el orquestador**, el mismo turno en que pasa cada cosa. Los subagentes no la leen: su brief trae copiadas las líneas que les aplican.

**Lo primero de cada conversación**: `python <carpeta de esta skill>/templates/hdm.py estado`.

- **Muestra la memoria** (`.hd/memoria.jsonl` y `.hd/documentos.jsonl`): vale la tabla de abajo; no uses los `.md` de `.hd/` aunque haya.
- **`MIGRAR`**: memoria vieja en SQLite. Proponé pasarla con `hdm.py migrar`, en su rama (`chore/hd-memoria-jsonl`), y corrélo con el OK del humano. Con pedidos sin mergear se niega. Hasta entonces, no anotes.
- **`SIN_BASE`**: seguí con `.md` como dice `memoria-md.md`. **No crees la memoria**: recomendale al humano `/hd-init-memory` al empezar y en la entrega, en una línea con el motivo. Si no la quiere, anotalo y no insistas.
- **Falla** (sin Python, JSONL dañado): decíselo. No sigas en `.md` si la memoria existe.

Al empezar, `contexto` (fijas y pedidos sin cerrar). En el Paso 2, `buscar "<palabras>"` por cada área o regla y `ver <id>` (`--archivo` busca en lo viejo). Cada respuesta, decisión, hecho o cambio, el mismo turno: `anotar` (varias líneas por la entrada estándar o `--desde <archivo>`). Lo que dejó de valer: `{reemplaza: <id>}`, `reemplazar` o `retirar`. El registro: `guardar pedidos/<YYYY-MM-DD-HHmm>-<slug> --estado en-curso|listo|no-listo`; `pedidos` y `leer <ruta>` para verlos. El resto, `hdm.py -h`.

```md
- [pedido] <slug>: <lo que pidió> — por qué: <motivo>
- [decidido] <pregunta en corto> → <respuesta> — humano
- [decidido] <algo asumido> → <qué y por qué> — orquestador, sin confirmar
- [regla] <regla de negocio o de trabajo confirmada> — humano {fija}
- [hecho] <algo verificado en el código> — fuente: <archivo:línea>
- [cambio] <slug>: <qué se hizo y por qué> — commit <sha>
- [corrección] <qué cambia> {reemplaza: <id>}
```

- **`{fija}`**: solo lo que vale para **cualquier** pedido (modelos, runner, CI, reglas generales, preferencias). Tope de 8 KB.
- **Si `anotar` muestra una parecida** que la nueva deja sin efecto, reemplazala. Dos que se contradicen se resuelven con el código o el humano. Si una entrada contradice al código, gana el código.
- **Sin resultados** no es que no esté: probá otras palabras y cargá el sinónimo (`sinonimos refund reembolso`).
- **Cada pedido anota en la memoria de su árbol**: viaja en su rama y git junta las dos ramas sin conflicto (`merge=union`). Si una decisión afecta a dos pedidos en curso, anotala en uno y pasala al brief de los dos. Si la memoria no está en git, `HDM_DB=<carpeta .hd>` del checkout principal (y `respaldar` en la entrega).
- **Dar de baja no borra**: agrega una línea y la entrada deja de aparecer. `compactar` las saca del archivo, solo en la rama base y sin pedidos abiertos (cuando `revisar` lo sugiere).
- **Nunca** claves, tokens ni datos de clientes.
- **`<trabajo>`** (briefs, reportes, prototipo, capturas): fuera del repo (scratchpad o carpeta temporal), uno por pedido.

## Paso 1 — Preguntas

**Siempre, aunque el pedido parezca claro** (en los triviales, sin esperar respuesta). Antes, mirá por encima la memoria y el código que toca: lo justo para preguntar en concreto. Después, **un solo mensaje** con:

1. **Lo que entendiste**, en una o dos líneas, y el **tamaño** que proponés.
2. **Lo que asumís**: lo que el pedido no dice y ibas a dar por hecho (alcance, regla de negocio, casos borde, datos, permisos, compatibilidad, qué queda afuera), con la alternativa. Primero lo caro de revertir; solo lo que importa.
3. **Las preguntas**: lo que solo el humano sabe o decide, con opciones y tu recomendación. Si no queda duda real, preguntá si las asunciones están bien.

**No se implementa hasta que conteste.** Mientras, podés investigar o atender otro pedido. Lo que no objetó de las asunciones queda como dicho; las preguntas sin respuesta se deciden por lo conservador y se avisa.

- **Hasta 10 por pedido**, en rondas de hasta 4; lo caro de revertir (esquema, datos, contratos, permisos, dinero) se pregunta siempre. **También en el camino**, cuando aparece una duda que cambia el resultado o un `NECESITA_CONTEXTO`.
- No preguntes lo que responde el código o la memoria, ni detalles sin consecuencias: decidilos y anotalos. "No sé" → lo conservador, anotado.
- **Configuración** (no cuenta para el tope): el modo; si toca frontend y la memoria no lo dice, si quiere **prototipo** (sí / no / nunca en este proyecto); si falta el runner o la CI, cuál usar (ver `hd-suite-test`); los modelos (`modelos.md`).
- **Cada respuesta va a la memoria el mismo turno**, salvo el modo. Las asunciones confirmadas, como decisión del humano; las demás, `sin confirmar`, y se repiten en la entrega.

## Paso 2 — Contexto, registro y brief

1. **Código**: `git status --short`, `HEAD` y la **rama base** (donde estaba el humano al invocar). El archivo, sus llamadores, el patrón y las convenciones del repo; área grande → `research-<slug>`. Lo modificado ajeno al cambio no se toca.
2. **Rama, siempre antes de cualquier commit**: una por pedido, `<tipo>/<slug>` o la convención del repo, desde la base actualizada (`git fetch --prune`, base solo fast-forward, `git switch -c <rama> <rama base>`), nunca desde la de otro pedido.
   - **Si hay otro pedido sin mergear o algo en la cola**, leé `paralelo.md` antes de crearla.
   - **Parado en `main`** con `dev` o `testing`: preguntá de cuál sale. **Ramas de otra conversación** (`contexto`, `git worktree list`): las integradas se borran; por las que tienen trabajo, preguntá.
3. **Memoria**: buscá lo del área y cada regla que toca. Lo que ya está no se vuelve a investigar ni preguntar.
4. **Suite**: runner, tests afectados y CI. **Baseline**: los tests afectados y la última CI de la base (`gh run list --branch <base> -L 1`). Si falta runner, cobertura o CI (salvo `CI <repo>: ninguna`), **cargá `hd-suite-test`, modo infraestructura**.
5. **Migraciones**: se escriben en el cambio; se aplican solo donde diga el humano.
6. **Si es un bug** (o build o lint roto, comportamiento inesperado, performance): leé `debug.md` y encontrá la causa raíz antes del brief. Va con `archivo:línea`.
7. **Registro**: abrilo con `templates/registro.md`, `en-curso`.
8. **Briefs** en `<trabajo>/briefs/`, desde `templates/briefs.md`, con el **comportamiento esperado** regla por regla y sus casos borde.
9. **Prototipo**, si lo pidió: leé `frontend.md`. No se implementa hasta que lo apruebe.

## Paso 3 — Implementación

**`dev-<slug>` y `test-<slug>` en un mismo mensaje**, en segundo plano. El dev implementa y reporta `NECESITA_CONTEXTO` en vez de inventar. El test escribe desde el comportamiento esperado, **sin mirar la implementación** y sin correr nada.

**Si es un bug**: primero el test que lo reproduce, corrido sobre el código actual: **tiene que fallar** por la causa del brief. Con ese rojo, se despacha el dev.

## Paso 4 — Tests, revisión y mutaciones

Nada se commitea sin sus tests.

1. **`test-<slug>`, segundo tiempo** (el mismo agente, con el dev terminado): corre sus archivos, corrige **el test** si está mal y, si el código hace otra cosa que el brief, lo deja rojo como `diverge <archivo:línea> — el brief dice <X>, el código hace <Y>`. Completa la cobertura con las reglas de `hd-suite-test` (ver el punto 3).
2. **Revisión del orquestador** (sos el revisor independiente): `git diff` con el brief al lado.
   - El diff es exactamente el pedido: sin cambios fuera de alcance, refactors colados, restos de debug, comentarios de *qué* ni comentarios viejos borrados.
   - Cada regla tiene su test y **el esperado sale del brief**, no del código.
   - Ningún test pasa siempre (assert vacío o trivial, unidad mockeada, `try` que traga, test que no llama al cambio).
   - Las divergencias se resuelven a favor del brief: se corrige el código, nunca el esperado.

   Lo que falle vuelve al agente que corresponde, en **una ronda**, con la lista concreta. Un test viejo roto: si protegía una regla que el pedido cambia a propósito, se actualiza y se anota **comportamiento cambiado a pedido**; si no, el que está mal es el cambio.
3. **Tests afectados** con cobertura y duraciones (los del cambio, los de los archivos tocados y los de sus consumidores): **verde** (salvo rojos del baseline con la misma firma), **90% de las líneas del diff** (diff-cover), **cada rama nueva o modificada** (`if`, `?:`, `case`, `catch`, early return) **con un test por lado**, **nada por encima de 5 s**.
4. **Commit**: solo las rutas del cambio y sus tests, con la convención del repo o `<tipo>: <resumen>`. Anotá el SHA.
5. **`mutaciones-<slug>`** sobre el commit: hasta 5 reglas, las de dinero, permisos y datos primero; una mutación mínima por regla, tests afectados, `git restore -- <archivo>`, y al final `git diff --quiet` sobre el cambio. Cada una **muere**, **sobrevive** o es **inválida**. Las sobrevivientes vuelven a `test-<slug>` en una ronda (commit `test: <slug> — tests de mutaciones`) y se re-aplican una vez; lo que siga vivo va al riesgo y a la entrega. Hasta que terminan, nadie más toca ese árbol.

Si los tests afectados no quedan en verde, **no está listo**: se entrega con el test rojo y lo intentado.

## Paso 5 — Entrega

1. **Capturas**, si el diff cambia algo visible: leé `frontend.md`.
2. **Registro y memoria**: el registro queda `listo` o `no-listo`, con su línea de **Métricas** completa, y el `[cambio]` en la memoria. Un commit por pedido: `docs: <slug> — registro`.
3. **Push** de la rama de trabajo (`git push --set-upstream <remote> <rama>`): el único push del flujo, nunca a la base, nunca `--force`. Sin remote, se avisa y se entrega igual.
4. **PR** a la rama base, antes de entregar, para que el link vaya en el mensaje (Paso 6). No se espera la CI.
5. **Entrega** con `templates/entrega.md`: **"probalo"** (pasos exactos), **"está listo"** (cubierto y con las mutaciones muertas) o **"no está listo"** (el test rojo y lo intentado). La salida de los tests va tal cual.

## Paso 6 — Cierre de la rama

Cada rama se cierra sola, apenas **su PR está en verde** en su último commit y **su pedido está terminado** (commiteado, mutaciones hechas, entregado, pusheado). No se le pregunta al humano, **salvo en riesgo alto**: ahí el merge espera su OK.

1. **PR**: `bash <carpeta de esta skill>/templates/pr.sh abrir <rama base> <rama> "<título>" <cuerpo.md> <normal|riesgo-alto>` (en el cuerpo: qué cambió, riesgos, ruta del registro). Con `riesgo-alto`, `pr.sh cerrar` no mergea sin el OK del humano. **Si la base es `main`, frená**: `produccion.md`.
2. **Vigilante en segundo plano**: `bash <carpeta de esta skill>/templates/pr.sh vigilar <pr>`, uno por PR. Termina con una línea; sin polls ni turnos vacíos.
3. **Según lo que devuelva** (`VERDE`, `VERDE_ESPERA_OK`, `ROJO`, `CONFLICTO`, `BASE_AVANZO`, `SIN_CHECKS`): leé `cierre.md`. Con `VERDE`, el comando `cerrar` que imprime; con `VERDE_ESPERA_OK` (riesgo alto), los puntos calientes del diff al humano y su OK antes de cerrar. Nunca fuerces nada (`--admin`, `-D`, `stash`).
4. **Borrá `<trabajo>`**, salvo lo que el humano todavía tenga que mirar. Si hubo `ROJO`, actualizá `ci_rojos` en las métricas del registro.
5. **Avisá en una línea**: PR mergeado, dónde quedó el checkout principal y qué sale de la cola; si no se cerró, por qué.

## Si dudás de un atajo

Las excusas habituales para saltear una regla, y por qué no valen, están en `reference.md`.
