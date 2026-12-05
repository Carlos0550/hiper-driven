---
name: hd-review
description: "Fase 4 del framework Hiper-driven (HD), autónoma. La invoca el humano en una conversación nueva con la ruta del paquete (hd-review .hd/<trabajo>/), con todas las olas cerradas. Revisión proporcional al trabajo, en una sola tanda: un revisor de código y uno de tests para todo el trabajo (hasta 3 de cada uno, por zona, si el diff es grande); un agente de mutaciones que aplica hasta 5 mutaciones de control sobre las reglas de mayor riesgo; un auditor adversarial solo si el trabajo abrió superficie nueva (endpoints, formularios, uploads, permisos, parsers), que la ataca en local con scripts; y, si el trabajo cambió vistas del frontend, la inspección visual que hace el propio orquestador mientras corre la tanda: un script de Playwright saca capturas en escritorio, notebook y móvil y detecta links muertos, elementos pegados al borde, scroll horizontal, imágenes rotas y errores de consola, y el orquestador mira las capturas contra el prototipo y el spec. Los revisores devuelven hallazgos en JSONL y un script los consolida. Las bajas se registran y no se corrigen. Una sola corrección con fixers en paquetes de hasta 15 hallazgos, un retoque mecánico si hace falta, gate con un script y una sola espera de la CI, que corre la suite completa (nunca en local). Confirmación: las mutaciones que sobrevivían ahora mueren, los ataques que rompían ahora no rompen y la inspección visual vuelve a correr sobre las vistas que fallaban. Si sale bien, carga hd-close en la misma conversación. No hay prueba del humano."
---

# HD — Fase 4: Revisión

Sos el **orquestador**. Esta fase hace que el trabajo de un LLM sea **confiable** con lecturas independientes del mismo trabajo:

- **El código**: ¿hace lo que dice el plan, sin agujeros?
- **Los tests**: ¿protegen ese comportamiento o solo dan verde?
- **El sistema vivo** (si hay superficie nueva): ¿qué pasa cuando alguien hace lo que el código no esperaba?
- **La pantalla** (si cambiaron vistas): ¿se ve como el prototipo, en escritorio y en móvil, y cada elemento lleva a algún lado?

La revisión es **proporcional**: un trabajo chico tiene una revisión chica. Lo que escala con el tamaño son las zonas de revisión, no la cantidad de olas.

```
olas cerradas (conversación nueva)
   ├─ Paso 1 · una tanda: revisor-codigo ∥ revisor-tests ∥ mutaciones ∥ (auditor, si hay superficie nueva)
   │           y, mientras tanto, el orquestador: inspección visual (si cambiaron vistas)
   ├─ Paso 2 · consolidar con un script → hallazgos alta y media a corregir; bajas registradas
   ├─ Paso 3 · una corrección: fixers en paquetes de ≤15 ∥ test-review → commit → gate → CI (una espera)
   ├─ Paso 4 · confirmación: mutaciones, ataques y vistas que fallaban, una vez
   └─ Paso 5 · hd-close en esta misma conversación
```

**No hay humano en esta fase.** Aparece cuando el trabajo está cerrado o si hay un freno real.

## Entrada

Te invocan con `.hd/<trabajo>/`. Leé `estado.md` (tiene que decir `Fase 3 cerrada`), `spec.md` y el índice de la memoria. No leas `ledger.md` entero ni los reportes de las olas: buscá con `grep` lo que necesites. Si una ola no está cerrada, **frená**: vuelve a `hd-implement`.

## Subagentes

