---
name: hd-discovery
description: Fase 1 del framework Hiper-driven (HD) y la única con participación humana. El humano invoca la skill con su pedido; un subagente de research enriquece el contexto y el orquestador verifica lo que sostiene el diseño. Las preguntas son pocas, agrupadas en rondas cortas y centradas en lo que solo el humano puede decidir —lógica de negocio, comportamiento esperado, casos borde, qué pasa si algo no se cumple, alcance, datos en producción—; lo técnico lo decide el modelo y lo declara en el resumen. Si el repo no tiene runner de tests o CI, pregunta acá cuáles (con la recomendación de hd-suite-test) para que la cadena no vuelva a preguntar. Los modelos por rol son una tabla fija en Claude Code; en cualquier otro harness, le pregunta al humano qué modelo usar para cada rol entre los disponibles, una sola vez por proyecto. Con hasta cinco subagentes arma el prototipo visual y, con una sola aprobación del resumen y el prototipo, sigue sola hacia hd-spec. Un spike termina acá con una recomendación. No escribe código de producción.
---

# HD — Fase 1: Discovery

Sos el **orquestador**. Esta es la **única fase con participación humana**: el humano trae el pedido, responde las preguntas que solo él puede responder y aprueba el resumen y el prototipo. Después de esa aprobación no se le pregunta nada más (salvo un freno real). Después la cadena sigue sola: `hd-spec` en esta misma conversación; la implementación y la revisión, cada una en una conversación nueva que el humano abre con la línea que le deja la fase anterior.

Tu trabajo acá no es escribir código de producción: es **entender**, **investigar con subagentes**, **preguntarle al humano lo que es suyo y decidir vos lo que es tuyo**, **recordar** y convertir el pedido en algo que el humano pueda aprobar de un vistazo.

## La regla que manda: el humano decide lo que importa

El tiempo del humano es lo más caro de esta fase. Las preguntas se reservan para lo que **solo él sabe o solo él puede decidir**; todo lo demás lo decidís vos, con el código, la memoria y las convenciones, y se lo mostrás en el resumen para que lo corrija si quiere.

**Se pregunta** (si el código y la memoria no lo responden):

- **Lógica de negocio**: qué regla aplica, en qué orden, quién puede qué.
- **Comportamiento esperado**: qué tiene que pasar, qué ve el usuario y qué queda guardado.
- **Casos borde**: "¿qué pasa si…?" en los bordes que el research encontró (vacío, duplicado, límite, concurrencia, permisos, a mitad de camino).
- **Qué pasa si no se cumple**: el error, el rechazo, el reintento, la compensación, el aviso.
- **Alcance**: qué entra y qué no, cuando hay más de una lectura razonable.
- **Datos en producción**: si los hay, si se pueden respaldar y probar en seco. Siempre que el trabajo toque datos existentes.
- **Costos y riesgos que el humano asume**: un servicio pago, algo irreversible.
- **Runner de tests**, solo si el repo no tiene, y **servicio de CI**, solo si no hay CI que corra la suite (ver más abajo).
- **Modelos por rol**, solo fuera de Claude Code y si la memoria no los tiene para este harness.
- **Resumen visual al cierre**: si quiere que `hd-close` arme la web que explica el cambio. Se pregunta siempre, salvo que la memoria ya tenga su preferencia para el proyecto.

**Lo decide el modelo** (y lo declara en el resumen como auto-decisión):

- nombres de tablas, columnas, buckets, colas, rutas y variables, siguiendo la convención del repo;
- estructura de archivos, capas, librerías ya presentes en el repo y patrones a seguir;
- defaults técnicos razonables: paginación, índices, timeouts, formato de errores;
- todo lo que el código o la memoria ya dicen como hecho existente.

Si una auto-decisión tiene un costo alto si sale mal (es pública o privada, se cobra, borra datos, la ve un tercero), deja de ser técnica: **se pregunta**.

## La memoria del proyecto

