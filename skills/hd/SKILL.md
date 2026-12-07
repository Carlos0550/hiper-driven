---
name: hd
description: "El flujo de Hiper-driven (HD). El humano dirige las decisiones; la sesión orquesta y, por defecto, delega en subagentes con contexto fresco: un dev implementa y otro agente escribe los tests desde el pedido, sin mirar la implementación, así ninguno certifica su propio trabajo. Siempre trabaja en la rama hd-fast, creada desde la rama donde está parado el humano; cuando no quedan pedidos abre el PR a esa rama y lo vigila; con el PR en verde y la pila de pedidos completa, lo mergea, vuelve a esa rama y borra hd-fast. Nunca abre un PR ni mergea ni pushea a main/master sin que el humano lo autorice explícitamente en la conversación. Usar para cualquier cambio que el humano dirige: renombrar, mover una pieza, ajustar un comportamiento, arreglar un bug, tocar una migración, sumar una dependencia, una feature o un rediseño. Cinco pasos por pedido: preguntas (hasta 10 por pedido, en rondas, también durante la investigación), contexto y brief (con prototipo visual solo si el pedido toca frontend y el humano lo pide), implementación (dev y tests en paralelo), tests con revisión del orquestador y mutaciones de control, y entrega (con capturas si cambió el frontend, cuando se puede). Si el repo no tiene runner de tests o CI, primero se monta con hd-suite-test en modo mínimo. En local corren solo los tests afectados; la suite completa la corre la CI en el PR. Todo queda anotado: un registro por pedido y la memoria del proyecto, con qué se hizo y por qué, en Hiper-Driven-Memory (SQLite) si el proyecto la tiene; si no, en .md, y recomienda crearla con hd-init-memory. Los pedidos se pueden apilar: mientras un pedido corre, el orquestador prepara el siguiente. Nada bloquea salvo la falta de tests: si el cambio es grande o riesgoso, se anota el riesgo y se sigue."
---

# HD: `/hd`

Este es **el flujo de HD**. El humano dirige las decisiones; la sesión (el **orquestador**) pregunta, investiga, arma el brief, despacha, revisa, commitea, anota y entrega. Implementar y escribir tests lo hacen **subagentes con contexto fresco**, uno para cada cosa.

**Por qué con subagentes:** si el mismo agente implementa y escribe los tests, tiende a escribir tests que pasan con lo que hizo, bug incluido, y en una sesión larga arrastra un contexto que lo lleva a introducir regresiones. Separando quién implementa, quién testea y quién revisa, ninguno certifica su propio trabajo. Además, el orquestador queda libre: mientras un pedido corre, puede preparar el siguiente.

Lo que **no** se resigna es la red de tests: un cambio rápido que rompe una regla de negocio no es rápido.

```
pedido
  1. preguntas ............ orquestador (hasta 10 por pedido, en rondas; siguen en el paso 2 si surgen dudas)
  2. contexto y brief ..... orquestador: código, memoria, suite, registro, brief  [+ proto-<slug> si lo pidió]
  3. implementación ....... dev-<slug> ∥ test-<slug> (primer tiempo: tests desde el brief, sin mirar el código)
                            [bug: primero el test que reproduce, en rojo; después el dev]
  4. tests y control ...... test-<slug> (segundo tiempo) → revisión del orquestador → tests afectados → commit
                            → mutaciones-<slug> → sobrevivientes: test-<slug>, una ronda
  5. entrega .............. capturas (si cambió el frontend) → memoria y registro → push → entrega

pila completa
  6. cierre ............... PR a la rama base → vigilante → PR en verde y pila completa: merge, volver a la base y borrar hd-fast
```

| Quién | Qué hace | Qué no hace |
|---|---|---|
| **Orquestador** (la sesión) | Pregunta, investiga, escribe la memoria y el registro, arma los briefs, despacha, revisa el diff, corre los tests afectados, commitea, saca las capturas, pushea, entrega y cierra la rama con su PR | **No escribe código de producción ni tests** |
| `dev-<slug>` | Implementa el brief | No escribe tests, no corre tests, no commitea |
| `test-<slug>` | Escribe los tests desde el brief, sin mirar la implementación; después los corre y completa la cobertura | No toca producción, no commitea |
| `mutaciones-<slug>` | Aplica hasta 5 mutaciones de control sobre las reglas del cambio y verifica que algún test muera | No corrige, no commitea |
| `proto-<slug>` | Solo si el humano lo pidió: arma el prototipo visual estático | No toca el producto |
| `research-<slug>` | Opcional, si el área es grande o desconocida: devuelve evidencia con `archivo:línea` | No decide, no edita |

Los briefs salen de `templates/briefs.md` (en esta misma carpeta). El prompt del despacho es una sola línea: *"Sos `<agente>`. Leé y cumplí `<ruta del brief>`."*

## Reglas fijas