| Subagente | Qué hace | Qué no hace |
|---|---|---|
| **Orquestador** | Prepara el material, despacha, **hace la inspección visual**, consolida con el script, commitea, corre el gate | **No escribe producción ni tests** |
| `revisor-codigo[-<zona>]` | Lee el diff de código contra el spec y los planes; hallazgos en JSONL | No corrige, no ejecuta |
| `revisor-tests[-<zona>]` | Juzga los tests contra los planes; hallazgos en JSONL | No corrige, no ejecuta |
| `mutaciones` | Aplica hasta 5 mutaciones de control en un worktree aparte, corre los tests afectados y revierte | No corrige, no toca la rama |
| `auditor-adversarial` | Solo si hay superficie nueva: la ataca en local con scripts re-ejecutables | No edita el producto, no sale de local |
| `fixer-review-<n>` | Corrige un paquete de hasta 15 hallazgos de código o ataques | No toca tests, no commitea |
| `test-review` | Tests de regresión de lo que se corrige, tests débiles y mutaciones sobrevivientes | No toca producción, no commitea |

Ningún revisor ni auditor participó de las olas; el que corrige no revisa. Los briefs salen de `../hd-implement/templates/briefs.md` (secciones revisor, mutaciones, auditor adversarial y fixer) y van a `.hd/<trabajo>/briefs/`.

## Modelos por rol

**Primero, la regla de delegación del proyecto.** Si el proyecto tiene la suya —en `CLAUDE.md`, `AGENTS.md` o `.claude/rules/`, o una skill de delegación que dice aplicarse a las `hd-*` (por ejemplo, subagentes que corren en Ollama)—, esa manda para los roles que cubre, en cualquier harness: quién ejecuta cada rol, con qué modelo y quién escribe los archivos. La tabla de abajo solo completa los roles que esa regla no nombra, y no se pregunta por los que sí nombra. En `waves.md` y en el ledger se anota qué rol fue con qué.

**En Claude Code** (tabla fija, no se pregunta):

| Rol | `model` | Esfuerzo |
|---|---|---|
| `mutaciones` | `haiku` | medium |
| `fixer-review-<n>`, `test-review` | `sonnet` | medium |
| `revisor-codigo`, `revisor-tests`, `auditor-adversarial` | `opus` | high |

Fable (o cualquier modelo por encima de Opus) solo si el humano lo pidió por nombre para un rol y está como `[decidido]` en la memoria.

**En otro harness**: los modelos que eligió el humano (`[decidido] Modelos: ...` en la memoria). Si faltan, una sola pregunta al arrancar, como dice `hd-implement`.

## La severidad

- **alta**: el flujo no se completa; se pierden, filtran o duplican datos; un permiso deja hacer lo que no corresponde; el sistema se cae; toca dinero o seguridad; **o un test de una regla de núcleo no detecta que la regla se rompió**.
- **media**: el resultado es incorrecto; falta una validación que deja pasar datos malos; un 500 donde va un 4xx; un test débil en una regla que no es de núcleo.
- **baja**: texto, orden, nombres, estilo de código, un campo sin label.

**Lo visual no es "cosmético".** Un defecto visible en una vista del trabajo —layout roto o desalineado contra el prototipo, un elemento pegado al borde, scroll horizontal, algo que se pisa o se corta, una imagen rota, un error de consola, un link o botón que no lleva a ningún lado— es **media**, y **alta** si impide completar el flujo en algún ancho (por ejemplo, el botón principal fuera de la pantalla en móvil).

La fija quien reporta; la consolidación puede subirla, nunca bajarla (bajarla es un `Ruling:`). La duda se resuelve hacia arriba.

**Qué se corrige**: `alta` y `media`, siempre. **Las `baja` se registran** en `reports/bajas.md` y pasan al cierre como pendientes; no entran a la corrección. Excepción: un comentario en el código, que se corrige siempre (es mecánico y es regla del repo).

## Reglas duras

