---
name: hd-spec
description: Fase 2 del framework Hiper-driven (HD), autónoma. Con el resumen y el prototipo ya aprobados por el humano en discovery, el orquestador escribe el paquete de contrato —spec.md, technical_spec.md, prototipo, ledger y QA—, con la estrategia de tests incluida (runner, comandos de la suite y de tests afectados, CI que corre la suite completa, cobertura mínima de 90% y tope de 5 segundos por test, y si hace falta montar la suite con hd-suite-test). Lee y actualiza .hd/memory.md y deja el paquete listo sin commitear: esta fase no crea ramas ni commitea; la rama de trabajo y el commit del paquete los hace hd-implement. No escribe planes ni olas: eso es de hd-implement. Al terminar, con el QA verde, carga hd-implement sola en la misma conversación, con la ruta del paquete: el humano no tiene que abrir otra conversación ni invocar nada. El paquete sigue siendo la única fuente de la implementación. No vuelve a preguntar; las dudas se resuelven con la memoria o con un ruling, y solo un cambio de alcance despierta al humano. No escribe código de producción.
---

# HD — Fase 2: El paquete de contrato

Seguís siendo el **orquestador**. Entrada: el resumen y el prototipo aprobados en discovery, las notas, el reporte de research, la memoria `.hd/memory.md` y los hallazgos ya verificados. Salida: un paquete con QA verde que **un orquestador sin tu chat** podría ejecutar. La implementación arranca acá mismo, pero trabaja desde el paquete: lo que solo está en la conversación no existe para ella, y el chat se puede compactar.

Esta fase escribe el **qué** y el **cómo encaja**. El **cómo se ejecuta** (planes, olas y teams) lo escribe `hd-implement`, con el código verificado delante.

## Reglas duras

1. **Ni el spec ni el technical spec contienen lógica ni implementaciones.** El código lo escriben los subagentes de la fase 3.
2. **Única excepción: contratos.** Firmas exactas, nombres de tipos, constantes, valores literales y formatos se fijan cuando son el contrato que otras piezas consumen (Ola 0). Firmas sí; lógica nunca.
3. **Un solo spec.** No hay cadena de specs.
4. **Esta fase no escribe planes ni olas.** Lista las piezas y sus dependencias en el technical spec; `hd-implement` decide planes, olas y teams.
5. **Los tests son parte del contrato.** El paquete fija el runner, los comandos (suite completa y tests afectados), la CI que corre la suite completa, la cobertura mínima (90% de líneas y ramas), el tope de 5 segundos por test y si la suite o la CI hay que montarlas antes con `hd-suite-test`. La suite completa nunca corre en local: en local, los tests afectados.
6. **El orquestador no escribe código de producción.** Escribe artefactos.
7. **El paquete es un contrato técnico, no una nota de proceso.** No contiene instrucciones de conversación.
8. **No le preguntás nada al humano.** Lo que falta se resuelve leyendo el código, con la memoria o con un ruling en el ledger. La única excepción es un **cambio de alcance**, que vuelve al humano como freno real.
9. **La memoria se actualiza, no se ignora.** El paquete la referencia, viaja con él y el QA verifica que no se contradigan.
10. **Esta fase termina cargando `hd-implement`.** Con el QA verde, la cargás vos, en la misma conversación y sin pedirle nada al humano.
11. **Esta fase no crea ramas ni commitea.** El paquete queda en el árbol, sin commitear, sobre la rama donde está parado el humano. `hd-implement` crea la rama de trabajo desde ahí y hace del paquete su primer commit: así nada del trabajo cae en `dev`, `testing` ni en ninguna rama del humano.

## El paquete

Todo vive en `.hd/<trabajo>/`, en el repo donde se trabaja:

```
.hd/<trabajo>/
├── spec.md                 # el contrato con el humano: qué, por qué, alcance, criterios, Q&A
├── technical_spec.md       # el brief para la implementación: contexto, piezas, contratos, tests, resultado
├── prototype/              # prototipo visual (solo si hay UI), con README
├── discovery/              # notas y reportes de research
├── ledger.md               # memoria del trabajo: decisiones, evidencia, rulings
└── review-progress.md      # QA del paquete (fase 2); después, planes (fase 3) y revisión (fase 4)
```

`plans/` y `waves.md` los crea `hd-implement`. La memoria vive en `.hd/memory.md`, compartida por todos los trabajos del repo.

## Paso 1 — Modo y tamaño del trabajo

El modo define la maquinaria, no el rigor. Viene de discovery. **Sigue al alcance real**: si el código o el impacto muestran más complejidad, **sube**; si el alcance aprobado es más chico de lo que el modo supone (una pieza salió en discovery), **baja**. Cada cambio es un ruling en el ledger; no se consulta.

| | Directo | Cambio chico | Mega cambio |
|---|---|---|---|
| **Señales** | 1-2 archivos, sin contratos nuevos, sin datos | Unas pocas piezas acotadas | 20+ archivos, módulos enteros, contratos compartidos, datos sensibles o en masa |
| **Research** | 1 área | 1 área | 1-3 áreas |
| **Planes** (fase 3) | 1 | 1 | Varios |
| **Olas** (fase 3) | 1 | 1 | Varias |
| **Prototipo** | Si hay UI | Si hay UI | Si hay UI |
| **Tests** | Por ola, 90% de lo tocado | Por ola, 90% de lo tocado | Por ola, 90% de lo tocado |
| **Revisión** | Código + tests por ola + adversarial | Código + tests por ola + adversarial | Código + tests por ola + adversarial |
| **Datos** | No aplica | Preguntar | Ola final, sola, con respaldo y prueba en seco |

**El default es el más chico que no mienta.** La señal decisiva para mega: **¿puede dejar el sistema inconsistente a mitad de camino?**

Si es mega cambio, anotá UNA vez en el ledger (y en el reporte final) que:

> En este modo no hay garantía de que todo salga bien a la primera. Por eso el trabajo se parte en olas chicas, cada una con sus tests: si algo sale mal, queda contenido en una ola y no se multiplica. La revisión es **una sola, al final** (fase 4); no hay aprobación humana después de cada ola.

Anotá el modo en el spec, en el technical spec y en el ledger.

## Paso 2 — Ramas, respaldo y comandos (antes de escribir)

- **Ramas**: esta fase **no crea ramas**. Anotá por repo la rama donde está parado el humano como **rama base** (`Rama base: <nombre> @ <sha>`), sea `dev`, `testing`, la default o la que sea, y la rama de trabajo que va a crear `hd-implement` desde ahí (`Rama de trabajo: hd/<trabajo>`). Anotá también `Remote: <origin> | sin remote`.
- **Comandos de verificación**: `Build:`, `Lint:`, `Estándares:` (`make check`, `pnpm verify`, `npm run check`), **`Test:`** (suite completa, la corre la CI), **`Tests afectados:`** (lo que corre en local) y **`Cobertura:`**. Si el repo no tiene alguno, `no aplica`; no lo inventes.
- **Suite**: si el repo tiene suite, su runner, su cobertura actual (de la memoria o del research) y su ubicación. Si no tiene, o no llega al 90%, `Suite: se monta con hd-suite-test antes de la ola 1 — runner <X> (decidido en discovery)`. Si discovery no dejó el runner decidido, anotá el recomendado como ruling.
- **CI**: `CI: <servicio> — <workflow>` si existe; si no, `CI: se monta con hd-suite-test — <servicio> (decidido en discovery | ruling: GitHub Actions)`; si el humano no la quiso, `CI: ninguna — la suite completa no corre` como riesgo.
- **Respaldo temporal**: si hay remote, `hd-backup/<trabajo>` queda habilitado desde el primer commit de `hd-implement` y se borra en el cierre. Sin remote, `Respaldo: no aplica (sin remote)`.
- **`.hd/` ignorado**: si el repo lo ignora, el paquete no se versiona. Anotalo y seguí; no lo fuerces con `git add -f`.
- **Worktrees**: van en `.git/hd-wt/<trabajo>/`. Anotá qué dependencias se linkean (`node_modules`, `.venv`, `vendor`, `target/`).

