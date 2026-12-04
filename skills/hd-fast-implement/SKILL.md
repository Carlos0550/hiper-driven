---
name: hd-fast-implement
description: "Vía rápida de Hiper-driven (HD), fuera de la cadena de fases. Siempre trabaja en una rama nueva, creada desde la rama donde está parado el humano, y la pushea al entregar; nunca commitea ni pushea a la rama del humano, a la default ni a main/master. Usar cuando el humano pide un cambio directo sobre algo ya construido y quiere velocidad, no trazabilidad: renombrar, mover una pieza, ajustar un comportamiento, arreglar un bug, tocar una migración, sumar una dependencia o una feature que él decide asumir. Como hd-implement, va siempre de la mano de los tests: si el repo no tiene suite, primero se monta con hd-suite-test; después, el mismo agente hace el cambio, escribe los tests que lo cubren (cada test de 5 segundos como máximo) y corre en local solo los tests afectados; la suite completa nunca corre en local: la corre la CI en la nube al pushear la rama. Cinco pasos por cambio: preguntas cortas solo si el pedido es ambiguo, contexto, implementación, tests y entrega. No hay auditoría visual: el comportamiento lo cubren los tests. Cada cambio deja un registro en .hd/fast/ con qué se pidió, cuándo, por qué, qué riesgos tiene y qué vieron los tests. Nada bloquea: si el cambio es grande, riesgoso o son varios objetivos, se anota el riesgo y se sigue, porque la decisión es del humano."
---

# HD — Vía rápida: `/hd-fast-implement`

Esta skill **no es una fase de HD**. Es la vía rápida para cambiar algo que ya existe, cuando el humano quiere velocidad y no trazabilidad. El humano asume el riesgo de que acá hay mucha menos planificación.

Lo que **no** se resigna es la red de tests: un cambio rápido que rompe una regla de negocio no es rápido.

| Paso | Quién | Qué hace |
|---|---|---|
| **1. Preguntas cortas** | el agente | si el pedido es ambiguo, 1-2 preguntas sobre el porqué o el resultado buscado; y el runner o la CI, si faltan |
| **2. Contexto** | el agente | lee el código, las convenciones, git, la memoria y la suite; abre el registro; monta la suite o la CI con `hd-suite-test` si faltan |
| **3. Implementación** | el mismo agente, sin subagentes | hace el cambio en el árbol actual |
| **4. Tests** | el mismo agente | escribe los tests que cubren el cambio y corre los **tests afectados** |
| **5. Entrega** | el agente | commitea el registro, pushea (la CI corre la suite completa) y entrega "probalo", "está listo" o "no está listo" |

**La suite completa nunca corre en local.** Puede tardar de 20 a 50 minutos y tomar toda la máquina. En local corren los tests afectados; la suite completa la corre la CI cuando se pushea la rama (ver "La suite completa corre en la nube" en `hd-suite-test`).

**Sin subagentes.** El agente que corre la skill investiga, escribe el cambio y sus tests, corre los tests afectados, commitea y entrega. La única excepción es `hd-suite-test`, que si falta la suite trae sus propios agentes.

**Ningún comentario en el código ni en los tests.** Lo que haya que explicar va al registro. Si tocás un archivo con comentarios, los borrás en ese cambio (salvo directivas de herramienta, shebang y licencia) y lo anotás.

**Cada cambio tiene su commit y su registro.** El commit del cambio lleva el código **y sus tests**. No hay squash, amend ni rebase.

**No tiene**: spec, technical spec, planes, worktree, revisión ni auditoría visual. Sí tiene **rama de trabajo propia**, **tests** y **registro**. El comportamiento, también el de la interfaz, lo cubren los tests.

## Nada bloquea, salvo la falta de tests

Entra **cualquier cambio** sobre algo existente: chico o grande, de un archivo o de tres repos, un rename, un bug, una migración con backfill, una dependencia nueva, un ajuste de auth o pagos, una feature nueva, un rediseño.

**No hay puerta de entrada.** Si el cambio es grande, riesgoso o mezcla objetivos, no se frena: se **registra el riesgo** y se sigue. Una sola vez, sin insistir, podés ofrecer `hd-discovery` si el cambio pide contrato; si el humano dice que no, seguí y anotá `excepción asumida: <motivo>`.

Lo que no se negocia:

- **La suite.** Si el repo no tiene, se monta antes del cambio con `hd-suite-test`. La primera vía rápida en un repo sin suite tarda lo que tarde la suite: se avisa en una línea y se sigue. Si tiene suite pero no CI, `hd-suite-test` monta solo la CI.
- **La seguridad de ejecución.** No se aplican migraciones ni comandos contra producción sin que el humano lo autorice, y no se reescribe historia de git.