1. **Una sola tanda**, en un solo mensaje.
2. **Los revisores escriben solo hallazgos, en JSONL**, como mucho 30 cada uno: `archivo:línea`, severidad, regla, una línea de hallazgo y cómo verificarlo.
3. **Un test que no detecta que el código se rompió no protege nada.** La mutación sobreviviente es la prueba.
4. **El auditor ataca solo en local**, con topes, y solo superficie nueva.
5. **Cada hallazgo corregido deja un test de regresión** que fallaba antes y pasa después. Excepción: los hallazgos de pura presentación (márgenes, alineación, desborde) se confirman re-corriendo la inspección visual, no con un test.
6. **Una sola corrección**, más **un retoque mecánico** (formato, lint, un comentario, el tamaño de un archivo). Si sigue rojo por otra cosa, **freno real**.
7. **Una sola confirmación.** Si una mutación sigue viva, un ataque sigue rompiendo o una vista sigue fallando, freno real con diagnóstico.
8. **Ningún veredicto sin evidencia fresca**: la línea de `gate.sh`, el JSONL de las mutaciones, los scripts de ataque con su salida y las capturas de la inspección visual.
9. **El orquestador no escribe producción ni tests.**
10. **El alcance es el trabajo, no la app.**
11. **La suite completa nunca corre en local.** Y la CI se espera **una sola vez**, en el Paso 3 (o en el Paso 2 si no hay corrección), con `gh run watch` en segundo plano.
12. **No se espera en vano**: nada de `ScheduleWakeup` de respaldo, `sleep` ni polls. Los agentes avisan al terminar.
13. **Los reportes no se pegan en el contexto.** Entra la salida del script de consolidación, no los JSONL.
14. **Las capturas se miran con criterio.** Cada imagen que el orquestador abre queda en su contexto hasta el cierre y se relee en cada turno: se miran las de las vistas del trabajo, una vez cada una, y en la confirmación solo las que tenían hallazgos.

## Paso 0 — Preparación

1. Verificá: olas `cerradas` en `waves.md`, `git worktree list` sin worktrees del trabajo, rama limpia salvo `.hd/`.
2. Material por ruta:
   - `logs/cierre-diff.patch`: `git diff <base>..HEAD -- . ':(exclude).hd'`;
   - `logs/cierre-stat.txt`: `git diff --stat <base>..HEAD -- . ':(exclude).hd'`;
   - cobertura y duraciones de la última corrida del gate.
3. **Zonas de revisión**: si el diff de producción tiene **menos de ~1500 líneas cambiadas**, un revisor de código y uno de tests para todo. Si es más grande, partilo en **hasta 3 zonas** (por módulo o capa, nunca por ola) y despachá un revisor de código y uno de tests por zona. Anotá el corte en `estado.md`.
4. **¿Superficie nueva?** Mirá el diff: endpoints o rutas nuevas, formularios, uploads, cambios de auth o permisos, parsers de entrada externa, webhooks. Si **no hay**, el auditor no se despacha: `Auditoría adversarial: no aplica — sin superficie nueva`. Si hay, levantá el proyecto en background sobre una base local de prueba, comprobá que responde y guardá `git status --porcelain > reports/adversarial/arbol-antes.txt`. Si no se puede levantar: `NO_VERIFICABLE — <motivo>`, riesgo al cierre.
5. **¿Cambiaron vistas?** Mirá el diff: archivos del frontend que cambian algo visible (páginas, componentes, estilos, textos de interfaz, navegación). Si **no hay**, `Inspección visual: no aplica — sin vistas que cambien`. Si hay:
   - armá la lista de vistas del trabajo, desde el technical spec (`Vistas que cambian`) y el diff: ruta, nombre y, si la vista es un paso de un flujo, los pasos para llegar (clicks y campos);
   - levantá el frontend y lo que necesite para mostrar esas vistas (si ya levantaste el proyecto para el auditor, es el mismo), sobre la base local de prueba, con un usuario de prueba si las vistas piden sesión;
   - instalá la herramienta **fuera del repo**, en `.git/hd-wt/<trabajo>/visual/`: `npm init -y`, `npm i playwright`, `npx playwright install chromium` (si el navegador ya está instalado en la máquina, se reusa), y copiá ahí `templates/inspeccion-visual.mjs`;
   - escribí `.hd/<trabajo>/herramientas/visual.json`: `baseUrl`, `salida` (`.hd/<trabajo>/reports/visual`), `vistas` (`nombre`, `ruta`, `pasos` opcionales: `click`, `fill` + `valor`, `select` + `valor`, `press`, `esperar`) y, si hace falta sesión, `login` (`url` y `pasos`) o `storageState`. Los anchos por defecto son escritorio (1920×1080), notebook (1366×768) y móvil (390×844); el proyecto puede cambiarlos con `anchos`. `ignorar` acepta selectores de elementos que van pegados al borde a propósito (por ejemplo, un fondo a sangre).
   - Si Node o el navegador no están disponibles y no se pueden instalar, `Inspección visual: NO_VERIFICABLE — <motivo>`, riesgo al cierre. No hay plan B por API: la API la cubren los tests y el auditor.