Anotá el baseline como `pendiente (lo corre hd-implement antes de la ola 1)`.

## Paso 3 — `spec.md`: el contrato con el humano

Usá `templates/spec-template.md`. Es el documento que el humano puede leer y que los revisores usan como fuente de verdad. Debe incluir:

- **Resumen del entendimiento**, **idéntico al resumen aprobado**. Si cambiaste algo, no es el mismo trabajo: volvé a discovery.
- **Qué se va a hacer** y **por qué**.
- **Alcance**: lo que entra, lo que no entra y lo que no se puede romper.
- **Comportamientos**: cada comportamiento aprobado con su disparador, qué hace, qué muestra, qué pasa si falla y qué no cambia. Es la fuente de los planes y, a través de ellos, de los tests.
- **Criterios de aceptación** verificables: cada uno se responde sí o no mirando el sistema.
- **Tests**: runner, comandos (suite completa y tests afectados), CI, cobertura mínima (90% de líneas y ramas sobre lo que toca cada ola), tope de 5 s por test (objetivo 3) y si la suite o la CI se montan antes con `hd-suite-test`.
- **Riesgos y mitigaciones**.
- **Decisiones**: las del humano (Q&A) y las **auto-decisiones del modelo** que el humano vio en el resumen y aprobó.
- **Q&A completo**, sin recortes, cada respuesta con su entrada `[decidido]` en la memoria.
- **Memoria**: qué entradas nuevas dejó el trabajo.
- **Datos en producción**, si aplica: respaldo, prueba en seco, ventana y rollback.
- **Prototipo**: ruta, cómo abrirlo, qué cubre (o `no aplica` con motivo).
- **Resumen visual al cierre**: sí o no, como lo decidió el humano en discovery.
- **`technical_spec.md`**: ruta y una línea de qué contiene.
- **Enmiendas**: vacío al crear.
- **Aprobación**: fecha, qué aprobó el humano y que el paquete pasó el QA.

## Paso 4 — `technical_spec.md`: el brief para la implementación

Usá `templates/technical-spec-template.md`. **Es la entrada de la fase 3**, que trabaja desde el paquete y no desde el chat: todo lo que necesite tiene que estar acá o en los archivos que referenciás.

Debe incluir:

- **Misión**: qué tiene que lograr el trabajo, en dos o tres frases.
- **Mapa del paquete**: qué es cada archivo y en qué orden leerlo.
- **Contexto y arquitectura**: el mapa de impacto verificado, con rutas.
- **Qué hay que construir**: por área o por pieza, en prosa y sin lógica.
- **Piezas y dependencias**: una tabla con pieza, archivos probables, depende de y si toca datos. Son **hechos**, no un plan de olas: `hd-implement` decide cómo ejecutarlos.
- **Contratos (Ola 0)**: si hay contratos nuevos que otras piezas consumen, firmas exactas, tipos, constantes y formatos.
- **Resultado esperado**: qué va a poder hacer el humano y qué NO cambia.
- **Prototipo**: ruta exacta, cómo abrirlo, qué cubre y qué no.
- **Verificación y tests**: comandos de build, lint, estándares, test, tests afectados y cobertura; la CI que corre la suite completa; el estado de la suite; cómo se monta si falta; cobertura mínima y tope por test; los comportamientos existentes que la suite tiene que seguir protegiendo; cómo se levanta el proyecto en local para el auditor adversarial de la fase 4.
- **Restricciones y convenciones**.
- **Trampas conocidas**.
- **Fuera de alcance**, explícito.
- **Definición de terminado**: gate verde en cada ola (incluidos los tests afectados, la cobertura y el tope de tiempo), suite completa verde en la CI, revisión de código y de tests sin hallazgos abiertos, mutaciones de control muertas y auditoría adversarial resistida.
- **Preguntas abiertas**: no debería haber. Si hay, el paquete no está listo.