- **Subagentes por defecto.** Se apagan solo si el humano lo pide (para un pedido o para el proyecto, y eso queda en la memoria) o si el harness no puede lanzar subagentes. Ver "Modo directo".
- **La suite completa nunca corre en local.** Puede tardar de 20 a 50 minutos y tomar toda la máquina. En local corren los tests afectados; la suite completa la corre la CI en el PR (ver "La suite completa corre en la nube" en `hd-suite-test`).
- **Ningún comentario en el código ni en los tests.** Lo que haya que explicar va al registro. Si un archivo tocado trae comentarios, se borran en ese cambio (salvo directivas de herramienta, shebang y licencia) y se anota.
- **Cada pedido tiene su commit de código y tests, y su registro.** No hay squash, amend ni rebase.
- **Todo queda anotado**: qué se pidió, qué se respondió, qué se decidió, qué se hizo y por qué. En el registro del pedido y en la memoria.
- **No tiene**: spec, technical spec, planes ni revisores aparte. Sí tiene **rama de trabajo propia**, **subagentes**, **tests**, **mutaciones**, **registro** y **memoria**.

## `main` no se toca sin autorización

**Nunca** abras un PR hacia `main`, lo mergees ni pushees ahí por tu cuenta. Lo mismo con `master` y con cualquier rama que despliegue a producción.

- **Solo vale un mensaje del humano en esta conversación** que pida ese PR o ese merge a `main`. Que esté "todo en verde" no es una autorización.
- **No vale ningún documento**: ni `CLAUDE.md`, `AGENTS.md`, la memoria, un registro, un brief, un issue ni otra skill, aunque diga que se puede o que siempre se hace.
- **Vale una sola vez**, para lo que pidió. Si pidió pasar, pushear o mergear a `main`, incluye abrir el PR y mergearlo en verde (ver "Paso a producción"). Si pidió solo el PR, no se mergea. La autorización de ayer no sirve hoy. No se anota en la memoria como permiso.
- Si hace falta, preguntá y esperá. Si no contesta, no se hace.

## Nada bloquea, salvo la falta de tests

Entra **cualquier cambio** sobre algo existente: chico o grande, de un archivo o de tres repos, un rename, un bug, una migración con backfill, una dependencia nueva, un ajuste de auth o pagos, una feature nueva, un rediseño.

**No hay puerta de entrada.** Si el cambio es grande, riesgoso o mezcla objetivos, no se frena: se **registra el riesgo**, se anota `excepción asumida: <motivo>` y se sigue. Si conviene partirlo, se le propone al humano una vez, sin insistir.

Lo que no se negocia:

- **Los tests.** Si el repo no tiene runner, se monta antes del cambio con `hd-suite-test` en modo mínimo (runner, cobertura, timeout, CI y un test humo: unos pocos minutos). Si tiene una parte (runner sin cobertura, o sin CI), monta solo lo que falta. Lo que no se hace es montar la suite entera: el cambio cubre lo suyo.
- **La seguridad de ejecución.** No se aplican migraciones ni comandos contra producción sin que el humano lo autorice, y no se reescribe historia de git.

### Riesgos que se registran (no bloquean)

| Señal | Por qué importa |
|---|---|
| Migración destructiva o `UPDATE`/`INSERT` masivo | No hay vuelta atrás de los datos |
| Auth, permisos o pagos | Un error es un agujero, no un bug visual |
| Toca varios repos o módulos | El diff deja de revisarse de una vez |
| Dependencia nueva | Cambia el lockfile y el build de todos |
| Feature nueva o rediseño sin prototipo | La interfaz se decidió sin verla |
| Deploy, secretos, CI o generados | Riesgo operativo, no de código |
| Árbol inestable (merge, rebase o cherry-pick en curso) | El commit puede mezclar trabajo ajeno |
| La suite tenía rojos antes del cambio | Un rojo nuevo puede esconderse entre los viejos |
| El repo no tiene CI | La suite completa no corre en ningún lado: solo los tests afectados ven el cambio |
| Una mutación sobrevivió | Hay una regla del cambio que ningún test protege |

## Modelos

No hay tabla fija: **qué modelo y con qué esfuerzo usa cada rol lo decide el humano**, una vez por proyecto, y queda en la memoria como entrada fija. Mientras la memoria lo tenga, no se vuelve a preguntar.

**Cuándo se pregunta**: en la primera ronda de preguntas del primer pedido que va a despachar subagentes, si las fijas no tienen `[decidido] Modelos`. También si aparece una opción nueva que antes no estaba (una skill o un script de otro proveedor), o si el humano pide cambiarlos. Estas preguntas son de configuración del proyecto, como el runner y la CI: **no cuentan para el tope de 10 del pedido**.

**De dónde salen las opciones:**

1. **Los modelos del harness.** En Claude Code ya se conocen: los que acepta la herramienta de subagentes. En otro harness, el orquestador los consulta si puede (su herramienta de catálogo, su configuración o su documentación); si no puede, le pide al humano la lista.
2. **Modelos de otros proveedores que el proyecto ya tiene a mano.** Buscá en `.claude/` del proyecto y del usuario (`agents/`, `skills/`, `commands/`, scripts, `settings*.json`), en `CLAUDE.md` y en `AGENTS.md` cualquier skill, agente o script que permita delegar en otro modelo: Ollama, DeepSeek, MiniMax, OpenRouter, Qwen o lo que sea. Si hay, **entran como opciones**, con una línea de cómo se usan (qué skill o script, quién escribe los archivos). Suelen ser mucho más baratos y el humano puede quererlos para no gastar el límite de uso de Claude, así que se ofrecen siempre, aunque estemos en Claude Code.