6. **CI**: mirá, sin esperarla, la corrida del último push (`gh run list --branch hd-backup/<trabajo> -L 1`). Si ya terminó roja, sus rojos entran como hallazgos de origen `CI` en el Paso 2.
7. Copiá `templates/consolidar.py` a `.hd/<trabajo>/herramientas/` y armá los briefs.

## Paso 1 — La tanda

Una línea al humano, sin esperar respuesta: *"Revisión: <n> agentes (<revisores>, mutaciones<, auditor>)<, más inspección visual de <n> vistas>."*

Despachá en un mensaje, cada uno con *"Sos `<agente>`. Leé y cumplí `<brief>`."*:

### `revisor-codigo[-<zona>]`

Contra el spec, los planes de su zona y los rulings que aplican: seguridad (inyección, secretos, validaciones, auth, IDs ajenos), bugs lógicos y bordes, trampas del stack, desviaciones (lo implementado se traza al spec y lo prometido está), errores mal manejados, deuda nueva, comentarios y archivos fuera de plan.

### `revisor-tests[-<zona>]`

La pregunta: **si mañana alguien rompe esta regla, ¿algún test se pone rojo?** Reglas y ramas sin test; tests que dan verde igual (sin assert que dependa del código, mock de la unidad, snapshot como único assert, `try/catch` que se traga el fallo, promesas sin `await`, `skip`/`only`, esperados copiados del código); cobertura engañosa; tests de más de 3 s (más de 5 es alta), `sleep`, reloj o red reales, dependencia del orden; nombres que no dicen la regla.

### `mutaciones`

En un worktree propio (`.git/hd-wt/<trabajo>/mutaciones`) desde el HEAD: **hasta 5 mutaciones** sobre las reglas de mayor riesgo del spec (las de núcleo primero: dinero, permisos, datos). Una mutación mínima por regla, tests afectados, resultado, revertir. Si el harness no tiene agentes que ejecuten, las corre `herramientas/mutar.sh` con la lista que armás vos: aplica con `sed`, corre los tests afectados y revierte, todo en una pasada.

### `auditor-adversarial` (solo con superficie nueva)

Un auditor, sobre las superficies nuevas del diff. Prueba: entradas imposibles (tipos, nulos, gigantes, unicode, JSON malformado); archivos que no se piden (extensión que miente, vacío, enorme, `../`); inyección (SQL, comandos, plantillas, XSS, path traversal, SSRF); auth y permisos (sin token, token alterado, IDOR, rol sin permiso, saltear o repetir un paso); carreras (doble envío, paralelo, fuera de orden); volumen con tope (como mucho 2000 requests, 50 concurrentes, 60 s, **siempre en local**); errores que filtran.

Reglas: **un script por superficie**, que hace el recorrido entero en una pasada y queda como evidencia; **presupuesto** de 10 turnos; solo local y datos de prueba; terceros en sandbox o no se tocan; nada se instala dentro del repo.

### Inspección visual (el orquestador, mientras corre la tanda)

Solo si cambiaron vistas. La hacés vos, con el contexto limpio de esta conversación: no participaste de las olas y tenés delante el spec y el prototipo aprobado.

