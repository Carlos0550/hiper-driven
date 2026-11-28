# Hiper-driven (HD)

**HD** es un framework de trabajo con agentes. Un **orquestador** descubre, especifica, orquesta, commitea y cierra; los **subagentes** investigan, arman el prototipo, implementan, revisan, auditan visualmente y corrigen. El humano aparece **solo en discovery**: trae el pedido, confirma los comportamientos nuevos y aprueba el resumen y el prototipo. Después, la cadena corre sola hasta el cierre. Fuera de la cadena hay tres puertas más para el humano: la vía rápida (`hd-fast-implement`), la suite real (`hd-e2e`) —la app entera probada como una persona— y la lupa (`hd-logic-comprehension`), que explica visualmente cualquier flujo que se quiera entender.

Dos pilares:

- **SDD — Spec Driven Development**: ningún código se escribe sin un contrato que diga *qué*, *por qué* y *cómo se valida*.
- **Verificación en tres capas**. **Estática**: build + lint + estándares en cada ola. **Semántica**: revisores independientes leen el diff contra el spec. **Visual**: un recon levanta el proyecto y entre 2 y 4 auditores prueban la feature por áreas, como un humano, con presupuesto en turnos. El alcance es la feature, nunca la app entera: eso es `hd-e2e`, y lo corre el humano. **No hay tests**: no se escriben, no se piden y no se aceptan.

El objetivo: **poder confiar en un trabajo hecho 100% por agentes**. Sin tests, esa confianza viene de contratos versionados, olas chicas, memoria compartida, evidencia fresca y revisores que nunca son opcionales.

---

## Cómo trabaja

```
                    HUMANO
              (pide y aprueba el prototipo)
                          |
                     ORQUESTADOR
          (descubre, especifica, orquesta,
           commitea, corre gates, cierra)
                          |
     +----------+---------+---------+-----------+
     |          |                   |           |
 research-*  prototipo (≤5)   teams (2-5)
                                 |
                            revisores (1 por ola, todos)
                                 |
                            fixer de código
                                 |
                    recon → auditores por área (UI o API)
                                 |        (si la auditoría falla)
                              fixers  ←──┘
```

| Quién | Qué hace | Qué no hace |
|---|---|---|
| **Orquestador** | Discovery, contrato, olas, despacho, integración, commits, gates y cierre | **No escribe código de producción** |
| `research-<área>` | Investiga el sistema y devuelve evidencia con archivo:línea | No decide, no edita, no commitea |
| `proto-<pieza>` | Arma su parte del prototipo visual (hasta 5 en paralelo) | No toca el producto, no implementa |
| `qa-artefactos` | Audita el paquete antes de implementar | No escribe el paquete |
| **Team** (`dev-<zona>`) | Implementa su zona en el worktree compartido, en paralelo con el resto, y deja sus decisiones en el tablero | No sale de su zona sin anotarlo, **no ejecuta scripts**, no commitea |
| **Revisor** (`revisor-ola-<N>`) | Lee el diff de su ola y escribe hallazgos | No corrige, no ejecuta |
| **Recon** (`recon-auditoria`) | Levanta y verifica el entorno, consigue credenciales, decide modo UI o API y propone las áreas | No audita la feature |
| **Auditor de área** (`auditor-auditoria-<área>`) | Prueba su área como un humano: UI, o API con `curl`/`fetch` si no hay frontend | No sale de su área, no edita el producto |
| **Fixer** (`fixer-*`) | Corrige hallazgos, uno por uno | No rediseña, no audita, no commitea |

**El orquestador conduce; los subagentes hacen.** Ningún cambio de código de producción lo escribe el orquestador: siempre lo hace un implementador o un fixer.

## La memoria del proyecto

`.hd/memory.md` es la memoria compartida del proyecto: hechos verificados y decisiones del humano, en un archivo append-only que **escribe solo el orquestador** y **leen todos los subagentes**.

- Antes de investigar o preguntar, se consulta: lo que ya está ahí no se vuelve a buscar ni se vuelve a preguntar.
- Cada hallazgo verificado entra como `[hecho]` con `archivo:línea`; cada respuesta del humano, como `[decidido]`.
- Si algo cambia, se agrega `[corrección]`; no se reescribe el pasado.
- Se commitea con el paquete y sobrevive a la conversación.

## Una sola conversación, sin humano en el medio