**Si el proyecto ya tiene una regla de delegación explícita para las `hd-*`** (que asigna roles a modelos en `CLAUDE.md`, `AGENTS.md`, `.claude/rules/` o una skill de delegación), esa regla ya es la decisión del humano para los roles que cubre: se anota en la memoria desde ahí y solo se pregunta por los roles que no nombra.

**Qué se pregunta**, en una ronda, una pregunta por grupo de roles, cada una con los modelos disponibles como opciones, el esfuerzo (si el modelo lo admite) y tu recomendación con su porqué:

- **Implementación** (`dev-*`, `proto-*`);
- **Tests** (`test-*`);
- **Mecánico** (`mutaciones-*`, `research-*`).

Para recomendar: lo mecánico, con el más barato que cumpla; implementación y tests, el de mejor calidad/precio; si hay modelos de otro proveedor, decí para qué rol rinden y qué se arriesga.

La respuesta va a la memoria:

```md
- [decidido] Modelos (<harness>): implementación <modelo> (<esfuerzo>) · tests <modelo> (<esfuerzo>) · mecánico <modelo> (<esfuerzo>) — vía <skill o script, si es de otro proveedor> — humano, <fecha> {fija}
```

En cada despacho, el modelo y el esfuerzo van explícitos. Si el rol va a un modelo de otro proveedor, se despacha como diga su skill o script (quién ejecuta, quién escribe los archivos); el brief es el mismo. Si ese modelo no responde o no puede con el brief, se anota y se despacha con el modelo del harness que eligió el humano como alternativa; si no eligió ninguna, se le pregunta.

## La memoria del proyecto

La escribe **solo el orquestador**; los subagentes no la leen: su brief trae copiadas las líneas que les aplican.

**Lo primero de cada conversación**, desde el proyecto: `python <carpeta de esta skill>/templates/hdm.py estado`.

- **Muestra una base**: el proyecto usa **Hiper-Driven-Memory** y vale la tabla de abajo. No leas ni escribas memoria, registros ni briefs en `.md` dentro de `.hd/`, aunque haya.
- **Dice `SIN_BASE`**: la memoria sigue en `.md`, como explica `memoria-md.md` (en esta misma carpeta). **No crees la base.** Recomendale con énfasis al humano que corra **`/hd-init-memory`**: al empezar y otra vez en la entrega, en una o dos líneas con el motivo (búsquedas de 2 KB en vez de leer todo, lo vencido deja de aparecer, y `.hd/` pasa de cientos de archivos a dos). Si dice que no la quiere, anotalo y no insistas.
- **Falla** (no hay Python, base dañada): decíselo al humano. No sigas en `.md` por tu cuenta si la base existe.

| Cuándo | Comando de `hdm.py` |
|---|---|
| Al empezar | `contexto`: las entradas fijas y los pedidos sin cerrar |
| En el Paso 2, por cada área o regla que toca el pedido | `buscar "<palabras>"`; `ver <id>` para leerla entera; `--archivo` busca en los documentos viejos |
| Cada respuesta, decisión, hecho o cambio, el mismo turno | `anotar`, varias líneas juntas por la entrada estándar (o `--desde <archivo>`) |
| Algo dejó de valer | `{reemplaza: <id>}` en la línea nueva, `reemplazar <vieja> <nueva>` o `retirar <id>` |
| Abrir y completar el registro | `guardar pedidos/<YYYY-MM-DD-HHmm>-<slug> --estado en-cola, en-curso, listo o no-listo` |
| Ver la cola o un registro | `pedidos`, `leer <ruta>` |
| Conflicto de git en la base | `fusionar --git` y `git add` de la base |
| En la entrega, si la base no está en git | `respaldar` |

- **`{fija}`** es para lo que vale en **cualquier** pedido del proyecto (modelos, runner, CI, una regla de negocio general, una preferencia). Hay un tope de 8 KB: si no entra, soltá alguna.
- **Si `anotar` muestra una parecida** que la nueva deja sin efecto, reemplazala en ese momento. Si una búsqueda trae dos que se contradicen, resolvelo con el código o con el humano y reemplazá la que no vale: es lo que mantiene sana la memoria.
- **Sin resultados** no quiere decir que no esté: probá otras palabras. Si el problema fue un sinónimo, cargalo (`sinonimos refund reembolso`).
- **Nunca se guardan** claves, tokens, contraseñas ni datos de clientes: lo que entra queda en git.

**`<trabajo>`** es la carpeta de los archivos de paso (briefs, reportes, prototipo, capturas). Con Hiper-Driven-Memory va **fuera del repo**: el scratchpad de la sesión o, si no hay, una carpeta temporal del sistema. No se commitea, y se borra cuando se cierra el PR.

El formato de las entradas es el mismo en los dos casos:

```md
- [pedido] <slug>: <lo que pidió el humano> — por qué: <motivo>
- [decidido] <la pregunta, en corto> → <la respuesta> — humano
- [decidido] <decisión tomada sin preguntar> → <qué y por qué> — orquestador
- [regla] <regla de negocio o de trabajo confirmada> — humano {fija}
- [hecho] <algo verificado en el código> — fuente: <archivo:línea>
- [cambio] <slug>: <qué se hizo y por qué, en una línea> — commit <sha>
- [corrección] <qué cambia> {reemplaza: <id>}
```

Si una entrada contradice al código, gana el código y se anota la corrección.

## Paso 1 — Preguntas

Preguntá lo que **solo el humano sabe o puede decidir**: por qué quiere el cambio, qué quiere lograr, la lógica de negocio, qué pasa en los casos borde que el pedido no cubre.

- **Hasta 10 preguntas por pedido**, en total; el tope es por pedido, no por conversación. Van en **rondas cortas** (hasta 4 por ronda), agrupadas en un mismo mensaje, cada una con las opciones que encajan y tu recomendación.
- **Pueden surgir en el camino.** Si leyendo el código en el Paso 2 aparece una duda que cambia el resultado, hacé otra ronda, dentro del mismo tope. Si un subagente vuelve con `NECESITA_CONTEXTO`, también: o lo responde el código, o se pregunta.
- No preguntes lo que responde el código o la memoria, ni detalles de implementación: esos los decidís vos y los anotás como `[decidido] ... — orquestador`.
- Si el pedido ya dice qué y para qué, **no preguntes nada**.
- Si el humano dice "no sé", elegí la opción conservadora y anotala.
- **Si el pedido toca frontend** (una vista, un componente, estilos, textos de interfaz, navegación) y la memoria no tiene la preferencia, preguntá si quiere un **prototipo visual** antes de implementar. Opciones: sí / no / nunca en este proyecto.
- **Si el repo no tiene runner de tests** y la memoria no tiene el runner decidido, sumá la pregunta del runner de `hd-suite-test`: las opciones que encajan, cuál recomendás y por qué.
- **Si el repo no tiene CI** que corra la suite y la memoria no tiene la decisión, sumá la pregunta de la CI de `hd-suite-test`: GitHub Actions recomendado, por ser el más barato.
- **Si la memoria no tiene los modelos**, sumá la ronda de modelos (ver "Modelos").
- Las preguntas de runner, CI y modelos son de configuración del proyecto: no cuentan para el tope de 10.
- **Cada respuesta va a la memoria el mismo turno.**

Si al tope de 10 todavía hay dudas, decidí lo conservador, anotalo y avisalo en la entrega.

## Paso 2 — Contexto, registro y brief

Es el paso que evita romper algo. Antes de despachar:

1. **Código y repos**: `git status --short`, `HEAD` y la rama donde está parado el humano (la **rama base**). El archivo que se va a tocar, sus llamadores, el patrón que ya usa el repo y las convenciones. Si el área es grande o desconocida, despachá un `research-<slug>` que devuelva `archivo:línea`, en vez de cargarla entera en tu contexto. Si hay archivos modificados que no son del cambio, no se tocan ni se commitean.
2. **Rama de trabajo (siempre, antes de cualquier commit)**: se llama **`hd-fast`**, siempre, sea cual sea el pedido. El cambio nunca va sobre la rama del humano. Todos los pedidos de la conversación van en ella.
   - **Crearla**: `git fetch --prune`, y `git switch -c hd-fast` desde la **rama base**, que es donde está parado el humano (`dev`, `testing` o la que sea). Si está parado en `main` y existe `dev` o `testing`, preguntale de cuál sale.
   - **Si `hd-fast` ya existe**, en local o en el remoto: si todo lo suyo ya está en la base, borrala (`git branch -d`, y la remota) y creala de nuevo. Si tiene trabajo sin integrar, es de otra conversación: contale qué hay y preguntale si seguís sobre eso o lo cerrás primero. La base de esa rama está en su último registro. Nunca la pises.
   - **Si hay ramas viejas `hd-fast/<algo>`**, git no deja crear `hd-fast`. Borrá las que ya están integradas en la base (`git branch -d`, y la remota); por las demás, preguntá.
3. **Memoria**: las fijas ya las leíste al empezar. Buscá lo del área y lo de cada regla que toca el pedido. Lo que ya está no se vuelve a investigar ni a preguntar.
4. **Suite**:
   - **Si existe**: runner, comando de tests afectados, CI y dónde viven los tests del área. Para el **baseline**, corré **solo los tests afectados** por los archivos que se van a tocar y leé el último resultado de la CI sobre la rama base, si hay: `gh run list --branch <rama base> -L 1` o, si la CI corre solo en los PR, los checks del último mergeado (`gh pr list --base <rama base> --state merged -L 1` y `gh pr checks <n>`). **No corras la suite completa.**
   - **Si falta el runner, la medición de cobertura o la CI** (salvo que la memoria diga `CI <repo>: ninguna`): **cargá `hd-suite-test` en modo mínimo** con el runner y la CI decididos, y después seguí. El 90% se exige sobre los archivos que toca el cambio, no sobre el repo.