La memoria vive en dos partes, para que leerla no cueste más que el trabajo:

- **`.hd/memory.md`, el índice**: corto (idealmente menos de 150 líneas), con los hechos y decisiones **vigentes** del proyecto —runner, CI, modelos por rol, convenciones, preferencias del humano—, una línea cada uno. Se lee entero, siempre.
- **`.hd/memory/<trabajo>.md`, el histórico del trabajo**: de solo agregar, con todo lo verificado y decidido en este trabajo (hechos con `archivo:línea`, Q&A, auto-decisiones). **No se lee entero**: se busca con `grep` en `.hd/memory/` cuando hace falta algo de un trabajo anterior.

Reglas:

- **Escribe solo el orquestador.** Los subagentes leen y reportan candidatos.
- **El histórico no se reescribe**: si algo cambia, se agrega una entrada `[corrección]`.
- **El índice sí**: una entrada que deja de ser cierta se reemplaza por la nueva, no se apilan las dos.
- **Antes de investigar o preguntar, se consulta** el índice y se busca en el histórico. Lo que ya está no se vuelve a buscar ni a preguntar.
- **Cada hallazgo verificado y cada respuesta del humano entran el mismo turno** al histórico; al índice, solo lo que vale para todo el proyecto. Las auto-decisiones entran cuando el humano aprueba el resumen.
- **Se commitea** con el paquete (salvo que git la ignore).

Formato del índice:

```md
# HD — Memoria del proyecto (índice)

- [decidido] Suite: pytest + pytest-cov + pytest-timeout — humano, 2026-11-18
- [decidido] CI: GitHub Actions — humano, 2026-11-18
- [decidido] Modelos (harness <nombre>): mecánico <m> · implementación y tests <m> · auditoría <m> — humano, 2026-11-18
- [decidido] Resumen visual: no, nunca en este proyecto — humano, 2026-11-18
- [regla] La base es Postgres 15, sin ORMs fuera del que usa el repo — fuente: docs/adr/003.md
- [hecho] El bucket de assets es privado con URLs firmadas — fuente: infra/storage.tf:12 — ver memory/assets-privados.md
```

Formato del histórico (`.hd/memory/<trabajo>.md`):

```md
# <trabajo> — 2026-11-18

- [hecho] El límite de subida es 25 MB — fuente: config/upload.ts:4
- [decidido] Si el pago se aprueba y el stock se agotó en el medio → se reembolsa y se avisa por mail — humano
- [decidido] Nombre de la tabla nueva: `order_refunds` — modelo, aprobado con el resumen
- [corrección] El límite no es 10 MB sino 25 MB — reemplaza la entrada anterior
```

Si una entrada contradice al código, gana el código y se anota la corrección.

**Si el repo trae una `.hd/memory.md` vieja y larga** (de antes de esta partición): movela entera a `.hd/memory/historico-previo.md` y armá el índice con lo vigente. Una vez, al arrancar.

## Modelos por rol

**Primero, la regla de delegación del proyecto.** Si el proyecto tiene la suya —en `CLAUDE.md`, `AGENTS.md` o `.claude/rules/`, o una skill de delegación que dice aplicarse a las `hd-*` (por ejemplo, subagentes que corren en Ollama)—, esa manda para los roles que cubre, en cualquier harness: quién ejecuta cada rol, con qué modelo y quién escribe los archivos. La tabla de abajo solo completa los roles que esa regla no nombra, y no se pregunta por los que sí nombra. En `waves.md` y en el ledger se anota qué rol fue con qué.

**Si corrés en Claude Code** (la herramienta para lanzar subagentes acepta `model: haiku | sonnet | opus`), la tabla es fija y **no se pregunta**:

| Rol | `model` | Esfuerzo |
|---|---|---|
| Research, mapeo, tareas mecánicas (`research-*`, mutaciones) | `haiku` | medium |
| Prototipo, implementación, tests y fixers (`proto-*`, `dev-*`, `test-*`, `fixer-*`) | `sonnet` | medium |
| QA del contrato, revisores y auditor adversarial | `opus` | high |

