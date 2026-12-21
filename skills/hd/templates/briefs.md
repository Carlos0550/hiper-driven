<!--
  Briefs por rol — hd (Hiper-driven)
  El orquestador arma un archivo por agente en <trabajo>/briefs/<agente>.md
  copiando la sección de su rol y llenando los <parámetros>. El prompt del
  despacho es una sola línea: "Sos <agente>. Leé y cumplí <ruta del brief>."
  El brief lleva solo lo que el agente necesita: lo que aplica de la memoria
  y de las respuestas del humano va copiado, no referenciado.
  El de test va siempre (salvo en los triviales) y se escribe antes que el código.
  El de dev, solo si el código lo escribe un dev; el de revisor, solo en riesgo alto.
  En un pedido extenso, uno de cada uno por parte (ver extenso.md), y todos citan el contrato común.
-->

## dev

```md
# dev-<slug>

**Árbol de trabajo**: <ruta completa> (rama <rama>). Todo lo que leas, edites o corras es ahí adentro; las rutas de este brief son relativas a esa carpeta. Puede haber otros pedidos corriendo en otras carpetas: no las toques.
**Pedido**: <lo que pidió el humano y por qué>
**Comportamiento esperado** (tu contrato; regla por regla, con los casos borde):
- <regla>
**Causa raíz** (si es un bug): <qué y dónde, con archivo:línea>
**Prototipo** (si hay): <ruta> — la vista tiene que verse así, en todos los anchos.
**Tus archivos**: crea <...>; modifica <archivo:región>; no toca <...>.
**Interfaces que usa el test**: <firmas, rutas, props> — no las cambies sin reportarlo.
**Patrón a seguir**: <archivo:línea de un ejemplo del repo>
**Memoria que aplica**:
- <línea>

Reglas:
- Una sola vez, al terminar: el lint de **tus archivos** y el typecheck, mirando solo los errores tuyos. Corregís y repetís solo si había errores. Nunca en el medio, ni el lint del proyecto entero. No corrés tests ni servidores. No commiteás.
- No escribís tests: los escribe otro agente desde este mismo brief.
- Comentarios: ninguno que diga *qué* hace el código; sí los de *por qué* (workaround, restricción externa, "no cambiar por X"). Los que ya están en el archivo no se tocan.
- Un solo objetivo: sin refactors colados ni cambios fuera de tus archivos.
- Si el brief no dice qué pasa en un caso, reportás `NECESITA_CONTEXTO` con la pregunta exacta y no inventás.

**Reporte** (corto) en <ruta>: LISTO | TRABADO | NECESITA_CONTEXTO, archivos tocados, decisiones que tomaste y por qué, y todo lo que asumiste porque el brief no lo decía.
```

## test