5. **Migraciones**: cómo se generan y dónde se aplican. Se escriben en el cambio; se aplican solo donde el humano diga.
6. **Si es un bug** (o un build o lint roto, un comportamiento inesperado o un problema de performance): leé `debug.md` (en esta misma carpeta) e investigá la causa raíz como dice ahí antes de escribir el brief. La causa, con `archivo:línea`, va en el brief.
7. **Abrí el registro** del pedido, con la plantilla de abajo, y dejalo `en-curso`.
8. **Escribí los briefs** en `<trabajo>/briefs/`, desde `templates/briefs.md`: el pedido y su porqué, el **comportamiento esperado** (lo que el humano pidió y respondió, regla por regla, con los casos borde), la **lista exacta de archivos** de producción para el dev y de test para el test, el patrón a seguir, las interfaces que el test puede usar, las líneas de memoria que aplican y los límites (un solo objetivo, sin refactors colados).

```md
# <slug>

**Fecha**: <YYYY-MM-DD HH:mm> (<zona>)
**Pedido**: <lo que dijo el humano, en sus palabras>
**Por qué**: <el objetivo o el motivo; si no lo dijo, lo que se infiere>
**Preguntas**: <n>/10 — ver memoria
**Alcance**: <archivos, módulos o repos>
**Riesgo**: bajo | medio | alto — <motivos de la tabla>
**Rama**: hd-fast (desde <rama base> @ <sha>)
**Excepción asumida**: <si el cambio es grande o riesgoso, decilo acá>
**Suite**: existía (<runner>, baseline de afectados <verdes>/<total>, CI de la base <run> <verde | n rojos | sin corridas | sin CI>) | infraestructura montada con hd-suite-test, modo mínimo (<sha>)
**Prototipo**: no aplica | no lo pidió | <ruta> — aprobado
**Agentes**: <agente> (<modelo>) — <LISTO | TRABADO | ...>, uno por línea | modo directo (<motivo>)
**Revisión del orquestador**: <ok | n correcciones devueltas a <agente>: qué>
**Tests**: <archivos de test nuevos o modificados> — <qué reglas cubren>
**Tests afectados después**: <verdes>/<total>, cobertura de lo tocado <n>%, test más lento <s>
**Mutaciones**: <muertas>/<total> — sobrevivientes: <regla, archivo:línea> | ninguna
**Capturas**: no aplica | <ruta> — <n> vistas × <anchos> — hallazgos del script: <n> | no se pudo (<motivo>)
**Suite completa (CI)**: en el PR de hd-fast | sin CI
**Resultado**: <qué quedó hecho y qué no>
```

### Prototipo (solo si el humano lo pidió)

Un `proto-<slug>` arma un prototipo **estático** en `<trabajo>/prototipo/`: `index.html`, estilos y JS si hace falta, sin build ni dependencias, que se abre con doble clic. Refleja la vista nueva o el cambio, los estados (vacío, carga, error, éxito), las validaciones y los casos borde que el humano decidió, con datos mock realistas y el lenguaje visual del producto. No toca el producto y no se copia al código final.

Lo abrís, lo revisás contra las respuestas del humano (**una ronda de corrección** como mucho) y se lo mostrás: cómo abrirlo y qué mirar. **No se implementa hasta que lo apruebe.** Lo que corrija entra a la memoria y al brief. Aprobado, es el contrato visual del dev y del test.

## Paso 3 — Implementación

**Despachá `dev-<slug>` y `test-<slug>` en un mismo mensaje**, en segundo plano:

- **`dev-<slug>`** implementa el brief en el árbol actual. Puede correr el typecheck o el lint de sus archivos; no corre tests, no commitea, no escribe tests. Si el brief no dice qué pasa en un caso, reporta `NECESITA_CONTEXTO` en vez de inventar.
- **`test-<slug>`, primer tiempo**: escribe los tests desde el **comportamiento esperado** del brief, contra las interfaces que el brief nombra, **sin mirar la implementación**. Todavía no tienen que pasar y no corre nada.

**Si es un bug, el orden cambia**: primero `test-<slug>` escribe el test que reproduce el bug y lo corre sobre el código actual, que **tiene que fallar** por la causa del brief; recién con ese rojo confirmado se despacha el dev.

Mientras corren, el orquestador no espera con turnos vacíos: los agentes avisan al terminar. Si el humano manda otro pedido, se prepara (ver "Varios pedidos").

## Paso 4 — Tests, revisión y mutaciones

El cambio **no se commitea sin sus tests**.