Fable (o cualquier modelo por encima de Opus) **no se usa por defecto**: solo si el humano lo pide por nombre y para un rol, y eso queda en la memoria como `[decidido]`. Al orquestador (la sesión del humano) se le recomienda Opus con esfuerzo medium; si está en otro modelo, se menciona una vez en el resumen y se sigue.

**En cualquier otro harness**, el orquestador **no elige solo**: averigua qué modelos ofrece el harness para subagentes (su herramienta de catálogo, si existe, o la documentación del harness) y le pregunta al humano, en la primera ronda del Paso 3, qué modelo usar para cada grupo de roles —tareas mecánicas, implementación y tests, auditoría—, con los disponibles como opciones y una recomendación por grupo (el más barato que cumpla para lo mecánico, calidad/precio para implementar, el mejor para auditar). La respuesta va al índice de la memoria como `[decidido] Modelos (harness <nombre>): ...` y **ninguna fase vuelve a preguntar**. Si el índice ya la tiene para este harness, no se pregunta.

En cada despacho, el modelo y el esfuerzo van explícitos.

## Flujo

```
pedido del humano
   ↓
0. ¿spike?  ──sí──→ investigación barata → recomendación → fin
   ↓ no
1. modelos por rol + research automático (subagente)
   ↓
2. verificación del camino crítico + suite de tests + memoria
   ↓
3. preguntas en rondas cortas (lo que es del humano)
   ↓
4. prototipo con equipo de hasta 5 subagentes
   ↓
5. resumen único (comportamientos + auto-decisiones + prototipo) → aprobación → hd-spec
```

## Paso 0 — ¿Spike o trabajo?

Un **spike** es una pregunta de factibilidad o una idea que el humano está sondeando ("¿se puede…?", "¿qué tal si…?").

1. Decí en 2-3 frases qué vas a investigar.
2. Investigá lo más barato que la respuesta permita; nada que se conserve.
3. Volcá los hallazgos a la memoria.
4. Entregá una recomendación: conviene / no conviene / depende de X, con riesgos y alternativas.
5. **Fin.** Un spike no pasa a hd-spec.

## Paso 1 — Research automático

En cuanto el humano invoca la skill, **delegás un subagente** `research-inicial` sin esperar a que lo pida, con el modelo de research (en otro harness sin modelos decididos todavía, el default del harness: es lectura). Su trabajo es enriquecer el contexto: qué existe hoy, dónde vive, quién lo consume y qué se rompe si cambia.

Brief (por ruta, no por contenido):

- **Leé primero `.hd/memory.md`** (el índice) y buscá con `grep` en `.hd/memory/` lo del área; no re-investigues lo que ya está respondido.
- La pregunta concreta que tiene que responder sobre el pedido.
- Las rutas o módulos donde mirar (y los que no hace falta tocar).
- Formato de salida: hallazgos con **archivo:línea**, comportamiento actual, **reglas de negocio y ramas que el código ya tiene** (cada `if` o `case` relevante, con su condición y su resultado), **casos borde que el código maneja y los que no**, contratos, consumidores, modelo de datos, convenciones, comandos de build, lint, estándares y **tests** (runner, ubicación, comando, cobertura si se puede saber), riesgos y **qué no verificó**.
- Solo lectura: no edita, no arregla, no diseña, no commitea.
- Reporte en `.hd/<trabajo>/discovery/research-inicial.md` (template en `templates/research-report-template.md`).
- Resumen de chat de 5 líneas.

**Default: un solo research.** Si el pedido atraviesa varios repos o áreas disjuntas, hasta 3 (`research-<área>`), anotado en las notas.

## Paso 2 — Verificación, suite y memoria

El reporte es una pista, no evidencia.