Discovery, paquete, implementación, revisión y cierre son una sola cadena. El humano **no vuelve a aparecer** después de aprobar el resumen y el prototipo: ni para aprobar el spec, ni para probar el comportamiento, ni para dar el OK del cierre. Solo lo despiertan un **freno real** (un cambio de alcance, un contrato roto, un diagnóstico que no converge), la **pregunta única por un modelo premium** sin permiso previo en implementación, o el reporte final. **El presupuesto de contexto no es una pausa**: si al orquestador se le acorta el contexto, delega más, lee por ruta y sigue; nunca entrega la fase a mitad de camino ni saltea la auditoría visual para ahorrar. Fuera de la cadena, en cambio, es él quien decide cuándo correr `hd-fast-implement` o `hd-e2e`; la lupa (`hd-logic-comprehension`) se activa sola cuando pide entender algo.

La fuente es el paquete, no el chat: el orquestador relee el spec, el technical spec y los planes, y verifica el código antes de despachar.

## Las 5 fases

```
hd-discovery --> hd-spec --> hd-implement --> hd-review --> hd-close
   Fase 1         Fase 2       Fase 3          Fase 4        Fase 5
   humano         contrato      teams           revisión      cierre
   aprueba        + QA          + gate          + visual      automático
```

### Fase 1 — Discovery (la única con humano)

El humano invoca la skill con su pedido. El orquestador:

1. **Delega un research automático** (`research-inicial`) que busca todo lo relacionado: qué existe, dónde vive, quién lo consume, qué se rompe si cambia. El reporte vuelve con `archivo:línea`, y el orquestador **verifica a mano** los 3-10 hallazgos que sostienen el diseño.
2. **No asume nada**, de a una pregunta por turno. Lo existente se lee del código y la memoria; lo nuevo se confirma siempre, aunque parezca obvio: el nombre exacto del bucket y si es privado o público, si hay datos en producción, proveedor de object storage o base de datos, entornos, permisos, límites.
3. **Convierte cada hallazgo y cada respuesta en memoria** (`.hd/memory.md`): no se vuelve a buscar ni se vuelve a preguntar.
4. **Arma el prototipo visual con hasta 5 subagentes coordinados**, cada uno dueño de una pieza y sus archivos, con interfaces congeladas y un solo escritor por archivo compartido.
5. **Explica con lujo y detalle cada comportamiento nuevo** —qué lo dispara, qué hace, qué muestra, qué pasa si falla, qué no cambia— y pregunta *"¿es esto exactamente lo que se requiere?"*.
6. **Pide la aprobación del resumen y del prototipo.** El humano no revisa el spec a mano: el resumen final es su contrato real, y el spec es su transcripción fiel. Ese OK es el **último punto de contacto humano**: con la aprobación, carga `hd-spec` y la cadena sigue sola.

Si el harness expone un catálogo de modelos (`list_subagent_models`), discovery lo consulta para saber qué modelos hay —**el catálogo no publica precios**: los precios y la calidad se averiguan buscando en internet, en las páginas oficiales de cada provider—, arma la estrategia por tipo de tarea y la aprueba con el resumen: research con el más barato y/o rápido, implementación con el mejor calidad/precio, auditoría con el de mayor calidad. Los modelos de más de 5 USD por millón de tokens (cualquier precio publicado) solo se usan con permiso explícito del humano.

Un **spike** (validación de una idea) termina en discovery con una recomendación y no genera paquete.

### Fase 2 — El paquete de contrato (autónoma)

Con el resumen aprobado, el orquestador escribe `spec.md`, `technical_spec.md`, los planes, el prototipo, el ledger y el QA. **No vuelve a preguntar**: las dudas se resuelven con la memoria, con el código o con un `Ruling` en el ledger; solo un cambio de alcance lo despierta.

Un **subagente QA** independiente audita el paquete. Con verde, el orquestador commitea el paquete, lo respalda y **sigue con la implementación**, sin pausa.

### Fase 3 — Implementación con teams (autónoma)

El orquestador re-deriva el paquete contra el código, corre el baseline y arma las **olas** en `waves.md`. El modelo cambió:

- **Cada ola es un team de 2 a 5 agentes trabajando a la vez en un mismo worktree**, como un equipo: cada uno con una zona precisa (archivos y regiones), interfaces congeladas y un **tablero de la ola** donde todos escriben qué hicieron y por qué. Si dos se pisan, el segundo lee el motivo y corrige o integra en vez de sobrescribir. El corte se hace para que las piezas arranquen juntas: un agente esperando es una ola más lenta.
- **Las olas van secuenciales.** Se paraleliza **dentro** de la ola, no entre olas: un daño queda contenido en una ola y no se multiplica.
- **Los agentes no ejecutan scripts**: ni build, ni lint, ni tests, ni servidores, ni git. El orquestador consolida, commitea y corre el gate.
- **Esta fase no tiene revisor.** La revisión independiente es la fase 4.
- **Cada agente lleva el modelo que corresponde a su tarea** según el catálogo y la estrategia aprobada en discovery. Si hace falta un premium (más de 5 USD/M) sin permiso previo, se pregunta **una sola vez** —la única excepción a la autonomía de la fase—; si no, se usa el mejor dentro del presupuesto.

