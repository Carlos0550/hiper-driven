---
name: hd-spec
description: Fase 2 del framework Hiper-driven (HD), autónoma. Con el resumen y el prototipo ya aprobados por el humano en discovery, el orquestador escribe el paquete de contrato —spec.md, technical_spec.md, prototipo, ledger y QA—, con la estrategia de tests incluida (runner, comandos, cobertura mínima de 90% y tope de 5 segundos por test, y si hace falta montar la suite con hd-suite-test). Lee y actualiza .hd/memory.md, crea la rama y commitea el paquete. No escribe planes ni olas: eso es de hd-implement. Al terminar, siempre le pide al humano que abra una conversación nueva e invoque hd-implement con la ruta del paquete, para que el orquestador arranque con el contexto limpio. No vuelve a preguntar; las dudas se resuelven con la memoria o con un ruling, y solo un cambio de alcance despierta al humano. No escribe código de producción.
---

# HD — Fase 2: El paquete de contrato

Seguís siendo el **orquestador**. Entrada: el resumen y el prototipo aprobados en discovery, las notas, el reporte de research, la memoria `.hd/memory.md` y los hallazgos ya verificados. Salida: un paquete que **otro orquestador, en una conversación nueva y sin tu chat**, puede ejecutar. Ese paquete queda commiteado y con QA verde.

Esta fase escribe el **qué** y el **cómo encaja**. El **cómo se ejecuta** (planes, olas y teams) lo escribe `hd-implement`, con el código verificado delante.

## Reglas duras

1. **Ni el spec ni el technical spec contienen lógica ni implementaciones.** El código lo escriben los subagentes de la fase 3.
2. **Única excepción: contratos.** Firmas exactas, nombres de tipos, constantes, valores literales y formatos se fijan cuando son el contrato que otras piezas consumen (Ola 0). Firmas sí; lógica nunca.
3. **Un solo spec.** No hay cadena de specs.
4. **Esta fase no escribe planes ni olas.** Lista las piezas y sus dependencias en el technical spec; `hd-implement` decide planes, olas y teams.
5. **Los tests son parte del contrato.** El paquete fija el runner, los comandos, la cobertura mínima (90% de líneas y ramas), el tope de 5 segundos por test y si la suite hay que montarla antes con `hd-suite-test`.
6. **El orquestador no escribe código de producción.** Escribe artefactos.
7. **El paquete es un contrato técnico, no una nota de proceso.** No contiene instrucciones de conversación.
8. **No le preguntás nada al humano.** Lo que falta se resuelve leyendo el código, con la memoria o con un ruling en el ledger. La única excepción es un **cambio de alcance**, que vuelve al humano como freno real.
9. **La memoria se actualiza, no se ignora.** El paquete la referencia, la incorpora al commit y el QA verifica que no se contradigan.
10. **Esta fase termina en un traspaso.** No carga `hd-implement`: le pide al humano que abra una conversación nueva y la invoque.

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

## Paso 2 — Rama, respaldo y comandos (antes de escribir)

- **Rama**: si discovery ya fijó una, usala. Si no, y estás en la rama default, creá `hd/<trabajo>` desde ahí; si ya estás en una rama no-default, usá esa. Nunca trabajes sobre la default salvo que el humano lo haya pedido.
- **Anotá por repo**: `Rama: <nombre> (nueva | existente | default)`, `base: <rama>`, `commit base: <sha>` y `Remote: <origin> | sin remote`.
- **Comandos de verificación**: `Build:`, `Lint:`, `Estándares:` (`make check`, `pnpm verify`, `npm run check`), **`Test:`** y **`Cobertura:`**. Si el repo no tiene alguno, `no aplica`; no lo inventes.
- **Suite**: si el repo tiene suite, su runner, su cobertura actual (de la memoria o del research) y su ubicación. Si no tiene, o no llega al 90%, `Suite: se monta con hd-suite-test antes de la ola 1 — runner <X> (decidido en discovery)`. Si discovery no dejó el runner decidido, anotá el recomendado como ruling.
- **Respaldo temporal**: si hay remote y la rama de trabajo no es la default, `hd-backup/<trabajo>` queda habilitado. Si se trabaja sobre la default o una rama ajena, `Respaldo: no aplica (<motivo>)`.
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
- **Tests**: runner, comandos, cobertura mínima (90% de líneas y ramas sobre lo que toca cada ola), tope de 5 s por test (objetivo 3) y si la suite se monta antes con `hd-suite-test`.
- **Riesgos y mitigaciones**.
- **Decisiones**: las del humano (Q&A) y las **auto-decisiones del modelo** que el humano vio en el resumen y aprobó.
- **Q&A completo**, sin recortes, cada respuesta con su entrada `[decidido]` en la memoria.
- **Memoria**: qué entradas nuevas dejó el trabajo.
- **Datos en producción**, si aplica: respaldo, prueba en seco, ventana y rollback.
- **Prototipo**: ruta, cómo abrirlo, qué cubre (o `no aplica` con motivo).
- **`technical_spec.md`**: ruta y una línea de qué contiene.
- **Enmiendas**: vacío al crear.
- **Aprobación**: fecha, qué aprobó el humano y que el paquete pasó el QA.