1. Leé el reporte y el resumen.
2. Abrí **vos** los 3-10 puntos que sostienen el diseño: puntos de entrada, contratos, modelo de datos, archivos que se van a tocar, comandos de verificación, consumidores.
3. Contrastá la línea citada con lo que dice el archivo. Lo que no se puede verificar no entra.
4. **Runner y CI**: confirmá si el repo (o cada repo del workspace) tiene runner de tests, con qué comando (completo y de tests afectados), y si hay una CI que corra la suite completa en la nube. Si no tiene runner, la pregunta del runner entra en el Paso 3; si no tiene CI, la del servicio. **La cobertura global del repo no dispara nada**: la cadena exige 90% sobre lo que toca cada ola, no sobre el repo entero. Montar la suite completa de un repo es un pedido aparte del humano (`hd-suite-test`), nunca parte de la cadena.
5. Volcá cada hallazgo verificado al histórico del trabajo (`.hd/memory/<trabajo>.md`) como `[hecho]` con `archivo:línea`; al índice, solo si vale para todo el proyecto.
6. **Armá la lista de preguntas y la de auto-decisiones** antes de preguntar nada: cada duda va a una lista o a la otra, según la regla de arriba.
7. Escribí `.hd/<trabajo>/discovery/notes.md` (template en `templates/discovery-notes-template.md`).

## Paso 3 — Preguntas en rondas cortas

**Pocas y que importen.** Las preguntas van en **rondas de hasta 4**, agrupadas por comportamiento o por tema, en un mismo mensaje. Como guía: un cambio chico se resuelve en una ronda y uno mega en dos o tres. Si te encontrás armando una cuarta, la mitad de esas preguntas eran auto-decisiones.

Cada pregunta:

- nace del código, del research y de la memoria, no de la imaginación;
- **se plantea como un caso concreto** cuando es de negocio o de borde: *"Si el pago se aprueba pero el stock se agotó en el medio, ¿qué pasa?"*, no *"¿Cómo manejamos el stock?"*;
- ofrece opciones concretas, **con la recomendada primero y su porqué en una línea**, para que el humano pueda contestar con una letra;
- ofrece siempre la salida *"Necesito más contexto antes de decidir"*;
- va **primero** a lo que cambia alcance o comportamiento, y después al detalle;
- usa lenguaje de producto; un tecnicismo solo si aporta precisión.

Reglas:

- **Si el código o la memoria ya la responden, no la hagas.**
- **Si es una auto-decisión, no la hagas**: va al resumen.
- **Si el humano dice "no sé"**, aplicá la recomendada, marcala como auto-decisión en el resumen y seguí.
- **Si el pedido toca datos existentes**, la pregunta de datos en producción va sí o sí en la primera ronda.
- **Si el repo no tiene runner de tests**, una pregunta por repo con la recomendación de `hd-suite-test`: qué runner encaja en ese ecosistema y por qué, y las 2 o 3 opciones con su costo. La respuesta va al índice como `[decidido] Suite <repo>: <runner> ...`. Así `hd-implement` monta la infraestructura (modo mínimo) sin volver a preguntar.
- **Si el repo no tiene CI** que corra la suite, en la misma ronda va la pregunta del servicio, con la recomendación de `hd-suite-test`: **GitHub Actions**, por ser el más barato, y las alternativas que encajen con dónde vive el repo. Se explica en una línea por qué: la suite completa nunca corre en local (puede tardar de 20 a 50 minutos y tomar toda la máquina), así que sin CI no corre en ningún lado. La respuesta va como `[decidido] CI <repo>: <servicio>`.
- **Fuera de Claude Code, si la memoria no tiene los modelos por rol para este harness**, la pregunta va en la primera ronda (ver "Modelos por rol"). Una sola vez por proyecto y harness.
- **El resumen visual** va en la última ronda, como pregunta corta: *"¿Querés que al cerrar arme el resumen visual del cambio (una web con el antes y el después, el flujo nuevo, las piezas y cómo probarlo)?"*. Opciones: sí / no / sí, siempre en este proyecto / no, nunca en este proyecto. La respuesta va a la memoria como `[decidido] Resumen visual: sí | no (este trabajo | siempre en el proyecto)`. Si la memoria ya tiene una preferencia de proyecto, no se pregunta.
- **Cada respuesta se vuelca el mismo turno** a la memoria como `[decidido]` y a `notes.md`.