Por ola: team → consolidación → commit → gate (build + lint + estándares) → una corrección con fixer si hace falta → worktree borrado. La ola siguiente espera esa evidencia, no al humano: arranca sola. Si el repo mantiene la suite de `hd-e2e`, la ola también deja su catálogo al día: el caso entra en el mismo commit, escrito desde el plan y no desde lo que la app hace.

### Fase 4 — Revisión y auditoría visual (autónoma, en serie)

Dos subfases, **una después de la otra**:

1. **Revisores de código**: uno por ola, **tantos como permita el harness y todos en una sola tanda**. Antes de despachar, el orquestador avisa al humano cuántos agentes lanza y el costo en tokens. Leen el diff contra el spec, el technical spec y el plan, y escriben **solo hallazgos**: sin prosa, sin arreglos, sin ejecutar nada. Si hay hallazgos, **un fixer** los corrige, el orquestador commitea y corre el gate.
2. **Auditoría visual en tres tramos**: recién entonces, sobre el árbol ya corregido, **un recon** acotado (5 min / 8 turnos) levanta y verifica el entorno, consigue credenciales, **decide el modo** y propone las áreas. Después, **entre 2 y 4 auditores por área en paralelo** (6 min / 8 turnos cada uno) prueban lo suyo como un humano: si hay frontend, la UI (login, navegación, controles del flujo, estados, bordes, persistencia); si no, **contra la API con `curl`/`fetch`, como con Postman o APIdog** (auth real, secuencias completas, códigos de error, permisos y persistencia). **Si el navegador no arranca** (sin Docker, `spawn` bloqueado, faltan dependencias, no hay display), cae a **modo API** y declara qué flujos de UI quedaron sin probar como residuales. El orquestador consolida en un solo reporte con veredicto `OK`, `CON_FALLOS` o `NO_VERIFICABLE`, y **cada pasada commitea su evidencia con el veredicto**: script, log y capturas no esperan al cierre.

Revisores, recon y auditores se despachan con el **modelo de mayor calidad disponible y permitido** de la estrategia: sin tests, su lectura es la garantía. Esta fase no vuelve a preguntar por modelos. Los revisores además marcan el **drift** del catálogo de `hd-e2e` (cambió el comportamiento y no el caso) y el auditor anota qué casos ejercitó y qué caminos encontró sin caso: el catálogo se mantiene entre corridas, no solo cuando alguien lo corre.

Si la auditoría visual encuentra fallos, **un fixer** los corrige, el orquestador commitea y corre el gate, y **los mismos roles re-ejecutan los mismos scripts sobre la feature completa**. Si sale bien, se cierra; si no, freno real con diagnóstico. No hay segunda ronda.

### Fase 5 — Cierre (automática)

Cuando la revisión y la re-prueba están en verde: limpiar worktrees y stashes, **armar siempre el resumen visual del cambio** —una web estática de tres archivos (`index.html`, `styles.css`, `app.js`) en `.hd/<trabajo>/resumen-visual/` que muestra el antes y el después, el flujo del comportamiento nuevo, los arreglos, las piezas y cómo probarlo—, commitear los artefactos que falten junto con esa página, pushear la rama de trabajo **solo si es nueva**, borrar la rama de respaldo y rendir cuenta de los rulings. Los commits por ola se conservan. **Nunca `--force`; `main` y ramas ajenas no se pushean sin autorización.**

## El paquete de contrato

Todo vive en `.hd/`:

```
.hd/
├── memory.md                # memoria del proyecto: hechos y decisiones (compartida)
└── <trabajo>/
    ├── spec.md              # contrato con el humano
    ├── technical_spec.md    # brief para la implementación
    ├── plans/               # unidades de ejecución, con comportamiento esperado
    ├── prototype/           # referencia visual (solo si hay UI), con README
    ├── discovery/           # notas y reporte de research
    ├── waves.md             # plan de olas y teams (fase 3)
    ├── ledger.md            # decisiones, evidencia, rulings
    ├── review-progress.md   # QA del paquete, revisión, auditoría visual y re-prueba
    ├── resumen-visual/      # web que explica el cambio (fase 5): index.html, styles.css, app.js
    ├── reports/             # reportes de implementadores, revisores, auditor y fixers
    └── logs/                # salidas largas de build/lint (no se commitea)
```