### Riesgos que se registran (no bloquean)

| Señal | Por qué importa |
|---|---|
| Migración destructiva o `UPDATE`/`INSERT` masivo | No hay vuelta atrás de los datos |
| Auth, permisos o pagos | Un error es un agujero, no un bug visual |
| Toca varios repos o módulos | El diff deja de revisarse de una vez |
| Dependencia nueva | Cambia el lockfile y el build de todos |
| Feature nueva o rediseño | Se decidió sin spec ni prototipo |
| Deploy, secretos, CI o generados | Riesgo operativo, no de código |
| Árbol inestable (HD a medio consolidar, merge o rebase en curso) | El commit puede mezclar trabajo ajeno |
| La suite tenía rojos antes del cambio | Un rojo nuevo puede esconderse entre los viejos |
| El repo no tiene CI | La suite completa no corre en ningún lado: solo los tests afectados ven el cambio |

## Paso 1 — Preguntas cortas

Preguntá **solo si el pedido es demasiado ambiguo**, y solo para entender **por qué** quiere el cambio, **qué quiere lograr** o **qué pasa en el caso borde** que el pedido no cubre. Una o dos preguntas, en un mismo mensaje.

- No preguntes lo que el código responde: eso es el Paso 2.
- No preguntes detalles de implementación: los decidís vos.
- Si el pedido ya dice qué y para qué, **no preguntes nada**.
- Si el humano dice "no sé", elegí la opción conservadora y anotalo en el registro.
- **Si el repo no tiene suite** (lo ves con un vistazo rápido al repo o en la memoria) y la memoria no tiene el runner decidido, sumá en el mismo mensaje la pregunta del runner de `hd-suite-test`: las opciones que encajan, cuál recomendás y por qué.
- **Si el repo no tiene CI** que corra la suite y la memoria no tiene la decisión, sumá la pregunta de la CI de `hd-suite-test`: GitHub Actions recomendado, por ser el más barato, y las alternativas que encajen.

## Paso 2 — Contexto y suite

Es el paso que evita romper algo. Antes de editar:

1. **Código y repos**: `git status --short`, `HEAD` y la rama donde está parado el humano (la **rama base**). El archivo que vas a tocar, sus llamadores, el patrón que ya usa el repo y las convenciones. Si hay archivos modificados que no son del cambio, no los tocás ni los commiteás.
2. **Rama de trabajo (siempre, antes de cualquier commit)**: el cambio nunca va sobre la rama del humano. El primer cambio de la conversación crea `hd-fast/<slug>` desde la rama base (`git switch -c hd-fast/<slug>`); los cambios siguientes de la misma conversación van en esa misma rama, salvo que el humano pida otra. Los archivos modificados que no son del pedido viajan en el árbol pero no se commitean. Anotá la rama y su base en el registro.
3. **Memoria**: si existe `.hd/memory.md`, leela para no contradecir decisiones ya tomadas. La vía rápida la **lee**; solo escribe en ella el runner, la CI decidida y el estado de la suite, si los monta acá.
4. **Suite**:
   - **Si existe**: runner, comando de tests afectados, CI y dónde viven los tests del área que vas a tocar. Para el **baseline**, corré **solo los tests afectados** por los archivos que vas a tocar (qué estaba rojo antes en esa zona) y leé la última corrida de la CI en la rama base (`gh run list --branch <rama base> -L 1`), si hay. Anotá los dos en el registro. **No corras la suite completa.**
   - **Si no existe**, está por debajo del 90% o no hay CI: **cargá `hd-suite-test`** con el runner y la CI decididos, ejecutala completa y recién después seguí. Si `hd-suite-test` frena sin llegar al 90%, se registra el riesgo y se sigue con la suite que haya: el humano ya eligió la vía rápida.
5. **Migraciones**: cómo se generan y dónde se aplican. Las escribís vos; se aplican solo donde el humano diga.
6. **Abrí el registro antes de editar**: `.hd/fast/<YYYY-MM-DD-HHmm>-<slug>.md` y una fila en `.hd/fast/index.md` (fecha | cambio | commit | riesgo | tests).