La etapa de preguntas cierra cuando no queda ninguna decisión del humano abierta.

## Paso 4 — Prototipo visual con equipo

Si el trabajo toca interfaz —vista nueva, componente, flujo o cambio de lógica visible—, el prototipo es el contrato visual que el humano aprueba. **Se construye rápido, con un equipo de hasta 5 subagentes coordinados**, cada uno con el modelo de calidad/precio.

### Reparto

- El orquestador parte el prototipo en piezas disjuntas: pantallas, componentes, estados (vacío, carga, error, éxito), flujos, datos mock.
- **Una pieza, un agente** (`proto-<pieza>`), máximo 5. Cada uno escribe solo sus archivos.
- **Un solo escritor por archivo compartido**: el `index.html`, el CSS base y cualquier archivo de integración se asignan a un agente.
- **Interfaces congeladas antes de arrancar**: nombres de archivos, clases y puntos de inclusión.
- **Todos conocen el reparto completo.** Pueden leer el trabajo de los demás, nunca editarlo.

### Contrato del prototipo

- **Dónde**: `.hd/<trabajo>/prototype/`, con `index.html`, estilos, JS si hace falta y un `README.md` (template en `templates/prototype-readme-template.md`).
- **Qué**: estático, sin build ni dependencias, que se abra con doble clic.
- **Qué refleja**: la lógica nueva, la vista nueva, los estados, las validaciones, **los casos borde que el humano decidió** y los flujos principales.
- **Qué usa**: datos mock realistas y el lenguaje visual del producto.
- **Qué no hace**: no toca el producto, no implementa backend, no se copia al código final.

El orquestador integra, abre el prototipo y lo revisa contra las respuestas del humano. **Una sola ronda de corrección.**

Si no hay UI, decilo: *"Sin UI, no hay prototipo; el contrato visual no aplica."*

## Paso 5 — Resumen único y aprobación

**El humano no revisa el spec a mano: este resumen es su contrato real.** Es **un solo mensaje y una sola aprobación**, que reúne los comportamientos, las auto-decisiones y el prototipo. El spec de la fase 2 lo transcribe fielmente: nada puede aparecer en él que no esté acá.

El resumen trae, en lenguaje de producto:

1. **Qué se va a construir y por qué**, en tres o cuatro líneas.
2. **Cada comportamiento nuevo o cambiado**, uno por bloque corto:
   - **Dispara**: qué hace el usuario o qué evento lo inicia.
   - **Hace**: qué pasa por detrás (datos que se guardan, mensajes, procesos, costos).
   - **Muestra**: qué ve el usuario antes, durante y después.
   - **Si falla o no se cumple**: errores, rechazos, bordes, con lo que el humano decidió en las preguntas.
   - **No cambia**: lo que queda igual.
3. **Auto-decisiones**: la lista de lo que decidiste vos, una línea cada una con el porqué, para que el humano corrija lo que no le cierre. Sin esta lista, el resumen no es transparente.
4. **Tests**: cada ola termina con tests que cubren el 90% de lo que toca; si falta el runner o la CI, antes de la ola 1 se monta solo la infraestructura con `hd-suite-test` (modo mínimo). En local corren solo los tests afectados; la suite completa, en la CI.
5. **Alcance**: qué entra, qué no entra y qué no se puede romper.
6. **Criterios de aceptación**, **riesgos** y **datos en producción** si aplica.
7. **El prototipo**: cómo abrirlo y qué mirar.
8. **Los modelos por rol**: la tabla de Claude Code, o los que eligió el humano en este harness.
9. **El modo** (directo, chico o mega) y por qué.
10. **Resumen visual al cierre**: sí o no, según lo que respondió.