| Archivo | Para quién | Qué contiene |
|---|---|---|
| `memory.md` | todos | hechos verificados y decisiones del humano; se consulta antes de investigar o preguntar |
| `spec.md` | humano y revisores | qué, por qué, alcance, criterios verificables, Q&A, riesgos, datos, prototipo, enmiendas |
| `technical_spec.md` | implementación | misión, contexto verificado, contratos, mapa de planes/olas/teams, resultado esperado, verificación, trampas |
| `plans/` | implementadores y revisores | archivos exactos, interfaces, dependencias, comportamiento esperado, criterios |
| `prototype/` | humano, revisores e implementadores | referencia visual y de comportamiento; no se copia al producto |
| `discovery/` | orquestador | notas y reporte de research con archivo:línea |
| `waves.md` | orquestador | re-derivación, teams por ola, olas, enmiendas y rulings |
| `ledger.md` | todos | baseline, olas, evidencia, pushes, rulings, enmiendas |
| `review-progress.md` | todos | QA del paquete, revisión por ola, auditoría visual, corrección y re-prueba |
| `resumen-visual/` | humano | web estática que explica el cambio final: antes/después, flujo, arreglos, piezas, cómo probarlo y rulings |

Los **worktrees** no viven acá: van en `.git/hd-wt/<trabajo>/`, fuera del árbol de trabajo, para que `git add -A` no se los lleve al commit. Los **logs** tampoco se commitean.

## Los modos y el tamaño del trabajo

| | Directo | Cambio chico | Mega cambio |
|---|---|---|---|
| Señales típicas | 1-2 archivos, sin contratos nuevos, sin datos | Unas pocas piezas acotadas, un plan | Refactor masivo, módulos enteros, contratos compartidos, datos sensibles o en masa |
| Research | 1 área | 1 área | 1-3 áreas |
| Spec / technical spec | Breve | Breve | Completo |
| Planes | Uno, mínimo | Uno | Varios |
| Olas | Una, team chico | Una, team chico | Varias, secuenciales; team de hasta 5 por ola |
| Prototipo | Si hay UI | Si hay UI | Si hay UI |
| Revisión | Revisores de ola + auditor visual | Revisores de ola + auditor visual | Revisor por ola + auditor visual |
| Datos en producción | No aplica: si toca datos, sube a mega | Preguntar si aplica | Preguntar siempre; ola de datos al final, sola, con respaldo y prueba en seco |

**El default es el modo más chico que no mienta**, y el team más grande que no se pise. La señal decisiva para mega es **"¿puede dejar el sistema inconsistente a mitad de camino?"**.

**Ratchet (unidireccional):** si aparece complejidad oculta, el trabajo **sube** de categoría (directo → chico → mega). Nada baja: "ya casi está" es una alarma, no un argumento.

## Los gates

| Gate | Quién | Qué mira | Si falla |
|---|---|---|---|
| **G0 — Paquete** | `qa-artefactos` | coherencia con lo aprobado, criterios verificables, planes completos, technical spec suficiente, prototipo, teams, sin lógica ni tests | una corrección; si sigue rojo, no se implementa |
| **G1 — Ola (estático)** | orquestador | build + lint + estándares en la rama consolidada, contra el baseline | una corrección con fixer + `hd-debug`; si sigue rojo, freno real |
| **G2 — Revisión (semántico)** | un `revisor-ola-<N>` por ola, todos los que permita el harness, en una sola tanda | seguridad, lógica, trampas, desviaciones, comportamiento esperado, prototipo, estándares, footprints | una corrección única con fixer; no hay segunda ronda |
| **G3 — Auditoría visual** | `recon-auditoria` + 2-4 `auditor-auditoria-<área>`, **después de G2 y de sus correcciones** | la feature de punta a punta, por áreas: UI, o API con `curl`/`fetch` si no hay frontend (auth, CRUD, errores, permisos, persistencia) | una corrección con fixer; después se re-prueba entera |
| **G4 — Cierre** | orquestador | revisores sin hallazgos abiertos + re-prueba visual OK + gate limpio + resumen visual abierto sin errores | freno real con diagnóstico al humano |

**Los revisores y el auditor visual nunca son opcionales.** Sin tests, son la única lectura del trabajo. La independencia es parte del gate: el que implementa no revisa, el que revisa no corrige, el que corrige no audita.

La suite `hd-e2e` **no es un gate de la cadena**: la corre el humano cuando quiere y su veredicto es evidencia para su decisión, no una puerta automática. `hd-review` sub2 sigue auditando la feature del trabajo; `hd-e2e` audita la app entera.

## Reglas de oro (no negociables)