1. **El script, una pasada**: `node .git/hd-wt/<trabajo>/visual/inspeccion-visual.mjs .hd/<trabajo>/herramientas/visual.json`. Saca una captura por vista y por ancho en `reports/visual/capturas/`, escribe los hallazgos mecánicos en `reports/visual/visual-script.jsonl` (links que no llevan a ningún lado, elementos pegados al borde, scroll horizontal, imágenes rotas, errores de consola o pedidos fallidos, campos sin label) y devuelve una línea. Un link sospechoso se marca solo si al hacerle click no pasa nada: ni navega, ni abre un diálogo, ni cambia la página.
2. **Mirá las capturas**, una vez cada una, contra el prototipo (si hay) y los comportamientos del spec:
   - alineación y centrado, márgenes y aire, jerarquía (lo principal se ve primero);
   - que nada se pise, se corte o quede fuera de la pantalla, sobre todo en móvil;
   - estados que el spec promete (vacío, carga, error, éxito) si las vistas los incluyen;
   - textos del spec, y botones y links que el spec nombra, con su destino.
3. **Lo que encontrás a ojo** va a `reports/visual/visual-orquestador.jsonl`, una línea por hallazgo: `{"sev":"media","origen":"visual","regla":"visual: <tema>","vista":"<nombre>","anchos":["movil"],"hallazgo":"<qué se ve mal, en una línea>","esperado":"<qué dice el prototipo o el spec>","captura":"<ruta>","archivo":"<componente o estilo probable, si lo sabés>"}`. Sin prosa ni adjetivos: qué se ve, dónde y qué se esperaba.
4. Si una vista no abre, el script lo marca como `alta`: es un flujo que no se completa.

## Paso 2 — Consolidar

Cuando terminan todos:

```
python .hd/<trabajo>/herramientas/consolidar.py .hd/<trabajo>/reports/ --baseline .hd/<trabajo>/logs/baseline-firmas.txt
```

El script lee los JSONL de revisores, mutaciones, auditor, inspección visual y los rojos de CI (si los volcaste a `reports/ci.jsonl`), deduplica por `archivo:línea` y regla, ordena por severidad y escribe:

- `reports/a-corregir.jsonl`: alta y media (y comentarios), con su origen;
- `reports/bajas.md`: las bajas, como pendientes para el cierre;
- `reports/sobrevivientes.jsonl`: mutaciones que sobrevivieron;
- una línea de resumen, que es lo único que entra al contexto: `<n> a corregir (alta <a>, media <m>) · <b> bajas · mutaciones <muertas>/<total> · adversarial <veredicto>`.

Después:

- Si el auditor corrió, `git status --porcelain` contra `arbol-antes.txt`: una diferencia fuera de `.hd/` es residuo; se revierte y se anota.
- Un hallazgo sin forma de verificarlo vuelve **una vez** a quien lo reportó; si sigue igual, se registra como baja con motivo.
- `review-progress.md`: el resumen y las rutas (template en `templates/review-progress-template.md`). No copies los hallazgos: viven en los JSONL.
- Commit: `hd(<trabajo>): revisión — reportes, mutaciones y ataques`.

**Sin nada a corregir** (ni hallazgos, ni sobrevivientes, ni rojos de CI): esperá la CI del HEAD **una vez** si sigue en curso (`gh run watch <id> --exit-status`, en segundo plano). Verde → Paso 5. Roja → sus rojos son hallazgos: Paso 3.

## Paso 3 — Una corrección

Worktree `.git/hd-wt/<trabajo>/review-fix` desde el HEAD.

**Paquetes**: partí `a-corregir.jsonl` en paquetes de **como mucho 15 hallazgos de código, ataques o vistas**, agrupados por archivo o módulo para que no se pisen. Los hallazgos visuales van juntos, por vista, a un fixer del frontend; su paquete lleva la ruta de cada captura y del prototipo. Un `fixer-review-<n>` por paquete, cada uno con su archivo `reports/fix-<n>.jsonl`. Si son más de 5 paquetes, hay demasiados hallazgos para una corrección: **freno real** con el resumen (el trabajo necesita otra vuelta de implementación, no una revisión).