## Paso 5 — El prototipo

Si hay UI, el prototipo ya se construyó y se aprobó en discovery. Antes de cerrar el paquete, verificá que esté en `.hd/<trabajo>/prototype/` con su `README.md`, que abra sin build ni dependencias y que refleje el resumen aprobado.

Si no hay UI, o es un ajuste visual trivial, el spec y el technical spec dicen `Prototipo: no aplica (<motivo>)`. El prototipo **no se copia al producto**.

## Paso 6 — El ledger

Creá `.hd/<trabajo>/ledger.md` con primera línea `# HD ledger — trabajo: <nombre>`. Anotá:

- `Orquestador: <quién conduce>`, `Modo: ...`, `Rama base: <nombre> @ <sha>`, `Rama de trabajo: hd/<trabajo> (la crea hd-implement)`, `Remote: ...`, `Respaldo: ...`
- `Memoria: .hd/memory.md (<N> entradas nuevas)`
- `Build: ...`, `Lint: ...`, `Estándares: ...`, `Test: ...`, `Tests afectados: ...`, `Cobertura: ...`, `CI: ...`
- `Suite: existe (<n>%) | se monta con hd-suite-test — runner <X>`
- `Discovery: research <áreas>; verificado a mano`
- `Decisión: ... — ...` (las auto-decisiones aprobadas en el resumen)
- `Prototipo: ... | no aplica`
- `Paquete: QA APROBADO (<fecha>)`
- `Resumen visual: sí | no`
- `Paquete: listo, sin commitear — lo commitea hd-implement como primer commit de hd/<trabajo>`

## Paso 7 — QA del paquete

Antes de dar el paquete por listo, un **subagente independiente** `qa-artefactos` lo audita. **No ejecuta comandos**: lee archivos.

Pasale **rutas**: `spec.md`, `technical_spec.md`, el prototipo, las notas, la memoria y el ledger. El QA busca:

1. **Coherencia con lo aprobado**: el spec no inventa alcance ni contradice el resumen, la Q&A, las auto-decisiones aprobadas o el prototipo.
2. **Criterios verificables**: cada criterio se responde sí o no mirando el sistema.
3. **Comportamientos completos**: cada uno con disparador, qué hace, qué muestra, qué pasa si falla y qué no cambia. Sin eso, la fase 3 no puede escribir planes ni tests.
4. **Coherencia interna**: spec y technical spec dicen lo mismo.
5. **Technical spec suficiente**: un orquestador sin el chat puede escribir los planes sin adivinar.
6. **Tests**: runner, comandos (suite y afectados), CI, cobertura mínima, tope de tiempo y, si falta la suite o la CI, cómo se montan.
7. **Prototipo**: existe si hay UI, abre, refleja el spec y tiene README.
8. **Sin lógica ni implementaciones**: solo contratos cuando son Ola 0.
9. **Sin planes ni olas**: las piezas son hechos, no un reparto.
10. **Modo correcto** y riesgos y datos cubiertos.
11. **Implementable**: rutas, comandos, rama base, rama de trabajo y respaldo anotados; resumen visual decidido (sí o no).
12. **Memoria coherente**: el paquete no contradice `.hd/memory.md`.

Veredicto **APROBADO** o **DENEGADO** en `.hd/<trabajo>/review-progress.md`, bloque `Paquete (fase 2)`, con hallazgos, archivo y qué falta.

**Corrección (una sola):** si hay hallazgos, corregí los artefactos —un hallazgo, un cambio— y pedile al QA **una confirmación acotada a los hallazgos**. Verde → seguí. Si sigue rojo → **freno real**: el paquete no se implementa y se lo decís al humano con diagnóstico.