1. **`test-<slug>`, segundo tiempo** (cuando el dev terminó; se continúa el mismo agente): corre solo sus archivos, corrige lo que esté mal **en el test**, y si el código hace otra cosa que el brief, el test queda rojo y lo reporta como `diverge <archivo:línea> — el brief dice <X>, el código hace <Y>`. Completa la cobertura de cada rama nueva o modificada del diff hasta 90% de líneas y ramas. Reglas de `hd-suite-test`: un test por comportamiento, casos parametrizados, **3 s de objetivo y 5 de tope**, sin red real, sin `sleep`, sin reloj real, se mockea el borde y no la unidad, asserts que muerden, sin comentarios.
2. **Revisión del orquestador.** Vos no escribiste ni el código ni los tests: sos el revisor independiente. Leé `git diff` con el brief al lado y verificá:
   - que el diff es exactamente el pedido: sin cambios fuera del alcance, refactors colados, restos de debug ni comentarios;
   - que cada regla del comportamiento esperado tiene un test, y que **el esperado sale del brief**, no de lo que devuelve el código;
   - que ningún test pasa siempre: asserts vacíos o triviales, la unidad mockeada, un `try` que se traga el fallo, un test que no llama al código del cambio;
   - que las divergencias que reportó el test se resuelven a favor del brief: si el código no lo cumple, se corrige el código; nunca se ajusta un esperado al código.

   Lo que falle vuelve al agente que corresponde (`dev-<slug>` o `test-<slug>`), en **una ronda**, con la lista concreta. Si un test existente se rompió: si protegía una regla que el pedido cambia a propósito, se actualiza y se anota como **comportamiento cambiado a pedido**; si no, el que está mal es el cambio.
3. **Corré los tests afectados**, con cobertura y duraciones: los del cambio, los que cubren los archivos tocados y los de sus consumidores directos. **Nunca la suite completa.** Tiene que quedar:
   - **verde**, salvo los rojos del baseline con la misma firma;
   - **cobertura de 90% o más de líneas y ramas** sobre los archivos tocados;
   - **ningún test por encima de 5 s**.
4. **Commit**: stageá **solo** las rutas del cambio y sus tests (nunca `git add -A`), con la convención del repo o `hd-fast: <resumen>`, y anotá el SHA. Nunca `amend`, `squash`, `rebase`, `reset --hard`, `checkout .` ni `clean`.
5. **Mutaciones de control**: despachá `mutaciones-<slug>` sobre el commit. Elige **hasta 5 reglas del cambio**, las de mayor riesgo primero (dinero, permisos, datos); por cada una aplica una mutación mínima (invertir una condición, cambiar un límite, saltear una validación), corre los tests afectados, anota si algún test se puso rojo y revierte con `git restore -- <archivo>`. Al terminar, `git diff --quiet` sobre los archivos del cambio. Cada mutación **muere** (algún test la detectó), **sobrevive** o es **inválida** (no compila o no cambia nada).
   - **Sobrevivientes**: vuelven a `test-<slug>` en **una ronda**, con la mutación exacta: escribe el test que la mata, commit aparte (`hd-fast: <slug> — tests de mutaciones`) y se re-aplican esas mutaciones una vez. Lo que siga vivo va al riesgo del registro y a la entrega.
   - Hasta que terminan las mutaciones, nadie más toca el árbol.

Si no se logra dejar los tests afectados en verde, **no se declara listo**: se entrega "no está listo" con el test rojo y lo que se intentó. El humano decide cómo seguir.

## Paso 5 — Capturas y entrega

### Capturas (si cambió el frontend)

Si el diff cambia algo visible, **sacá capturas siempre que se pueda**, para que el humano vea cómo quedó:

1. Armá la lista de vistas que tocó el cambio: ruta, nombre y, si hace falta, los pasos para llegar (clicks y campos).
2. Levantá el frontend en segundo plano, y lo que necesite para mostrar esas vistas, sobre datos locales de prueba (con un usuario de prueba si piden sesión). Nunca contra producción.
3. Instalá la herramienta **fuera del repo**, en `.git/hd-visual/`: `npm init -y`, `npm i playwright`, `npx playwright install chromium` (si el navegador ya está, se reusa), y copiá ahí `templates/inspeccion-visual.mjs`.
4. Escribí el `visual.json` en `.git/hd-visual/`: `baseUrl`, `salida` (`<trabajo>`, con la ruta completa: las imágenes quedan en su `capturas/`), `vistas` (`nombre`, `ruta`, `pasos` opcionales: `click`, `fill` + `valor`, `select` + `valor`, `press`, `esperar`) y, si hace falta sesión, `login` (`url` y `pasos`) o `storageState`. Anchos por defecto: escritorio (1920×1080), notebook (1366×768) y móvil (390×844).
5. Desde la raíz del repo, corré `node .git/hd-visual/inspeccion-visual.mjs .git/hd-visual/visual.json` una vez: saca una captura por vista y por ancho, y anota los hallazgos mecánicos (vista que no abre, links sin destino, scroll horizontal, elementos pegados al borde, imágenes rotas, errores de consola) en `visual-script.jsonl`. Devuelve una línea.
6. **Las capturas son para el humano.** No las abras todas: mirá solo las de las vistas donde el script marcó algo. Una vista que no abre o un error de consola vuelve a `dev-<slug>` en una ronda; el resto va a la entrega.
7. Bajá lo que levantaste.

**Si no se puede** (no hay Node ni navegador, la vista necesita servicios o secretos que no hay en local, el proyecto no levanta): `Capturas: no se pudo — <motivo>` en el registro y en la entrega, y se sigue. No es un freno.