1. **El contrato manda.** Ningún código sin paquete aprobado. Ni el spec ni los planes contienen lógica ni implementaciones; única excepción: firmas, tipos, constantes y formatos cuando son contrato (Ola 0).
2. **Las preguntas se hacen de a UNA por turno**, siempre con la opción *"Necesito más contexto sobre lo que me estás preguntando antes de decidir"*. Solo en discovery, más la pregunta única por modelos premium sin ruling previo en implementación.
3. **No se asume nada.** Lo existente se lee del código y la memoria; lo nuevo se confirma siempre, aunque parezca obvio. Cada comportamiento nuevo se explica con lujo y detalle y se confirma antes de la aprobación; el resumen final es el contrato real del humano.
4. **El comportamiento esperado va antes que el código.** El plan fija en prosa qué debe hacer el código —entradas, salidas, casos borde, errores— y el revisor audita contra ese texto. Sin tests, es la única fuente de verdad semántica.
5. **En HD, el framework no escribe tests.** La vía rápida es otra cosa: solo agrega tests si el humano los pide.
6. **Ola 0 (contratos) va sola y se cierra antes de seguir.** No es un checkpoint humano: al cerrar con commit y gate verde, la ola siguiente se despacha en el mismo flujo; las decisiones van como `Ruling:` al ledger.
7. **El paralelismo vive dentro de la ola.** Cada ola es un team de 2 a 5 agentes trabajando a la vez en el mismo worktree, con zonas (archivos y regiones) disjuntas, interfaces congeladas y un **tablero** donde cada uno deja sus decisiones; si comparten archivo, hay un dueño por región. **Las olas van secuenciales**: se paraleliza el trabajo, nunca olas enteras.
8. **La ola de datos va última, sola, nunca en paralelo**: confirmación de datos en producción + respaldo + prueba en seco.
9. **El orquestador no escribe código de producción.** Lo escriben los implementadores y fixers. **Los subagentes no ejecutan scripts**: no compilan, no lintean, no corren tests ni servidores. Solo el orquestador corre el gate y commitea; la única excepción es el auditor visual, que ejecuta para probar.
10. **Una corrección por gate.** Gate de ola, revisión y auditoría visual comparten una sola pasada de corrección. Si después de corregir sigue rojo, es **freno real**. Para bugs, **3 fixes fallidos = cuestionar la arquitectura**.
11. **La unidad es la ola.** Un worktree, un commit, un gate por ola. El commit va **antes** del gate: es la base sobre la que corre la evidencia y trabaja el fixer.
12. **Nunca push de `main`, de una rama ajena o de un PR sin autorización explícita.** El único push automático es el respaldo temporal a `hd-backup/<trabajo>` y la rama de trabajo nueva al cerrar. Nunca `--force`.
13. **Ninguna afirmación de éxito sin evidencia fresca en ese turno.** "Debería compilar" está prohibido; una corrida verde solo prueba el árbol donde corrió.
14. **La independencia no se negocia.** El revisor no implementó su ola; el auditor visual no participó de la implementación; el fixer no audita.
15. **La memoria compartida se consulta y se actualiza.** Nada se busca dos veces ni se pregunta dos veces. Si no está en `.hd/memory.md`, no existe para el subagente.
16. **El ledger es la memoria del trabajo** (`.hd/<trabajo>/ledger.md`): baseline, olas, evidencia, pushes, enmiendas y `Ruling:`s. Sobrevive a la compactación de contexto.
17. **Los artefactos `.hd/` van al commit.** El paquete en la fase 2, el resto en el cierre; solo quedan fuera si el humano lo pidió o si git los ignora.
18. **Los commits por ola se conservan.** Nadie los colapsa, los squashea ni los reescribe.
19. **El orquestador no le narra el día a día al humano.** Lo que encuentra va al ledger y a `waves.md`; el humano recibe el reporte final o un freno real.
20. **La aprobación de producto es una sola**: el resumen y el prototipo que el humano aprueba en discovery. Después no hay aprobaciones: el QA audita el paquete y el auditor visual valida el comportamiento.
21. **Una conversación, y la fuente es el paquete.** Lo que no se salta es la relectura del paquete y la verificación del código antes de despachar.
22. **El contexto es el costo, no un tope.** Los planes, diffs y logs se pasan por **ruta**, no por contenido; la salida larga va al log y al contexto solo llegan las líneas de fallo. Se administra para llegar al final del trabajo: quedarse corto de contexto **no** habilita cortar la cadena, entregar una fase a medias ni saltear la auditoría visual.
23. **El cierre deja el repo limpio**: ni un worktree, ni un stash del trabajo. La rama de respaldo se borra cuando el trabajo ya está en el remoto; si el push falló, se conserva. El cierre entrega además el cambio explicado en `.hd/<trabajo>/resumen-visual/`.
24. **Cada tarea delegada lleva el modelo que le corresponde** según el catálogo del harness: research el más barato y/o rápido, implementación el mejor calidad/precio, auditoría el de mayor calidad. El catálogo solo lista modelos: **los precios se verifican buscando en internet** (páginas oficiales), nunca consultándole al provider, y un precio no verificable se trata como desconocido. Los premium (más de 5 USD/M en cualquier precio publicado) solo con permiso explícito del humano, registrado en la memoria.
25. **El cierre se explica solo.** Siempre se genera `.hd/<trabajo>/resumen-visual/` —HTML, CSS y JS estáticos— con el antes y el después, el flujo del comportamiento nuevo, los arreglos, las piezas y cómo probarlo. No se pregunta, no se omite y no depende del tamaño del trabajo.
26. **Entender no es tocar.** La lupa (`hd-logic-comprehension`) es solo lectura y **se invoca solo a mano**: documenta el flujo, las reglas, los bordes y los hallazgos en una web, y no arregla nada. El arreglo, si se pide, va por `hd-debug` o la vía rápida.
27. **Ningún comentario en el código.** Ni explicativos, ni TODOs, ni separadores de sección, ni cabeceras decorativas: lo que haya que explicar va al ledger, a la memoria, al plan, al tablero o al reporte. Las únicas excepciones son las directivas que el compilador, el linter o el formatter necesitan (`@ts-expect-error`, `eslint-disable`, `noqa`, `prettier-ignore`), el shebang y los encabezados de licencia exigidos. Quien toca un archivo borra los comentarios que traía y ese borrado viaja en el mismo commit; no hay barridos masivos por cuenta propia.

