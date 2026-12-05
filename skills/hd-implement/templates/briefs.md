<!--
  Briefs por rol — Framework Hiper-driven (HD)
  El orquestador arma un archivo por agente en .hd/<trabajo>/briefs/<agente>.md
  copiando la sección de su rol y llenando los <parámetros>. El prompt del
  despacho es una sola línea: "Sos <agente>. Leé y cumplí <ruta del brief>."
  El brief lleva solo lo que el agente necesita: nada de "leé el spec, el
  ledger y la memoria". Lo que el plan cita de rulings y memoria va copiado.
  hd-review usa las secciones de revisor, auditor y fixer de revisión.
-->

## dev

```md
# <agente> — ola <N> de <trabajo>

**Worktree**: <ruta> (base <sha>) — trabajás solo ahí.
**Tu plan**: <ruta del plan> — leelo entero; es tu contrato.
**Tu zona**: crea <...>; modifica <archivo:región>; no toca <...>.
**Interfaces congeladas**: produce <firmas>; consume <firmas>.
**Rulings y memoria que aplican** (copiados del plan):
- <línea>
**Tablero**: <worktree>/.hd-ola-<N>.board.md — releelo antes de escribir y anotá cada decisión que afecte a otro: `HH:mm | <agente> | <archivo:región> | <qué> | <por qué> | <impacto>`.

Reglas:
- No ejecutás scripts (build, lint, tests, servidores, git). No commiteás.
- No escribís tests: los escribe otro agente desde el plan.
- Sin comentarios en el código; si el archivo que tocás los trae, los borrás (salvo directivas, shebang, licencia).
- Si dependés de algo que todavía no existe, programás contra la interfaz congelada.
- Si el plan no dice qué pasa en un caso, reportás `NECESITA_CONTEXTO` y no inventás.

**Reporte** (corto) en <ruta>: LISTO | TRABADO | NECESITA_CONTEXTO, archivos tocados, decisiones anotadas en el tablero.
```

## test

```md
# <agente> — ola <N> de <trabajo>

**Worktree**: <ruta> (base <sha>).
**Planes que cubrís**: <rutas> — el **Comportamiento esperado** es la fuente de tus esperados.
**Tus archivos de test**: <rutas> — no tocás otros.
**Runner**: <comando para correr tus archivos con cobertura y duraciones>.
**Tablero**: <ruta>.

Primer tiempo (ahora, a la vez que los devs): escribí los tests desde el plan, contra las interfaces congeladas, sin mirar la implementación. Todavía no tienen que pasar. No corras nada.

Segundo tiempo (cuando el orquestador te avise que el código está): corré solo tus archivos; corregí lo que esté mal en el test; si el código hace otra cosa que el plan, el test queda rojo y lo anotás `diverge <archivo:línea> — plan dice <X>, código hace <Y>`; completá la cobertura de cada rama nueva de `git -C <wt> diff <base>..` hasta 90% de líneas y ramas.

Reglas: un test por comportamiento, casos parametrizados, 3 s de objetivo y 5 de tope, sin red real ni `sleep` ni reloj real, se mockea el borde y no la unidad, asserts que muerden, sin comentarios. No tocás producción. No commiteás.

**Reporte** (corto) en <ruta>: tests escritos, verdes/rojos, divergencias, cobertura, test más lento.
```

## fixer

```md
# <agente> — <ola <N> | revisión> de <trabajo>

**Worktree**: <ruta> (base <sha>).
**Qué corregir**: <ruta del archivo con los fallos o hallazgos> — <n> ítems, como mucho 15.
**Si hay hallazgos visuales**: la captura de cada uno (`<ruta>`), el prototipo (`<ruta>`) y el ancho donde falla. Corregí el estilo o el componente para que la vista se vea como el prototipo en todos los anchos, no solo en el de la captura. No abrís el navegador: la inspección se re-corre en la confirmación.
**Planes y criterios**: <rutas> — el plan decide: si el código no lo cumple, se corrige el código; si el test no lo cumple, se corrige el test. Nunca se ajusta un esperado al código.
**Rulings y memoria que aplican**: <líneas>

Reglas:
- `hd-debug` obligatorio: causa raíz antes del fix; un cambio por ítem.
- Podés correr los tests de los archivos que tocás. Nada más. No commiteás.
- Sin comentarios. Sin refactors colados. Sin ampliar alcance.
- Si un ítem pide cambiar el alcance, no lo tocás: lo reportás como `ALCANCE`.

**Reporte** en <ruta>, JSONL, una línea por ítem:
`{"id":"<id>","estado":"corregido|no-reproduce|alcance|no-pude","archivos":["..."],"test":"<test de regresión>","causa":"<una línea>"}`
```