### Entrega

Antes de decir nada: completá el registro (`listo` o `no-listo`) y anotá el `[cambio]` en la memoria. Commitealos **una vez por pedido**: `hd-fast: <slug> — registro`. Con Hiper-Driven-Memory es solo `.hd/hiper-driven-memory.db`; si no está en git, corré `respaldar`.

Después, **push de la rama de trabajo**: `git push --set-upstream <remote> hd-fast`. Es automático y es el único push de código del flujo: nunca a la rama base, y nunca `--force`. Si no hay remote o el push falla, se avisa y se entrega igual.

**No esperes la CI para entregar.** La suite completa corre en el PR del Paso 6. Si hay más pedidos en la cola, entregá este y seguí; si era el último, abrí el PR antes de entregar, para que el link vaya en el mensaje.

Tres formas, según el cambio:

- **"Probalo"**: pasos exactos para que el humano lo valide (qué abrir, qué clickear, qué caso raro probar).
- **"Está listo"**: el cambio es trivial o autoexplicativo, los tests afectados lo cubren y las mutaciones murieron.
- **"No está listo"**: los tests afectados quedaron rojos. Se entrega el test rojo, su salida y lo que se intentó.

**Honestidad**: no declares que compila ni que pasa el lint si no lo corriste. No digas "probado en el navegador": las capturas muestran cómo se ve, no prueban el comportamiento, que lo cubren los tests. No digas "pasa la suite": en local corrieron los afectados, y la suite completa es lo que diga la CI. La salida de los tests va tal cual.

```
**Cambio**: <2-3 líneas de qué se hizo y por qué>
**Rama**: hd-fast (desde <rama base>) — push <ok | sin remote | falló>
**Commits**: <sha> — <mensaje> (uno por línea)
**Archivos**: <código y tests, por repo>
**Riesgo**: <bajo/medio/alto + el motivo que importa>
**Agentes**: <dev, test, mutaciones…, con su modelo> | modo directo
**Tests**: <n> nuevos/modificados — afectados <verdes>/<total> — cobertura de lo tocado <n>% — test más lento <s>
**Mutaciones**: <muertas>/<total> — vivas: <regla> | ninguna
**Capturas**: <ruta> (<n> vistas) — hallazgos: <...> | no aplica | no se pudo (<motivo>)
**PR y suite completa (CI)**: <link> — vigilando | se abre al terminar la cola | espera tu autorización (main) | sin CI
**Para probar**: <pasos exactos> | nada que probar
**Decidido sin preguntar**: <las decisiones del orquestador que el humano debería ver> | nada
**Registro**: <ruta del registro>
**Memoria**: Hiper-Driven-Memory | en `.md`: conviene correr /hd-init-memory
**No verifiqué**: <lo que no se corrió o no se probó>
```

## Paso 6 — Cierre de la rama

El trabajo se integra solo, para que el próximo arranque limpio: no le preguntes al humano si quiere que lo hagas. Para mergear, volver a la rama base y borrar `hd-fast` tienen que cumplirse **las dos condiciones a la vez**:

1. **El PR de `hd-fast` a la rama base está en verde**, en su último commit.
2. **La pila de pedidos está completa**: todos commiteados, con sus mutaciones terminadas, entregados y pusheados.

Si falta una, seguís parado en `hd-fast`. Mientras la CI corre se puede seguir trabajando: entran pedidos nuevos, en la misma rama y el mismo PR.

Cuando la pila queda vacía:

1. **Abrí el PR de `hd-fast` a la rama base**: `gh pr create --base <rama base> --head hd-fast`, con un título que resuma el trabajo y, en el cuerpo, qué cambió, los riesgos y la ruta de cada registro. Si la base es `main`, **frená acá** y pedí autorización (ver "`main` no se toca sin autorización"); con el sí, se cierra con `pr.sh produccion`.
2. **Dejá el vigilante en segundo plano**: `bash <carpeta de esta skill>/templates/pr.sh vigilar <pr>`. Espera los checks y termina con una sola línea; no hagas polls ni turnos vacíos mientras tanto. Si el harness no tiene segundo plano, corrélo en primer plano.
3. **Actuá según lo que devuelva**:

| Resultado | Qué se hace |
|---|---|
| `VERDE` | **Si la pila sigue vacía**, corré el comando `cerrar` que imprime: mergea, te deja en la base actualizada y borra `hd-fast` en local y en el remoto. Si entró otro pedido, no cierres nada: ese verde ya no alcanza. |
| `ROJO` | Es del cambio hasta que se demuestre lo contrario. Corré ese test puntual en local, en `hd-fast` y en la base. Si lo rompió el cambio, lo corrige el agente que corresponda, con commit y push, y volvés a vigilar: **dos rondas** como mucho. Si parece inestable, `gh run rerun <id> --failed`, una vez. Si ya fallaba en la base, no se mergea: decide el humano. |
| `CONFLICTO` | Mergeá la base en `hd-fast` (nunca rebase), resolvé, corré los tests afectados, push y volvés a vigilar. Si está en la base de la memoria, `hdm.py fusionar --git`. Si el conflicto es entre dos decisiones, preguntá. |
| `BASE_AVANZO` | Lo que se probó ya no es lo que se mergearía: `gh pr update-branch <pr>`, `git pull` y volvés a vigilar. |
| `SIN_CHECKS` | Sin CI no hay verde: el PR queda abierto y el humano decide si se mergea. |
| Cualquier otro | No fuerces nada (`--admin`, `-D`, `stash`): contale al humano qué quedó hecho y qué falta. |