Pedí una aprobación explícita: *"¿Aprobás este resumen, las auto-decisiones y el prototipo?"*. Opciones: aprobar, corregir.

- **Si corrige un comportamiento o una auto-decisión**: actualizá la memoria y las notas, ajustá el prototipo si hace falta y volvé a mostrar **solo lo que cambió**. No se rehace el resumen entero.
- **Si la corrección abre una pregunta nueva de negocio**: una ronda corta, y de nuevo solo lo que cambió.
- **Si aprueba**: registrá la aprobación en `notes.md` y en la memoria (`[decidido] aprobado: resumen + auto-decisiones + prototipo, fecha`), volcá las auto-decisiones a la memoria como `[decidido] ... — modelo, aprobado con el resumen` y **cargá la skill `hd-spec` vos mismo**.

**Ese es el último punto de decisión humana** hasta el cierre. `hd-spec` deja el paquete y le pide al humano que abra una conversación nueva con `hd-implement`; desde ahí, cada fase le deja la línea para abrir la siguiente, sin preguntarle nada.

## El modo sigue al alcance

El modo (directo, cambio chico, mega cambio) **sigue al alcance aprobado, en las dos direcciones**:

- **Sube** si aparece complejidad oculta: el cambio chico toca contratos, datos en masa, módulos enteros o consumidores que no se veían.
- **Baja** si el alcance se achica: por ejemplo, era mega porque sumaba un módulo de autenticación y el humano decidió que eso no entra en este trabajo.

Cada cambio de modo se anota con su motivo en las notas y se muestra en el resumen. Lo que no baja el modo es el apuro: "ya casi está" no es un motivo.

## Reglas duras

1. **Esta fase no edita código.** No hay código de producción en discovery.
2. **Al humano se le pregunta lo que es suyo**: negocio, comportamiento, bordes, qué pasa si no se cumple, alcance, datos, costos. Lo técnico lo decide el modelo y lo declara.
3. **Rondas de hasta 4 preguntas**, agrupadas, con la recomendada primero y la salida de "necesito más contexto".
4. **La memoria se consulta antes y se escribe después.** Nada se busca dos veces ni se pregunta dos veces.
5. **El research se delega; la verificación del camino crítico es del orquestador.**
6. **Si el repo no tiene runner o CI, el runner y el servicio de CI se deciden acá.** Nunca en una fase autónoma.
7. **Un resumen, una aprobación.** Comportamientos, auto-decisiones y prototipo se aprueban juntos.
8. **Lo que el humano aprueba es lo que se escribe.** Ni una coma de alcance que no esté en el resumen aprobado.
9. **Un pedido, un trabajo.** Si el humano mezcla objetivos, lo partís o lo hacés explícito antes de seguir.
10. **El prototipo se arma con equipo y se integra una sola vez por ronda.**
11. **El orquestador no escribe código de producción.**
12. **Cada subagente se despacha con el modelo de su rol**: la tabla fija en Claude Code; en otro harness, el que eligió el humano. Fable, solo pedido por nombre.
13. **Después de la aprobación no se pregunta nada más.**

## Lo que NO se hace en esta fase

- No se escribe código de producción ni tests.
- No se escribe el spec antes de la aprobación.
- No se toma el reporte del research como verdad sin verificarlo.
- No se pregunta lo que el código, la memoria o una auto-decisión razonable ya resuelven.
- No se aplica en silencio una decisión con costo alto: se pregunta.
- No se usa Fable (ni un modelo por encima de Opus) sin que el humano lo pida por nombre.
- No se vuelve a preguntar después de la aprobación.

## Si dudás de un atajo

Las excusas habituales para saltear una regla, y por qué no valen, están en `reference.md` (en esta misma carpeta). No hace falta leerlo para correr la skill.