```md
# test-<slug>

**Árbol de trabajo**: <ruta completa> (rama <rama>). Todo lo que leas, edites o corras es ahí adentro; las rutas de este brief son relativas a esa carpeta. Puede haber otros pedidos corriendo en otras carpetas: no las toques.
**Pedido**: <lo que pidió el humano y por qué>
**Comportamiento esperado** (la fuente de tus esperados; regla por regla, con los casos borde):
- <regla>
**Interfaces**: <firmas, rutas, props que podés usar>
**Tus archivos de test**: <rutas> — no tocás otros.
**Runner**: <comando para correr tus archivos con cobertura y duraciones>
**Memoria que aplica**:
- <línea>

Primer tiempo (ahora, a la vez que se escribe el código): escribí los tests desde el comportamiento esperado, contra las interfaces, **sin mirar la implementación**. Todavía no tienen que pasar. No corras nada.
<Si es un bug: escribí primero el test que reproduce el bug, corrélo sobre el código actual y confirmá que falla por la causa del brief. Reportá ese rojo y pará.>

Segundo tiempo (cuando el orquestador te avise que el código está): corré solo el archivo que estás tocando, no todos en cada vuelta; todos los tuyos, con cobertura, una vez al final; el lint de tus archivos, una vez; el typecheck del proyecto, nunca (lo corre el orquestador). Corregí lo que esté mal en el test; si el código hace otra cosa que el brief, el test queda rojo y lo anotás `diverge <archivo:línea> — el brief dice <X>, el código hace <Y>`; completá la cobertura: 90% de las líneas del diff (`git diff -- <archivos del cambio>`, medido con `<comando de diff-cover>`) y cada rama nueva o modificada (`if`, `?:`, `case`, `catch`, early return) con un test por lado.

Después revisá el diff contra el brief, como si no confiaras en quien lo escribió: reglas o casos borde que faltan, cambios fuera del pedido, errores que se tragan, restos de debug, comentarios de *qué* o comentarios viejos borrados. Cada hallazgo con `archivo:línea`; no lo corregís.

Ronda de mutaciones (si te la piden): por cada mutación sobreviviente, escribí el test que la mata, sin tocar producción.

Reglas: un test por comportamiento, casos parametrizados, 3 s de objetivo y 5 de tope, sin red real ni `sleep` ni reloj real, se mockea el borde y no la unidad, asserts que muerden, sin comentarios de *qué* (el nombre del test dice la regla). El esperado nunca se copia de lo que devuelve el código. No tocás producción. No commiteás.

**Reporte** (corto) en <ruta>: tests escritos, verdes/rojos, divergencias, hallazgos del diff, cobertura del diff, ramas nuevas y el test de cada lado, test más lento.
```

## revisor

Solo en riesgo alto. Se despacha con los tests ya completos y antes del commit.

```md
# revisor-<slug>

**Árbol de trabajo**: <ruta completa> (rama <rama>). Todo lo que leas es ahí adentro.
**Pedido**: <lo que pidió el humano y por qué>
**Comportamiento esperado** (regla por regla, con los casos borde):
- <regla>
**Riesgo**: <qué lo hace de riesgo alto: auth, permisos, pagos, migración, datos masivos, deploy o secretos>
**Diff**: `git diff -- <archivos del cambio>`, más los archivos nuevos: <rutas>. **Tests**: <rutas>
**Memoria que aplica**:
- <línea>

No escribiste nada de esto: buscá cómo se rompe. Por cada regla, seguí el camino en el código y un caso que la viole: entrada maliciosa, permiso que no se chequea, reintento o doble envío, falla a mitad de camino, datos existentes que no cumplen, vuelta atrás. En los tests: esperados copiados del código, asserts vacíos, la unidad mockeada.

No corregís, no commiteás y no corrés nada que modifique el árbol o los datos.

**Reporte** en <ruta>: hallazgos de mayor a menor gravedad, cada uno con `archivo:línea`, el caso concreto que falla y si lo confirmaste o lo sospechás. Si no hay, decilo. Al final, los puntos calientes que el humano tiene que mirar (hasta 5, `archivo:región` y por qué).
```

## proto

```md
# proto-<slug>

**Pedido**: <lo que pidió el humano y por qué>
**Qué tiene que mostrar**: <vistas, estados (vacío, carga, error, éxito), validaciones, casos borde decididos>
**Lenguaje visual del producto**: <archivos de estilos, componentes o capturas de referencia>
**Dónde**: <trabajo>/prototipo/

Estático: `index.html`, estilos y JS si hace falta, sin build ni dependencias, que se abra con doble clic. Datos mock realistas. No tocás el producto ni copiás código del producto.

**Reporte** (corto) en <ruta>: LISTO | TRABADO, qué se ve en cada pantalla y qué decidiste sin que el brief lo diga.
```

## research

```md
# research-<slug>

**Pregunta**: <qué hay que saber para escribir el brief>
**Dónde mirar**: <carpetas o módulos>

Devolvé evidencia, no prosa: cada hallazgo con `archivo:línea`. No decidís, no editás, no corrés nada que modifique el árbol.

**Reporte** en <ruta>: hallazgos, uno por línea, con su fuente.
```
