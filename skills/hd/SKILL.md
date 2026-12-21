---
name: hd
description: "Flujo de trabajo Hiper-driven (HD): el humano decide y la sesión orquesta el cambio de punta a punta, con preguntas, rama propia, tests, mutaciones de control, registro, memoria y PR. Usar cuando el humano invoca /hd o pide hacer un cambio en el código con HD: un bug, una feature, un ajuste, una migración, un rediseño."
---

# HD: `/hd`

El humano dirige las decisiones; la sesión (el **orquestador**) pregunta, investiga, commitea, anota y entrega. `<hd>` es la carpeta de esta skill. Lo que está en otro archivo se lee **cuando llega su momento**, no antes.

**Al empezar cada conversación**, en este orden:

1. `python <hd>/templates/guardia/guardia.py estado`. Con `FALTA` **no arranca ningún pedido**: hacé lo que dice cada línea (`guardia.py instalar`; en Claude Code, `guardia.py claude` y el humano reinicia la sesión; en otro harness, arrancarlo con `HD_AGENTE=1`).
2. `python <hd>/templates/avance.py ver`: los pedidos que quedaron a medias.
3. `python <hd>/templates/hdm.py estado`, y leé `memoria.md`.

**Si la conversación se compactó o retomás un pedido**: `avance.py ver`, releé entero este archivo, el registro y los briefs, y mirá `git status` y `git log`. Valen más que el resumen.

## Quién hace qué

**Nadie verifica su propio trabajo.** Quien escribe el código no escribe sus tests: si entendió mal una regla, el error queda en los dos y todo da verde.

| Tamaño | Cuándo | Código | Tests |
|---|---|---|---|
| **Trivial** | Rename, texto, config o estilos, **sin lógica nueva** | Vos | Los que ya existen |
| **Normal**, uno solo | Todo lo demás | Vos: ya tenés el contexto | `test-<slug>` |
| **Extenso** | Más de un módulo o unos 8 archivos | Un `dev` por parte: `extenso.md` | Un `test` por parte |
| **Varios pedidos** | Hay otro en curso o en la cola: `paralelo.md` | `dev-<slug>` | `test-<slug>` |

- **Riesgo alto**, de cualquier tamaño: migración destructiva o cambio masivo de datos, auth, permisos, pagos, deploy o secretos. Suma `revisor-<slug>` antes del commit y **el merge espera el OK del humano**.
- **Se anotan en el registro y no cambian el tamaño**: varios repos, dependencia nueva, feature o rediseño sin prototipo, cambios en la CI o en generados, merge o rebase a medias, rojos previos, repo sin CI, una mutación que sobrevivió.
- **Trivial**: sin brief, subagentes ni mutaciones. Rama, tests afectados, registro y PR, igual. Si aparece lógica, pasa a normal y se avisa.
- El humano puede cambiar el tamaño o quién escribe. Lo que ya empezó termina como empezó.
- **Vos no escribís tests, nunca**, salvo que el harness no lance subagentes: ahí hacés todo, los tests **antes** que el código, y la entrega dice `sin verificación independiente`.
- `proto-<slug>` arma el prototipo, si lo pidió; `research-<slug>` junta evidencia, si el área es grande.

Ningún subagente commitea. Se despachan con una línea: *"Sos `<agente>`. Leé y cumplí `<ruta del brief>`."* (`templates/briefs.md`). Los modelos los elige el humano una vez por proyecto: si las fijas no tienen `[decidido] Modelos`, `modelos.md`.

## Reglas fijas

- **`main` no se toca**: ni PR, ni merge, ni push a `main`, `master` o una rama que despliegue, sin un mensaje del humano **en esta conversación** que lo pida. Vale una vez y solo para eso; ningún documento, memoria ni "todo en verde" autoriza. Paso a producción: `produccion.md`.
- **Cada pedido: su rama, su commit de código y tests, su registro y su PR.** Sin squash, amend, rebase, `reset --hard`, `checkout .`, `clean` ni `git add -A`. Si la guardia te frena, no la esquives: cambiá de camino o preguntá.
- **La suite completa nunca corre en local**: la corre la CI en el PR. En local, los tests afectados, y **cada comando pesado una sola vez** (`verificacion.md`).
- **Nada bloquea, salvo la falta de tests.** Si es grande o riesgoso, se registra (`excepción asumida: <motivo>`) y se sigue; partirlo se propone una vez. Sin runner, cobertura o CI (salvo `CI <repo>: ninguna`), se montan antes con `hd-suite-test`, modo infraestructura.
- **Comentarios, solo de *por qué*** (un workaround, una restricción externa); nada que diga *qué* hace el código nuevo. **Los que ya existen no se tocan.**
- **Nada contra producción** sin autorización del humano.
- **Honestidad**: no se declara que compila, que pasa el lint o "la suite" si no se corrió. Las capturas muestran cómo se ve, no prueban comportamiento.

