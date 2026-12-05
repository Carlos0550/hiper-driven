---
name: hd-spec
description: Fase 2 del framework Hiper-driven (HD), autónoma. Con el resumen y el prototipo ya aprobados por el humano en discovery, el orquestador escribe el paquete de contrato —spec.md, technical_spec.md, prototipo, estado.md y ledger.md—, con la estrategia de tests incluida (runner, comando de tests afectados, CI que corre la suite completa, cobertura mínima de 90% de lo que toca cada ola y tope de 5 segundos por test, y si hay que montar el runner o la CI con hd-suite-test en modo mínimo). Actualiza la memoria (índice corto en .hd/memory.md e histórico del trabajo en .hd/memory/<trabajo>.md) y deja el paquete listo sin commitear: esta fase no crea ramas ni commitea. No escribe planes ni olas: eso es de hd-implement, que además corre el único QA independiente del paquete y los planes. Al terminar, le pide al humano que abra una conversación nueva e invoque hd-implement con la ruta del paquete: la implementación arranca con el contexto limpio y el paquete es su única fuente. No vuelve a preguntar; las dudas se resuelven con la memoria o con un ruling, y solo un cambio de alcance despierta al humano. No escribe código de producción.
---

# HD — Fase 2: El paquete de contrato

Seguís siendo el **orquestador**. Entrada: el resumen y el prototipo aprobados en discovery, las notas, el reporte de research, la memoria y los hallazgos ya verificados. Salida: un paquete que **un orquestador sin tu chat** puede ejecutar, porque eso es exactamente lo que va a pasar: la implementación arranca en una conversación nueva y lo que solo está en este chat no existe para ella.

Esta fase escribe el **qué** y el **cómo encaja**. El **cómo se ejecuta** (planes, olas y equipos) lo escribe `hd-implement`, con el código verificado delante.

## Reglas duras

1. **Ni el spec ni el technical spec contienen lógica ni implementaciones.**
2. **Única excepción: contratos.** Firmas exactas, tipos, constantes, valores literales y formatos cuando son el contrato que otras piezas consumen (Ola 0). Firmas sí; lógica nunca.
3. **Un solo spec.**
4. **Esta fase no escribe planes ni olas.** Lista las piezas y sus dependencias; `hd-implement` decide el reparto.
5. **Los tests son parte del contrato.** El paquete fija el runner, el comando de tests afectados, la CI que corre la suite completa, la cobertura mínima (90% de líneas y ramas sobre lo que toca cada ola), el tope de 5 s por test y si el runner o la CI hay que montarlos antes con `hd-suite-test` en modo mínimo. La suite completa nunca corre en local.
6. **El orquestador no escribe código de producción.**
7. **El paquete es un contrato técnico, no una nota de proceso.**
8. **No le preguntás nada al humano.** Lo que falta se resuelve con el código, la memoria o un ruling. Solo un **cambio de alcance** vuelve al humano como freno real.
9. **La memoria se actualiza, no se ignora.**
10. **Esta fase termina con un traspaso**: le pedís al humano que abra una conversación nueva con `hd-implement`. No la cargás vos.
11. **Esta fase no crea ramas ni commitea.** `hd-implement` crea la rama de trabajo y hace del paquete su primer commit.

## El paquete

```
.hd/<trabajo>/
├── spec.md                 # el contrato con el humano: qué, por qué, alcance, criterios, Q&A
├── technical_spec.md       # el brief para la implementación: contexto, piezas, contratos, tests, resultado
├── prototype/              # prototipo visual (solo si hay UI), con README
├── discovery/              # notas y reportes de research
├── estado.md               # corto y vigente: fase, paso, comandos, modelos, rulings, riesgos
└── ledger.md               # log de solo agregar: una línea por hecho
```

`plans/`, `briefs/`, `waves.md`, `review-progress.md` y `herramientas/` los crea `hd-implement`.

**La memoria del repo** tiene dos partes:

- `.hd/memory.md`: el **índice**, corto (idealmente menos de 150 líneas): los hechos y decisiones **vigentes** del proyecto (runner, CI, modelos, convenciones, preferencias del humano), una línea cada uno, con un puntero al histórico si hace falta. Se lee entero.
- `.hd/memory/<trabajo>.md`: el **histórico de cada trabajo**, de solo agregar: hechos verificados con `archivo:línea`, decisiones, Q&A. **No se lee entero**: se busca con `grep`.

Una entrada nueva va al histórico del trabajo; solo si es vigente para todo el proyecto, además, una línea en el índice. Si contradice una del índice, la del índice se reemplaza (no se apilan las dos).

## Paso 1 — Modo y tamaño del trabajo

El modo define la maquinaria, no el rigor. Viene de discovery y **sigue al alcance real**, en las dos direcciones, con un ruling.