## La suite real: `hd-e2e`

`hd-e2e` es el reemplazo de una suite de tests por una persona. **No es una fase**: no está en la cadena, ninguna skill la encadena y `hd-close` no la espera. **La invoca únicamente el humano**, cuando quiere saber si la app entera sigue funcionando.

- **La primera corrida mapea.** Varios agentes levantan la lógica de negocio, los endpoints, las vistas y los roles, y escriben en `.hd/e2e/` un `app-map.md` y un `casos.md` con **todos los casos de uso**: rol, precondición, pasos exactos, resultado esperado y acción evasiva ante 401, 403, 404, 409, 422, 429, 5xx, timeouts y estados de UI.
- **Las siguientes son incrementales.** Se re-mapea solo lo que cambió contra git y se ejecuta el catálogo como cada rol real —admin, usuario, staff—, por la UI o contra la API.
- **Cualquier desvío es rojo.** Si el resultado difiere de lo que prevé el catálogo, el caso falla y se clasifica en **catálogo mal escrito**, **catálogo desactualizado** o **bug real**. El catálogo se corrige con evidencia; los bugs se entregan al humano. Código de producción no se toca.
- **Solo local, y hay que probarlo.** La app y la base se resuelven a loopback; un túnel SSH o un host con dominio es remoto. Si hay que crear usuarios o sembrar datos, puede usar la base **local** —con respaldo previo y limpieza por namespace— y escribir scripts de utilidad en `.hd/e2e/utilidades/`.
- **Terceros en sandbox o no se usan.** Cada credencial de pagos, mails, storage o IA se inventaría y se clasifica; si parece productiva o puede generar costos, la corrida **se frena** y se pide confirmación explícita servicio por servicio.
- **Pide permiso antes de arrancar.** Es la corrida más cara del framework: el orquestador muestra alcance, agentes, entorno, datos a tocar y costo, y **no ejecuta nada sin un "sí"**.

El catálogo se versiona en git (`app-map.md`, `casos.md`, `estado.md`); las credenciales, los dumps y la evidencia quedan fuera. Cada corrida deja un commit `hd(e2e): ...`, nunca un push.

## La vía rápida: `hd-fast-implement`

Para cambios directos sobre algo ya construido —renombrar, mover una pieza, corregir un comportamiento, arreglar un bug, tocar una migración, sumar una dependencia, o una feature que el humano decide asumir— está `hd-fast-implement`, una **vía rápida fuera de la cadena de 5 fases**.

**La invoca el humano**, en cualquier conversación, cuando quiere velocidad y no trazabilidad. HD no la invoca desde ninguna fase: corre autónomo.

Tiene **cinco pasos por cambio**:

1. **Preguntas cortas**: solo si el pedido es ambiguo, 1-2 preguntas para entender el porqué o el resultado buscado.
2. **Enriquecimiento de contexto**: el agente lee el código, las convenciones, git y la memoria, y abre el registro del cambio.
3. **Implementación**: el **mismo agente** hace el cambio —sin subagentes de trabajo—, relee su diff y commitea.
4. **Auditoría exprés visual**: el agente levanta el proyecto y un **`auditor-fast`** —el único subagente— prueba el cambio en el navegador, o por API si no hay UI, en una sola pasada. Siempre se intenta; reporta y no bloquea.
5. **Entrega**: el humano recibe "probalo así" o "está listo", con la auditoría a la vista. Nada más.