```md
# <slug>

**Fecha**: <YYYY-MM-DD HH:mm> (<zona>)
**Pedido**: <lo que dijo el humano, en sus palabras>
**Por qué**: <el objetivo o el motivo; si no lo dijo, lo que se infiere>
**Alcance**: <archivos, módulos o repos>
**Riesgo**: bajo | medio | alto — <motivos de la tabla>
**Decisión**: vía rápida por pedido directo del humano
**Rama**: hd-fast/<slug> (desde <rama base> @ <sha>) — push: ok | sin remote | falló (<motivo>)
**Excepción asumida**: <si el cambio es grande o riesgoso, decilo acá>
**Suite**: existía (<runner>, baseline de afectados <verdes>/<total>, CI de la base <run> <verde | n rojos | sin corridas | sin CI>) | montada con hd-suite-test (<sha>)
**Tests**: <archivos de test nuevos o modificados> — <qué reglas cubren>
**Tests afectados después**: <verdes>/<total>, cobertura de lo tocado <n>%, test más lento <s>
**Suite completa (CI)**: <link> — en curso | verde | roja (<tests>) | sin CI
**Resultado**: <qué quedó hecho y qué no>
```

Si `.hd/` está ignorado por git, el registro se escribe igual y se avisa que queda local.

## Paso 3 — Implementar el cambio

**El cambio lo escribe el mismo agente que corre la skill**, en el árbol actual y sin worktree.

Antes de editar, dejá en el registro el alcance con la precisión de un brief: el pedido y su porqué, la **lista exacta de archivos** de código y de test que vas a tocar, el patrón a seguir y los límites (un solo objetivo, sin refactors colados).

Si el cambio es un bug, investigá la causa raíz con `hd-debug` antes de tocar nada, y **escribí primero el test que reproduce el bug**: tiene que fallar antes del fix y pasar después.

Al terminar: `git status --short` y `git diff -- <rutas>`. Releé tu propio diff con ojo de revisor: que sea exactamente el del pedido, sin restos de debug ni cambios fuera del alcance.

## Paso 4 — Tests

El cambio **no se commitea sin sus tests**.

1. **Escribí los tests que cubren el cambio**, con las reglas de `hd-suite-test`:
   - cada rama nueva o modificada (`if`, `case`, guard, `catch`, error) tiene un test que la recorre y verifica su resultado;
   - el esperado sale **del pedido del humano**, no de lo que el código devuelve;
   - un test por comportamiento; los casos de una misma regla, parametrizados;
   - **3 segundos de objetivo, 5 de tope** por test; sin red real, sin `sleep`, sin reloj real; se mockea el borde, no la unidad;
   - asserts que muerden; sin comentarios.
2. **Si el cambio rompe un test existente**, preguntate primero si el test protegía una regla que el pedido cambia a propósito. Si es así, actualizalo y anotalo en el registro como **comportamiento cambiado a pedido**. Si no, el que está mal es tu cambio: corregilo.
3. **Corré los tests afectados**, con cobertura y duraciones: los del cambio, los que cubren los archivos que tocaste y los de sus consumidores directos (el `Tests afectados:` de la suite). **Nunca la suite completa**: esa la corre la CI al pushear. Tiene que quedar:
   - **verde**, salvo los rojos del baseline con la misma firma;
   - **cobertura de 90% o más de líneas y ramas** sobre los archivos que tocaste;
   - **ningún test por encima de 5 s**.
4. **Commit**: stageá **solo** las rutas del cambio y sus tests (nunca `git add -A`), con la convención del repo o `hd-fast: <resumen>`, y anotá el SHA en el registro. Nunca `amend`, `squash`, `rebase`, `reset --hard`, `checkout .` ni `clean`.

Si no lográs dejar los tests afectados en verde, **no se declara listo**: se entrega "no está listo" con el test rojo y lo que intentaste. El humano decide si se sigue por esta vía o se pasa a HD.

## Paso 5 — Entregar

Antes de decir nada: completá el registro (commit, tests, suite después, riesgos), commitealo (`hd-fast: <slug> — registro`) y actualizá la fila del índice.

Después, **push de la rama de trabajo**: `git push --set-upstream <remote> hd-fast/<slug>`. Es automático y es el único push de esta vía: nunca a la rama base, a la default ni a `main` o `master`, y nunca `--force`. Si no hay remote o el push falla, se anota y se entrega igual. **Te quedás parado en `hd-fast/<slug>`**: el humano ve el cambio en `git log` y decide cuándo integrarlo a su rama.

**El push dispara la CI, que corre la suite completa.** No esperes su resultado para entregar: anotá el link de la corrida (`gh run list --branch hd-fast/<slug> -L 1`) en el registro y en la entrega; ese run es el veredicto de la suite completa. Si el humano pide esperarla, `gh run watch <id> --exit-status`, sin poll corto. Si sale roja, el rojo es del cambio hasta que se demuestre lo contrario: corré ese test puntual en local sobre la rama base para saber si es previo.

Tres formas, según el cambio:

- **"Probalo"**: pasos exactos para que el humano lo valide (qué abrir, qué clickear, qué caso raro probar).
- **"Está listo"**: el cambio es trivial o autoexplicativo y los tests afectados lo cubren. La suite completa queda en manos de la CI, con su link.
- **"No está listo"**: los tests afectados quedaron rojos. Se entrega el test rojo, su salida y lo que intentaste.

**Honestidad**: no declares que compila ni que pasa el lint si no lo corriste; no digas "probado en el navegador": la vía rápida no lo abre, lo verifican los tests. No digas "pasa la suite": en local corriste los afectados, y la suite completa es lo que diga la CI. Los tests que corriste: su salida va tal cual.

```
**Cambio**: <2-3 líneas de qué se hizo y por qué>
**Rama**: hd-fast/<slug> (desde <rama base>) — push <ok | sin remote | falló>
**Commit**: <sha> — <mensaje>
**Archivos**: <código y tests, por repo>
**Riesgo**: <bajo/medio/alto + el motivo que importa>
**Tests**: <n> nuevos/modificados — afectados <verdes>/<total> — cobertura de lo tocado <n>% — test más lento <s>
**Suite completa (CI)**: <link> — en curso | verde | roja (<tests>) | sin CI
**Para probar**: <pasos exactos> | nada que probar
**Registro**: .hd/fast/<archivo>.md
**No verifiqué**: <lo que no corriste o no probaste>
```

## Varios pedidos a la vez

- **Un cambio a la vez en el árbol.** Si el humano pide otro mientras uno está en curso, terminás y commiteás el actual (con sus tests) y después arrancás el nuevo.
- **Un commit de código y tests, y un registro, por cambio.**
- **Una rama por conversación**: los cambios de la misma conversación se apilan en la `hd-fast/<slug>` del primero, cada uno con sus commits.

## Relación con las otras skills

| Skill | Relación |
|---|---|
| `hd-suite-test` | Si el repo no tiene suite o CI, se montan antes del cambio. Sus reglas de tests, y la de qué corre en local y qué en la CI, son las de esta vía. |
| `hd-discovery` | Se ofrece una sola vez si el cambio pide contrato. El humano decide. |
| `hd-implement` | No se usa acá. HD no invoca la vía rápida. |
| `hd-review` | No se usa acá: la vía rápida no tiene revisión. |
| `hd-close` | Conserva los commits `hd-fast: ...` y los lista; si hay cambios fast posteriores a la revisión, corre los checks y los tests afectados, y espera la CI antes de cerrar. |
| `hd-debug` | Para bugs: causa raíz primero, test que reproduce y después el fix. |

## Racionalizaciones comunes (y su realidad)

| Excusa | Realidad |
|---|---|
| "Es vía rápida, los tests los salteo" | La vía rápida resigna planificación, no la red de tests. Sin tests, el próximo cambio rompe este sin que nadie se entere. |
| "El repo no tiene suite, para un cambio chico no vale la pena" | Se monta igual, una vez: el humano lo sabe y lo asume. Los cambios siguientes ya la tienen. |
| "El test lo escribo mirando lo que devuelve el código" | El esperado sale del pedido. Si copiás lo que devuelve, el test certifica lo que haya, bug incluido. |
| "Un test con un loop de veinte llamadas cubre todo" | Y tarda minutos. Parametrizá: cada caso, su test, con 5 s de tope. |
| "Rompí un test viejo, lo borro" | Si protegía una regla que el pedido cambia, se actualiza y se anota. Si no, el que está mal es el cambio. |
| "Toqué la interfaz, lo pruebo en el navegador" | No hay auditoría visual. El comportamiento lo cubren los tests: si una regla de la interfaz no tiene test, lo que falta es el test. |
| "Delego el cambio a un subagente para ir más rápido" | En la vía rápida el trabajo lo hace el mismo agente. |
| "El cambio es grande, lo derivo a HD" | No lo decidís vos. Se ofrece una vez y se registra el riesgo. |
| "Commiteo el código ahora y los tests después" | El commit del cambio lleva sus tests. |
| "La suite tenía rojos antes, uno más no se nota" | Por eso se toma el baseline: un rojo nuevo es tuyo. |
| "Corro la suite completa una vez, para estar seguro" | Son 20 a 50 minutos con la máquina tomada. En local, los afectados; la suite completa, en la CI. |
| "Espero la CI antes de entregar" | No hace falta: se entrega con el link del run, que es el veredicto de la suite completa. Solo se espera si el humano lo pide. |
| "No hace falta registrar, está en el chat" | El chat se pierde. El registro dice qué se pidió, por qué y con qué riesgo. |
| "Ya estoy en dev, commiteo directo ahí" | El cambio va en `hd-fast/<slug>`, creada desde dev. Dev queda intacta hasta que el humano decida integrarlo. |