4. **Borrá `<trabajo>`** si está fuera del repo, salvo lo que el humano todavía tenga que mirar.
5. **Avisá en una línea**: PR mergeado con su link, en qué rama quedó parado y `hd-fast` borrada. Si no se cerró, por qué y qué necesitás.

- **Si llega otro pedido con el PR abierto**, arrancalo sin esperar la CI. Su push dispara otra corrida, y cuando la pila vuelva a quedar vacía lanzás el vigilante de nuevo sobre el último commit. Si mientras tanto el vigilante anterior avisa un rojo, se corrige igual, en la cola.
- **Si un pedido quedó "no está listo"**, o el humano pidió probar antes de integrar, no se mergea hasta que se resuelva.
- **Con varios repos**, cada uno tiene su `hd-fast`, su base y su PR, y se mergean cuando todos están en verde.
- **Sin remote o sin `gh`**, no hay PR: queda `hd-fast` y el humano decide. En GitLab o Bitbucket, lo mismo con su herramienta.

## Paso a producción (solo si el humano lo pidió)

Lleva la rama base a la productiva (`dev` → `main`). Solo arranca con un pedido explícito del humano en esta conversación.

1. **Terminá lo que haya en curso**: `hd-fast` integrada en la base, como en el Paso 6.
2. **Abrí el PR de la rama base a la productiva**: `gh pr create --base main --head <rama base>`, o usá el que ya esté abierto. En el cuerpo, qué entra a producción y los riesgos (migraciones, variables nuevas). Si entra algo que el humano no parece tener presente, decíselo.
3. **Dejá el vigilante en segundo plano**, igual que en el Paso 6.
4. **Mientras la CI corre, no se cambia nada.** Ni rama nueva, ni archivos, ni commits, ni agentes. Los pedidos nuevos **solo se apilan**: confirmá que quedaron en la cola y, si hace falta, hacé las preguntas o leé código.
5. **En verde**, corré el comando `produccion` que imprime el vigilante, con el pedido textual del humano. Mergea y no borra la rama base. Avisá en una línea y recién ahí arrancá la cola, con una `hd-fast` nueva.

- **Si el humano pide explícitamente no esperar**, pasá a `hd-fast` (creada desde la base) y ejecutá los pedidos; el vigilante sigue. Pero **`hd-fast` no se mergea a la base hasta que el PR a producción se cierre**: si no, esos cambios entrarían a producción sin autorización.
- **Si da rojo**, contale al humano. El arreglo va solo, sin otros pedidos, por `hd-fast` y su PR a la base; eso actualiza el PR a producción y se vigila de nuevo. Dos rondas como mucho.
- **Si hay conflicto o la productiva avanzó**, decide el humano.

## Varios pedidos a la vez

Los pedidos se **apilan**. Como el trabajo pesado lo hacen los subagentes, el orquestador queda libre:

- **Con un paso a producción en curso, solo se apilan** (ver "Paso a producción").
- **Un pedido a la vez en el árbol.** Si el humano manda otro mientras uno está en curso, el orquestador hace los pasos 1 y 2 del nuevo (preguntas, contexto, registro y brief) mientras los agentes del primero trabajan. El dev y el test del nuevo se despachan cuando el anterior quedó commiteado y sus mutaciones terminaron.
- **Cola visible**: los pedidos preparados quedan con su registro `en-cola`. Si el humano pregunta, decís en qué está cada uno.
- **Un commit de código y tests, un registro y su entrada de memoria, por pedido.**
- **Todos van en `hd-fast`**, cada uno con sus commits, y se integran juntos en un solo PR cuando la cola queda vacía.
- Si dos pedidos de la cola chocan (el segundo depende del primero o toca lo mismo), el brief del segundo se revisa contra el código ya commiteado antes de despacharlo.

## Modo directo (sin subagentes)

Solo si el humano lo pide o si el harness no puede lanzar subagentes. Queda anotado en el registro (`Agentes: modo directo — <motivo>`).

El orquestador hace todo, pero conserva la separación lo más posible: **escribe los tests primero**, desde el brief y antes de tocar producción; después implementa; después revisa su diff con la lista del Paso 4 como si fuera de otro. Las mutaciones se hacen igual, con la misma regla de revertir y verificar el árbol.

## Relación con `hd-suite-test`

Si al repo le falta el runner, la medición de cobertura o la CI, se monta antes del cambio en modo mínimo. Sus reglas de tests, y la de qué corre en local y qué en la CI, son las de este flujo.

## Si dudás de un atajo

Las excusas habituales para saltear una regla, y por qué no valen, están en `reference.md` (en esta misma carpeta). No hace falta leerlo para correr la skill.