| | Directo | Cambio chico | Mega cambio |
|---|---|---|---|
| **Señales** | 1-2 archivos, sin contratos nuevos, sin datos | Unas pocas piezas acotadas | 20+ archivos, módulos enteros, contratos compartidos, datos sensibles o en masa |
| **Research** | 1 área | 1 área | 1-3 áreas |
| **Planes / olas** (fase 3) | 1 / 1 | 1 / 1 | Varios / varias |
| **Prototipo** | Si hay UI | Si hay UI | Si hay UI |
| **Tests** | 90% de lo tocado | 90% de lo tocado | 90% de lo tocado, por ola |
| **Revisión** | 1 revisor de código + 1 de tests + mutaciones; adversarial si hay superficie nueva | igual | igual, hasta 3 zonas si el diff es grande |
| **Datos** | No aplica | Preguntar | Ola final, sola, con respaldo y prueba en seco |

**El default es el más chico que no mienta.** La señal decisiva para mega: **¿puede dejar el sistema inconsistente a mitad de camino?** Si es mega, anotá una vez en el ledger que no hay garantía de que salga bien a la primera, que por eso se parte en olas chicas con sus tests, y que la revisión es una sola, al final.

## Paso 2 — Ramas, respaldo y comandos

- **Ramas**: no se crean acá. Anotá por repo la **rama base** (`<nombre> @ <sha>`), la rama de trabajo que va a crear `hd-implement` (`hd/<trabajo>`) y el remote.
- **Comandos**: `Build:`, `Lint:`, `Estándares:`, **`Tests afectados:`** (lo que corre en local), **`Cobertura:`** y `Test:` (suite completa, solo CI). Si no existe alguno, `no aplica`; no lo inventes.
- **Suite**:
  - si el repo tiene runner y CI: `Suite: existe (<runner>)`. Su cobertura global **no importa** para la cadena: el 90% se exige sobre lo que toca cada ola;
  - si no tiene runner o no tiene CI: `Suite: hd-suite-test en modo mínimo antes de la ola 1 — runner <X>, CI <Y> (decididos en discovery | ruling)`. El modo mínimo monta la infraestructura y un test humo, no la suite: los tests los escribe cada ola;
  - si el humano no quiso CI: `CI: ninguna — la suite completa no corre`, como riesgo.
- **Respaldo**: si hay remote, `hd-backup/<trabajo>` desde el primer commit de `hd-implement`; se borra en el cierre.
- **`.hd/` ignorado**: se anota y se sigue; nunca `git add -f`.
- **Worktrees**: en `.git/hd-wt/<trabajo>/`, con las dependencias linkeadas (`node_modules`, `.venv`, `vendor`, `target/`).

## Paso 3 — `spec.md`: el contrato con el humano

Usá `templates/spec-template.md`. Debe incluir:

- **Resumen del entendimiento**, **idéntico al aprobado**. Si cambió, no es el mismo trabajo: volvé a discovery.
- **Qué** y **por qué**; **alcance**: lo que entra, lo que no y lo que no se puede romper.
- **Comportamientos**: disparador, qué hace, qué muestra, qué pasa si falla y qué no cambia. Es la fuente de los planes y de los tests. En las vistas, cada elemento interactivo que el trabajo agrega o cambia (botón, link, menú) tiene su destino o su acción definidos: un link a "Términos" dice adónde lleva; si el destino todavía no existe, el spec lo dice y decide qué pasa (se oculta, se deshabilita o lleva a una página provisoria).
- **Criterios de aceptación** verificables (sí o no mirando el sistema).
- **Tests**: runner, comando de tests afectados, CI, 90% de lo tocado, 5 s de tope (3 de objetivo), y si se monta algo con `hd-suite-test`.
- **Riesgos**, **decisiones** (Q&A y auto-decisiones aprobadas), **Q&A completo** con su entrada en la memoria.
- **Datos en producción**, si aplica; **prototipo**; **resumen visual al cierre** (sí o no).
- **Enmiendas** (vacío) y **aprobación** (fecha y qué aprobó el humano).

## Paso 4 — `technical_spec.md`: el brief para la implementación

Usá `templates/technical-spec-template.md`. **Es la entrada de la fase 3**: todo lo que necesite tiene que estar acá o en un archivo que referenciás.