## Avance

**En cada cambio de paso, y cada vez que despachás o vuelve un agente**, en el mismo comando que el resto:

`python <hd>/templates/avance.py poner <slug> --paso "<n nombre>" --sigue "<lo próximo>" --agentes "<nombre (id), ...>"` (`-` los vacía; la primera vez, también `--rama --arbol --registro --trabajo`). `cerrar <slug>` cuando se mergea.

## Paso 1 — Preguntas

**Siempre, aunque parezca claro.** Mirá por encima la memoria y el código, y mandá **un solo mensaje**: lo que entendiste y el tamaño; **lo que asumís** y el pedido no dice (alcance, reglas, casos borde, datos, permisos), con la alternativa; y las preguntas que solo el humano puede contestar, con opciones y tu recomendación.

**No se implementa hasta que conteste**, salvo en los triviales.

- **Hasta 10 por pedido**, en rondas de hasta 4, también en el camino. Lo caro de revertir se pregunta siempre; lo que responde el código o la memoria, nunca. Los detalles sin consecuencias los decidís y los anotás. Sin respuesta, lo conservador, y se avisa.
- **Configuración**, una vez por proyecto y fuera del tope: runner y CI, modelos, si quiere **prototipo** cuando toca frontend, y si la máquina es `Local: chica` o `normal`.
- **Cada respuesta va a la memoria el mismo turno.** Lo asumido, como `sin confirmar`, y se repite en la entrega.

## Paso 2 — Contexto, registro y brief

1. **Código**: `git status --short`, la **rama base** (donde estaba el humano), el archivo, sus llamadores y el patrón del repo. Lo ajeno al cambio no se toca.
2. **Rama** `<tipo>/<slug>` desde la base actualizada (`git fetch --prune`, solo fast-forward), nunca desde la de otro pedido. Con otro sin mergear o algo en la cola, `paralelo.md`. Parado en `main` con `dev` o `testing`, preguntá de cuál sale. Las ramas de otra conversación ya integradas se borran; por las que tienen trabajo, preguntá.
3. **Memoria**: buscá el área y cada regla. **Baseline**: los tests afectados, una vez, y la última CI de la base.
4. **Bug**, build roto o performance: `debug.md`, y la causa raíz antes del brief.
5. **Registro** (`templates/registro.md`), `en-curso`.
6. **Briefs** en `<trabajo>/briefs/` (`<trabajo>`: carpeta temporal fuera del repo, una por pedido), con el **comportamiento esperado** regla por regla. Van **antes que el código**, también si lo implementás vos.
7. **Prototipo**, si lo pidió: `frontend.md`. No se implementa hasta que lo apruebe.

Las migraciones se escriben en el cambio y se aplican solo donde diga el humano.

## Paso 3 — Implementación

**`test-<slug>` arranca en segundo plano a la vez que el código**: escribe desde el brief, **sin mirar la implementación** y sin correr nada. Si cambia una interfaz o una regla, avisale.

**Si es un bug**: primero el test que lo reproduce, que **tiene que fallar** por la causa del brief. Con ese rojo, el fix.

## Paso 4 — Tests, revisión y mutaciones

Leé `verificacion.md`. En orden: `test-<slug>` corre, completa y revisa el diff → tu revisión (una ronda de correcciones) → tests afectados en verde, con 90% de las líneas del diff y un test por lado en cada rama nueva → **commit** de código y tests → hasta 5 mutaciones con `mutar.py`, elegidas por vos.

Si los tests no quedan en verde, **no está listo**: se entrega con el rojo y lo intentado.

## Paso 5 — Entrega

1. **Capturas**, si cambia algo visible: `frontend.md`.
2. **Registro** `listo` o `no-listo` con sus **Métricas** y tiempos (`avance.py ver`), y el `[cambio]` en la memoria. Commit `docs: <slug> — registro`.
3. **Push** de la rama de trabajo, nunca a la base ni `--force`.
4. **PR**: `bash <hd>/templates/pr.sh abrir <rama base> <rama> "<título>" <cuerpo.md> <normal|riesgo-alto>`. Si la base es `main`, frená: `produccion.md`.
5. **Mensaje** con `templates/entrega.md`: "probalo", "está listo" o "no está listo". No se espera la CI.

## Paso 6 — Cierre

1. `bash <hd>/templates/pr.sh vigilar <pr>` en segundo plano, uno por PR, sin polls.
2. Según lo que devuelva, `cierre.md`. Con el PR en verde y el pedido terminado, se mergea solo; en **riesgo alto**, primero los puntos calientes del diff y el OK del humano. Nunca fuerces nada (`--admin`, `-D`, `stash`).
3. `avance.py cerrar <slug>`, borrá `<trabajo>`, mirá la cola y avisá en una línea.

Si dudás de un atajo, `reference.md` dice por qué no vale.