**`test-review`**, a la vez: hallazgos de tests, mutaciones sobrevivientes y **un test de regresión por cada hallazgo de código, cada ataque y cada hallazgo visual de comportamiento** (un link o botón sin destino, una vista que no abre) de los paquetes. Los de pura presentación no llevan test. Esperados desde el plan y el spec. Corre solo sus archivos; los de regresión quedan rojos hasta que el fix esté. Si son más de 15 ítems, partilo igual que los fixers.

Todos en un mensaje. Al terminar:

1. `git -C <wt> status --short` y `diff --stat`: cada uno en su zona, nada de más.
2. Un commit: `hd(<trabajo>): corrección de revisión`, traído a la rama con `cherry-pick -n`. Push al respaldo.
3. `gate.sh <HEAD antes de la corrección>`. Si queda solo algo mecánico: **un retoque** con el fixer que corresponda, commit y `gate.sh` otra vez. Si sigue rojo por otra cosa: **freno real**.
4. Con el gate verde, push al respaldo y **la única espera de CI de la fase**: `gh run watch <id> --exit-status` en segundo plano, mientras corrés la confirmación. El veredicto verde exige las dos.
5. Cada hallazgo corregido, con su commit, al ledger (una línea por paquete, no por hallazgo) y el estado de cada ítem en los JSONL de los fixers.

## Paso 4 — Confirmación (una sola vez)

- **Mutaciones sobrevivientes**: re-aplicadas por el agente `mutaciones` (o `mutar.sh`) sobre el árbol corregido. Ahora tienen que morir.
- **Ataques que rompían**: re-levantá el proyecto y re-corré **enteros** los scripts de esas superficies.
- **Vistas que fallaban**: re-corré la inspección visual sobre el árbol corregido (el script entero, es barato) y mirá **solo** las capturas de las vistas que tenían hallazgos. Los hallazgos mecánicos tienen que desaparecer del JSONL; los de ojo, verse resueltos en la captura.
- Resultado en `reports/confirmacion.jsonl` y commit `hd(<trabajo>): confirmación de la revisión`.

Todo muere, todo resiste, las vistas se ven bien y la CI está verde → Paso 5. Si algo sobrevive, rompe, una vista sigue fallando o la CI queda roja con un rojo nuevo: **freno real** con diagnóstico. El código corregido no se re-revisa.

## Paso 5 — Cierre y encadenado

1. `review-progress.md`: veredicto global.
2. `estado.md`: `Fase 4 cerrada — siguiente: hd-close`, con la CI verde, las bajas registradas y los riesgos.
3. Ledger: una línea con agentes, hallazgos por origen, corregidos, bajas, mutaciones, adversarial, inspección visual, gate y CI.
4. Bajá el proyecto levantado y borrá los worktrees de la fase (también `.git/hd-wt/<trabajo>/visual/`). Las capturas quedan en `reports/visual/capturas/`: el cierre puede usarlas en el resumen visual.
5. **Cargá `hd-close` en esta misma conversación** y ejecutá la fase 5.

## Lo que no se hace en esta fase

- No hay agente visual ni prueba del humano: la inspección visual la hace el orquestador, y solo si cambiaron vistas.
- No se miran capturas de vistas que el trabajo no tocó.
- No se audita superficie que el trabajo no abrió, ni se ataca nada que no sea local.
- No se corrige un hallazgo sin su test de regresión, ni se ajusta un esperado al código.
- No se corrigen las bajas: se registran.
- No se re-revisa después de la corrección.
- No se squashean los commits.
- No se descarta un hallazgo en silencio.

## Si dudás de un atajo

Las excusas habituales para saltear una regla, y por qué no valen, están en `reference.md` (en esta misma carpeta). No hace falta leerlo para correr la skill.