- **Misión**, en dos o tres frases.
- **Mapa del paquete**: qué es cada archivo y en qué orden leerlo.
- **Contexto y arquitectura**: el mapa de impacto verificado, con rutas.
- **Qué hay que construir**, por área o pieza, en prosa.
- **Piezas y dependencias**: pieza, archivos probables, depende de, toca datos. Son hechos, no un plan de olas.
- **Contratos (Ola 0)**, si hay.
- **Resultado esperado** y qué NO cambia.
- **Verificación y tests**: comandos, CI, estado de la suite, qué se monta si falta, cobertura y tope, comportamientos existentes a proteger, y **cómo se levanta el proyecto en local** (por si la revisión necesita al auditor adversarial).
- **Superficie nueva**: endpoints, formularios, uploads, permisos o parsers que el trabajo crea o cambia (decide si la revisión lanza al auditor adversarial).
- **Vistas que cambian**: ruta de cada vista del frontend que el trabajo crea o cambia, y, si es un paso de un flujo, cómo se llega (decide si la revisión hace la inspección visual y qué captura).
- **Restricciones, convenciones, trampas conocidas** y **fuera de alcance**.
- **Definición de terminado**: gate verde en cada ola, CI verde, revisión sin alta ni media abiertas, mutaciones muertas, si hay superficie nueva, auditoría resistida y, si cambian vistas, inspección visual sin hallazgos abiertos en escritorio, notebook y móvil.
- **Preguntas abiertas**: no debería haber.

## Paso 5 — El prototipo

Si hay UI, verificá que el prototipo aprobado esté en `.hd/<trabajo>/prototype/` con su `README.md`, que abra sin build y que refleje el resumen. Si no hay UI: `Prototipo: no aplica (<motivo>)`. No se copia al producto.

## Paso 6 — `estado.md` y `ledger.md`

**`estado.md`** (corto; se reescribe, no se agrega):

```md
# Estado — <trabajo>
- **Fase**: 2 cerrada — siguiente: hd-implement (conversación nueva)
- **Modo**: <...>
- **Rama base**: <nombre> @ <sha> · **Rama de trabajo**: hd/<trabajo> (la crea hd-implement) · **Remote**: <...> · **Respaldo**: <...>
- **Comandos**: build <...> · lint <...> · estándares <...> · tests afectados <...> · cobertura <...> · suite completa: CI <...>
- **Suite**: existe (<runner>) | hd-suite-test modo mínimo antes de la ola 1
- **Modelos**: Claude Code (tabla fija) | <rol: modelo> (memoria)
- **Rulings vigentes**: <una línea cada uno>
- **Riesgos abiertos**: <...>
- **Resumen visual**: sí | no
```

**`ledger.md`** (log de solo agregar): primera línea `# HD ledger — trabajo: <nombre>`, y una línea por hecho: modo, rama base, comandos, suite, research, auto-decisiones, prototipo, `Paquete: listo, sin commitear`. Nadie lo relee entero: se busca con `grep`.

## Paso 7 — Chequeo propio del paquete

No hay QA independiente en esta fase: el único QA (`qa-contrato`) corre en `hd-implement`, sobre el paquete y los planes juntos. Acá, antes de cerrar, chequeá vos, sin subagentes:

- el resumen del spec es idéntico al aprobado y nada inventa alcance;
- cada comportamiento tiene disparador, qué hace, qué muestra, qué pasa si falla y qué no cambia, y cada botón o link nuevo tiene su destino o acción;
- cada criterio se responde sí o no;
- spec y technical spec dicen lo mismo, sin lógica fuera de los contratos;
- comandos, rama base, suite, CI y resumen visual anotados;
- el paquete no contradice el índice de la memoria.

Si algo falla, corregilo. No se anota ningún veredicto: el veredicto es del `qa-contrato`.

## Paso 8 — Dejar el paquete listo (sin commitear)

- **No commitees ni crees ramas.** El paquete y los cambios de la memoria quedan en el árbol, sobre la rama base.
- `git status --short`: lo único sin commitear tiene que ser el paquete y la memoria. Si hay cambios del humano fuera de `.hd/`, anotalos en `estado.md`: `hd-implement` va a frenar si siguen ahí.
- Si `.hd/` está ignorado, anotalo: el paquete viaja en el disco, no en el historial.

## Paso 9 — Traspaso a la implementación

1. **Vaciá el chat al paquete.** Toda decisión, dato o matiz que la implementación necesite y que solo esté en el chat va al spec, al technical spec, a `estado.md` o a la memoria. Después de este paso, el chat no existe para nadie.
2. Una línea al humano, sin pregunta:

> *"Paquete listo en `.hd/<trabajo>/`. Para implementar, abrí una conversación nueva parado en `<repo>` (rama `<rama base>`) e invocá `hd-implement .hd/<trabajo>/`. Sigue sola hasta cerrar las olas."*

Si corresponde, sumá que antes de la ola 1 se monta el runner o la CI con `hd-suite-test` en modo mínimo.

3. Terminá. **No cargues `hd-implement` en esta conversación**: arrancar con el contexto limpio es lo que hace que cada turno de las olas cueste la mitad.

## Continuidad

La fuente es `.hd/<trabajo>/`. Si el trabajo se retoma, se relee `estado.md` y los archivos que referencia, no el chat.

## Si dudás de un atajo

Las excusas habituales para saltear una regla, y por qué no valen, están en `reference.md` (en esta misma carpeta). No hace falta leerlo para correr la skill.