## Paso 4 — `technical_spec.md`: el brief para la implementación

Usá `templates/technical-spec-template.md`. **Es la entrada de la fase 3**, que arranca en una conversación nueva: todo lo que necesite tiene que estar acá o en los archivos que referenciás.

Debe incluir:

- **Misión**: qué tiene que lograr el trabajo, en dos o tres frases.
- **Mapa del paquete**: qué es cada archivo y en qué orden leerlo.
- **Contexto y arquitectura**: el mapa de impacto verificado, con rutas.
- **Qué hay que construir**: por área o por pieza, en prosa y sin lógica.
- **Piezas y dependencias**: una tabla con pieza, archivos probables, depende de y si toca datos. Son **hechos**, no un plan de olas: `hd-implement` decide cómo ejecutarlos.
- **Contratos (Ola 0)**: si hay contratos nuevos que otras piezas consumen, firmas exactas, tipos, constantes y formatos.
- **Resultado esperado**: qué va a poder hacer el humano y qué NO cambia.
- **Prototipo**: ruta exacta, cómo abrirlo, qué cubre y qué no.
- **Verificación y tests**: comandos de build, lint, estándares, test y cobertura; el estado de la suite; cómo se monta si falta; cobertura mínima y tope por test; los comportamientos existentes que la suite tiene que seguir protegiendo; cómo se levanta el proyecto en local para el auditor adversarial de la fase 4.
- **Restricciones y convenciones**.
- **Trampas conocidas**.
- **Fuera de alcance**, explícito.
- **Definición de terminado**: gate verde en cada ola (incluida la suite, la cobertura y el tope de tiempo), revisión de código y de tests sin hallazgos abiertos, mutaciones de control muertas y auditoría adversarial resistida.
- **Preguntas abiertas**: no debería haber. Si hay, el paquete no está listo.

## Paso 5 — El prototipo

Si hay UI, el prototipo ya se construyó y se aprobó en discovery. Antes de cerrar el paquete, verificá que esté en `.hd/<trabajo>/prototype/` con su `README.md`, que abra sin build ni dependencias y que refleje el resumen aprobado.

Si no hay UI, o es un ajuste visual trivial, el spec y el technical spec dicen `Prototipo: no aplica (<motivo>)`. El prototipo **no se copia al producto**.

## Paso 6 — El ledger

Creá `.hd/<trabajo>/ledger.md` con primera línea `# HD ledger — trabajo: <nombre>`. Anotá:

- `Orquestador: <quién conduce>`, `Modo: ...`, `Rama: ...`, `Base: <sha>`, `Remote: ...`, `Respaldo: ...`
- `Memoria: .hd/memory.md (<N> entradas nuevas)`
- `Build: ...`, `Lint: ...`, `Estándares: ...`, `Test: ...`, `Cobertura: ...`
- `Suite: existe (<n>%) | se monta con hd-suite-test — runner <X>`
- `Discovery: research <áreas>; verificado a mano`
- `Decisión: ... — ...` (las auto-decisiones aprobadas en el resumen)
- `Prototipo: ... | no aplica`
- `Paquete: QA APROBADO (<fecha>)`
- `Paquete: commit <sha>`

## Paso 7 — QA del paquete

Antes de commitear, un **subagente independiente** `qa-artefactos` audita el paquete. **No ejecuta comandos**: lee archivos.

Pasale **rutas**: `spec.md`, `technical_spec.md`, el prototipo, las notas, la memoria y el ledger. El QA busca:

1. **Coherencia con lo aprobado**: el spec no inventa alcance ni contradice el resumen, la Q&A, las auto-decisiones aprobadas o el prototipo.
2. **Criterios verificables**: cada criterio se responde sí o no mirando el sistema.
3. **Comportamientos completos**: cada uno con disparador, qué hace, qué muestra, qué pasa si falla y qué no cambia. Sin eso, la fase 3 no puede escribir planes ni tests.
4. **Coherencia interna**: spec y technical spec dicen lo mismo.
5. **Technical spec suficiente**: un orquestador sin el chat puede escribir los planes sin adivinar.
6. **Tests**: runner, comandos, cobertura mínima, tope de tiempo y, si falta la suite, cómo se monta.
7. **Prototipo**: existe si hay UI, abre, refleja el spec y tiene README.
8. **Sin lógica ni implementaciones**: solo contratos cuando son Ola 0.
9. **Sin planes ni olas**: las piezas son hechos, no un reparto.
10. **Modo correcto** y riesgos y datos cubiertos.
11. **Implementable**: rutas, comandos, rama, base y respaldo anotados.
12. **Memoria coherente**: el paquete no contradice `.hd/memory.md`.

Veredicto **APROBADO** o **DENEGADO** en `.hd/<trabajo>/review-progress.md`, bloque `Paquete (fase 2)`, con hallazgos, archivo y qué falta.

**Corrección (una sola):** si hay hallazgos, corregí los artefactos —un hallazgo, un cambio— y pedile al QA **una confirmación acotada a los hallazgos**. Verde → seguí. Si sigue rojo → **freno real**: el paquete no se implementa y se lo decís al humano con diagnóstico.

## Paso 8 — Commit y respaldo del paquete

Con el QA verde:

- Commiteá el paquete: `hd(<trabajo>): contrato — spec, technical spec y prototipo`. Incluí `spec.md`, `technical_spec.md`, `prototype/`, `discovery/`, `ledger.md`, `review-progress.md` y `.hd/memory.md`. Excluí `logs/` y lo que git ignore; **no fuerces** con `-f`.
- Si el respaldo está habilitado: `git push <remote> HEAD:refs/heads/hd-backup/<trabajo>`. Nunca `--force`. Si falla, anotá `Push: FALLIDO (<motivo>)` y seguí.
- Anotá en el ledger `Paquete: commit <sha>` y el resultado del push.
- Verificá que el árbol quedó limpio (salvo los logs) y que la rama es la del spec.

## Paso 9 — Traspaso a una conversación nueva (siempre)

La implementación **no sigue en esta conversación**. El orquestador de la fase 3 arranca con el contexto limpio, y la única fuente que tiene es el paquete: si al paquete le falta algo, se nota ahí y no queda tapado por el chat.

Cerrá con este mensaje, sin pedir nada más:

> **Paquete listo** en `.hd/<trabajo>/` (commit `<sha>`, rama `<rama>`).
> <Si corresponde: "El repo no tiene suite: hd-implement la va a montar con hd-suite-test (<runner>) antes de la ola 1.">
> Para seguir: **abrí una conversación nueva** e invocá `hd-implement .hd/<trabajo>/`. Desde ahí la cadena corre sola hasta el cierre.

**No cargues `hd-implement` vos mismo**, aunque te sobre contexto.

## Continuidad

La fuente es `.hd/<trabajo>/`: spec, technical spec, prototipo, notas, ledger y review-progress. Si el trabajo se retoma tras una compactación, releé esos archivos, no tu memoria.

## Racionalizaciones comunes (y su realidad)

| Excusa | Realidad |
|---|---|
| "Es chico, salteamos el technical spec" | La fase 3 arranca sin tu chat. Sin technical spec, adivina. |
| "Ya que estoy, escribo los planes" | Los planes son de `hd-implement`, que los escribe con el código verificado y el contexto limpio. |
| "Sigo con la implementación acá, tengo todo el contexto" | El traspaso es a propósito: contexto limpio y el paquete como única fuente. |
| "El spec ya está aprobado, no hace falta el QA" | La aprobación cubre el qué; el QA cubre la coherencia y si se puede implementar. |
| "El QA lo reviso yo mismo" | El QA es un subagente distinto del autor. |
| "Pongo el código en el spec así no se equivocan" | Firmas exactas sí; lógica nunca. |
| "Los tests los define la implementación" | El runner, la cobertura y el tope de tiempo son contrato: los fija el paquete. |
| "El repo no tiene tests, lo dejo para después" | Se anota que la suite se monta con `hd-suite-test` antes de la ola 1, con el runner decidido. |
| "El alcance se achicó pero dejo el modo mega por las dudas" | El modo sigue al alcance. Si se achicó, baja, con ruling. |
| "Me falta un dato, le pregunto al humano" | Se resuelve con la memoria, el código o un ruling. Solo un cambio de alcance lo despierta. |