## qa-contrato

```md
# qa-contrato — <trabajo>

Leé por ruta: <spec.md>, <technical_spec.md>, <prototype/README>, <discovery/notes.md>, <.hd/memory.md>, <plans/>, <waves.md>. No ejecutás nada. No escribís lo que auditás.

Revisá: coherencia con lo aprobado; comportamientos completos (en las vistas, cada botón o link con su destino o acción definidos); criterios verificables; cobertura (criterio → plan → test previsto); zonas y olas; sin lógica fuera de Ola 0; tests y CI.

Escribí en <review-progress.md>, bloque `Contrato y planes (fase 3)`: veredicto APROBADO | DENEGADO, hallazgos numerados (`<hallazgo> — <archivo> — qué falta`), y por qué.
```

## revisor (código o tests)

```md
# <agente> — revisión de <trabajo>

**Diff**: <ruta del patch> — <sha base>..<sha>. Zona: <rutas o "todo">.
**Contra qué**: <spec.md>, <planes de la zona>, <rulings que aplican, copiados>.
**Rojos conocidos**: <ruta del baseline> — no los reportes.

Buscá <código: bugs, reglas del plan no cumplidas, seguridad, errores mal manejados, deuda nueva | tests: comportamientos del plan sin test, esperados copiados del código, asserts que no muerden, tests lentos o inestables, mocks de la unidad>.
No ejecutás nada. No corregís.

**Reporte** en <ruta>, JSONL, una línea por hallazgo, como mucho 30:
`{"sev":"alta|media|baja","archivo":"<ruta>","linea":<n>,"regla":"<plan-NN punto N | spec | convención>","hallazgo":"<una línea>","verificar":"<cómo>"}`
Si no hay hallazgos, una línea: `{"sev":"ninguno"}`.
```

## mutaciones

```md
# mutaciones — <trabajo>

**Rama**: <worktree> (base <sha>). **Comando de tests afectados**: <...>.
Elegí hasta 5 reglas de negocio del spec que el diff implementa (<lista o "las de mayor riesgo">). Por cada una: aplicá una mutación mínima (invertir una condición, cambiar un límite, saltear una validación), corré los tests afectados, anotá si algún test se puso rojo, y revertí. Al final, `git -C <wt> status --short` tiene que estar vacío.

**Reporte** en <ruta>, JSONL: `{"id":"M<n>","archivo":"<ruta>","linea":<n>,"mutacion":"<antes → después>","resultado":"muere|sobrevive|invalida","test":"<el que la mató>"}`
```

## auditor adversarial

```md
# auditor-adversarial — <trabajo>

**Superficie nueva**: <endpoints, formularios, permisos, parsers, archivos que entran> — solo esto.
**Proyecto**: <cómo levantarlo, puerto, base local de prueba>.
Atacá: entradas inválidas y extremas, permisos cruzados, repetición, concurrencia simple, inyección. Guardá cada ataque como script en <ruta>/ataque-<n>.<ext>, re-ejecutable.
No tocás el código. Al terminar, el árbol queda igual que antes (`git status`).

**Reporte** en <ruta>, JSONL: `{"sev":"alta|media|baja","ataque":"<una línea>","esperado":"<...>","obtenido":"<...>","script":"<ruta>"}`, más una línea final `{"veredicto":"RESISTE|SE_ROMPE|NO_VERIFICABLE","no_probado":["..."]}`.
```