| | HD (flujo completo) | Vía rápida |
|---|---|---|
| Spec, technical spec y planes | Sí | No |
| Prototipo | Si hay UI | No |
| Rama y worktree | Sí | No: trabaja sobre la rama actual |
| Commit | Uno por ola | Uno de código por cambio, más el del registro y la auditoría |
| Revisión | Revisores por ola + auditor visual | **Auditoría exprés**: un auditor, una pasada, se intenta siempre; no bloquea ni corrige |
| Gate y checks | Por ola | No hay gate; se corren solo si el humano los pide |
| Artefactos `.hd/` | Paquete, planes, waves, ledger | Un registro y su evidencia por cambio en `.hd/fast/` |
| Invocación | Al inicio del trabajo | Pedido directo del humano, en cualquier conversación |
| Para qué | Trabajo que tiene que ser confiable | Cambio que el humano asume y prueba, con un mínimo de auditoría |

- **El mismo agente escribe el código**: no se lanzan subagentes para el trabajo; el único subagente es el `auditor-fast`. Revisa su propio diff y commitea.
- **El auditor lleva el modelo calidad/precio** del catálogo. **Los precios se buscan en internet**, nunca consultándole al provider; los premium (más de 5 USD/M publicado) solo con permiso del humano.
- **Cada cambio tiene su commit**; no hay squash ni se reescribe historia.
- **No hay revisión de código ni gate**: hay una **auditoría exprés** que se intenta siempre —un auditor, un recorrido sobre el cambio— y que reporta sin bloquear. No hay revisor, ni fixer, ni corrección automática, ni segunda pasada. La confianza final la pone el humano al probar.
- **Nada bloquea**: si el cambio es grande, riesgoso o mezcla objetivos, no se deriva ni se frena — se **registra el riesgo** y se sigue. La decisión de usar la vía rápida es del humano, y la responsabilidad también.
- **Cada cambio deja un registro** en `.hd/fast/<fecha>-<slug>.md`: qué se pidió, cuándo, por qué, qué se hizo, qué riesgos tiene haberlo hecho por esta vía y qué vio la auditoría exprés.
- **Si el repo mantiene `.hd/e2e/`, el cambio deja el catálogo al día**: el caso entra `NUEVO` en el mismo commit. No es un gate: la auditoría exprés ejercita el caso tocado, pero la suite completa la corre solo el humano.

La vía rápida **no da las garantías de HD**: no hay spec, planes, gate por ola ni revisión. Hay registro, hay commit y hay una auditoría exprés que intenta probar el cambio y reporta lo que vio; no reemplaza la revisión ni la auditoría completas, y la verificación final sigue siendo la prueba del humano.

## La lupa: `hd-logic-comprehension`

Entender una parte de la app también tiene su skill, y no es una fase: cuando el humano la invoca a mano, **`hd-logic-comprehension`** convierte el pedido («armá el mapa del flujo de pago») en una **web estática** —HTML, CSS y JS— que muestra el mapa de capas, el flujo paso a paso, las reglas de negocio, los casos borde, los hallazgos (bugs, validaciones faltantes, riesgos) y el impacto. Se guarda en `.hd/logic/<fecha>-<slug>/` y se abre con doble clic.

- **Se invoca solo a mano, nunca sola.** No se activa con el pedido: «explicame», «cómo funciona», «de qué depende» o «qué pasa si falla» se contestan en el chat, directo. El mapa se arma únicamente cuando el humano nombra la skill o pide a propósito el mapa de lógica; si el agente cree que el caso lo merece, lo ofrece en una frase y espera.
- **Es solo lectura.** No modifica código de producción, no crea rama, worktree, spec, olas ni tests, y no arregla lo que encuentra. Si el humano pide el arreglo, eso es `hd-debug` o `hd-fast-implement`.
- **Cada afirmación lleva `archivo:línea`.** Lo que no se pudo verificar va a Límites; los bugs y las validaciones faltantes se separan de las inferencias.
- **La página es el entregable.** El chat solo resume: qué hace el flujo, los 2-3 hallazgos importantes y la ruta.

## El costo: dónde se va el tiempo

El costo crece con **el contexto del orquestador**, no con el de sus subagentes: los subagentes nacen limpios y mueren al terminar; el orquestador acumula lo que lee. Cuatro reglas lo mantienen acotado:

- **Subagentes para el trabajo pesado**: investigación, prototipo, implementación, revisión, auditoría y corrección las hacen agentes que nacen y mueren. La vía rápida es la excepción: ahí implementa el mismo agente y solo el auditor es subagente.
- **Sin scripts en los subagentes**: el team no compila ni lintea; el orquestador corre el gate una vez sobre la rama. Menos ruido en el contexto y una sola fuente de evidencia.
- **Un worktree por ola**: el team entero comparte el árbol y ve el trabajo de sus compañeros; las dependencias se enlazan por symlink en vez de reinstalarse.
- **Rutas, no contenido**: los planes, los diffs y los logs se leen por ruta.
- **La corrida de `hd-e2e` es cara por diseño** y por eso pide confirmación: varios mapeadores leyendo la app entera y un ejecutor por rol.

## Respaldo temporal y push al cerrar

Un trabajo HD deja un commit por ola. Mientras corre, **cada commit se sube a `hd-backup/<trabajo>`** (si hay remote y la rama no es la default): un corte de luz no puede romper el trabajo. Es un respaldo **temporal**.

Al cerrar, `hd-close`:

- pushea la rama de trabajo **solo si es nueva** (creada para este trabajo), nunca `main` ni una rama ajena;
- borra la rama de respaldo cuando el trabajo ya está a salvo (local y remota); si el push falló, no borra nada; si el trabajo no está en el remoto, borra la local y conserva la remota;
- si el push no aplica o falla, no fuerza nada: lo reporta y conserva el respaldo.

| Pregunta | Respuesta |
|---|---|
| **Dónde** | `hd-backup/<trabajo>`, nunca la rama de trabajo ni `main`. |
| **Cuándo** | Después del commit del paquete (fase 2) y de cada commit de ola o corrección. |
| **Cómo** | `git push <remote> HEAD:refs/heads/hd-backup/<trabajo>`. **Nunca `--force`.** |
| **Si falla** | No frena el trabajo: queda en el ledger y se reporta en el cierre. |
| **Al cerrar** | Se borra; la remota solo si el trabajo ya está en el remoto. |
| **Sin remote o sobre la default** | No hay respaldo: nada sale del repo hasta el cierre. |

## Estructura del repo

```
hiper-driven/
├── README.md
├── LICENSE
└── skills/                    # cada skill es autocontenida: copiás la carpeta y listo
    ├── hd-discovery/          # Fase 1: pedido, research automático, memoria, preguntas, prototipo (≤5), aprobación
    │   ├── SKILL.md
    │   └── templates/         # notas, research, README de prototipo
    ├── hd-spec/               # Fase 2: paquete autónomo y QA
    │   ├── SKILL.md
    │   └── templates/         # spec, technical spec, plan
    ├── hd-implement/          # Fase 3: olas secuenciales con teams de hasta 5 en un worktree
    │   ├── SKILL.md
    │   └── templates/         # waves.md
    ├── hd-review/             # Fase 4: revisores por ola + recon y auditores por área + corrección + re-prueba
    │   ├── SKILL.md
    │   └── templates/         # review-progress.md
    ├── hd-close/              # Fase 5: cierre automático, push de rama nueva, limpieza, respaldo y resumen visual
    │   ├── SKILL.md
    │   └── templates/         # web del resumen visual (index.html, styles.css, app.js)
    ├── hd-e2e/                # Fuera de la cadena: la suite real (solo humano); mapeo, catálogo y ejecución por rol
    │   ├── SKILL.md
    │   └── templates/         # app-map, casos, reporte de corrida, estado, credenciales
    ├── hd-debug/              # Transversal: causa raíz antes que fix
    ├── hd-fast-implement/     # Vía rápida (fuera de la cadena): pedido directo del humano
    └── hd-logic-comprehension/ # Fuera de la cadena: explica un flujo con una web (mapa, reglas, bordes, hallazgos)
        ├── SKILL.md
        └── templates/          # mapa de lógica (index.html, styles.css, app.js)
```

## Instalación

Las skills usan el formato portable `SKILL.md` (frontmatter YAML + markdown), compatible con la mayoría de agentes:

- **Claude Code / agentes con skills nativas**: copiá cada carpeta de `skills/` a tu directorio de skills (p. ej. `~/.claude/skills/`).
- **DeepSeek Harness**: copiá las carpetas a tu directorio de skills y cargalas con la herramienta `skill`.
- **Cualquier otro agente**: el contenido es markdown puro; referenciarlo o pegarlo al inicio del trabajo funciona igual.

Las skills que usan templates los llevan **empaquetados en su propia carpeta** (`<skill>/templates/`, referenciados relativos al SKILL.md): copiando la carpeta de la skill alcanza.

## Contribuir

HD nace de la práctica diaria; si lo iterás y mejorás, los PRs son bienvenidos. Las skills están escritas en español a propósito (es el idioma de trabajo de su autor); una traducción al inglés es una contribución válida.

## Licencia

[MIT](LICENSE).