## Paso 8 — Dejar el paquete listo (sin commitear)

Con el QA verde:

- **No commitees ni crees ramas.** El paquete queda en el árbol, sobre la rama base: `spec.md`, `technical_spec.md`, `prototype/`, `discovery/`, `ledger.md`, `review-progress.md` y los cambios de `.hd/memory.md`.
- Verificá con `git status --short` que lo único sin commitear es el paquete y la memoria. Si hay cambios del humano fuera de `.hd/`, no los toques: anotalos en el ledger, porque `hd-implement` va a frenar si siguen ahí cuando cree la rama de trabajo.
- Anotá en el ledger `Paquete: listo, sin commitear`.
- Si `.hd/` está ignorado por git, anotalo: el paquete viaja igual en el disco, pero no va a quedar en el historial.

## Paso 9 — Encadenar `hd-implement` (siempre, sin pausa)

La implementación **sigue en esta conversación**: no hay traspaso ni aviso que espere respuesta del humano.

1. **Vaciá el chat al paquete.** Repasá la conversación: toda decisión, dato o matiz que la implementación necesite y que solo esté en el chat va al spec, al technical spec o a la memoria. La implementación trabaja desde el paquete; lo que no está escrito ahí no existe para ella.
2. Una línea al humano, sin pregunta: *"Paquete listo en `.hd/<trabajo>/` (QA verde). Arranca la implementación: crea `hd/<trabajo>` desde `<rama base>` y sigue sola hasta el cierre."* Si corresponde, sumá que antes de la ola 1 se monta la suite o la CI con `hd-suite-test`.
3. **Cargá la skill `hd-implement` vos mismo** con la ruta `.hd/<trabajo>/` y arrancá la fase 3 en el mismo flujo.

Si la conversación se corta antes de que `hd-implement` cree la rama, el paquete queda sin commitear en el árbol: se retoma en cualquier conversación con `hd-implement .hd/<trabajo>/`.

## Continuidad

La fuente es `.hd/<trabajo>/`: spec, technical spec, prototipo, notas, ledger y review-progress. Si el trabajo se retoma tras una compactación, releé esos archivos, no tu memoria.

## Racionalizaciones comunes (y su realidad)

| Excusa | Realidad |
|---|---|
| "Es chico, salteamos el technical spec" | La fase 3 arranca sin tu chat. Sin technical spec, adivina. |
| "Ya que estoy, escribo los planes" | Los planes son de `hd-implement`, que los escribe con el código verificado delante. |
| "La implementación sigue acá, no hace falta escribir lo que ya hablamos" | Sigue acá, pero trabaja desde el paquete. Lo que no está escrito se pierde en la primera compactación. |
| "Le aviso al humano y espero que diga que siga" | Después de la aprobación no se pregunta nada. `hd-implement` se carga sola. |
| "El spec ya está aprobado, no hace falta el QA" | La aprobación cubre el qué; el QA cubre la coherencia y si se puede implementar. |
| "El QA lo reviso yo mismo" | El QA es un subagente distinto del autor. |
| "Pongo el código en el spec así no se equivocan" | Firmas exactas sí; lógica nunca. |
| "Los tests los define la implementación" | El runner, la cobertura y el tope de tiempo son contrato: los fija el paquete. |
| "El repo no tiene tests, lo dejo para después" | Se anota que la suite se monta con `hd-suite-test` antes de la ola 1, con el runner decidido. |
| "El alcance se achicó pero dejo el modo mega por las dudas" | El modo sigue al alcance. Si se achicó, baja, con ruling. |
| "Me falta un dato, le pregunto al humano" | Se resuelve con la memoria, el código o un ruling. Solo un cambio de alcance lo despierta. |
| "Commiteo el paquete acá, total ya está aprobado" | Commitearlo acá lo deja en la rama del humano (`dev`, `testing`). El paquete es el primer commit de la rama de trabajo, y esa rama la crea `hd-implement`. |
