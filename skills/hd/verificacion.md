# hd — tests, revisión y mutaciones

Parte interna de `hd`. Leelo al llegar al Paso 4.

## Qué corre en local, y cuántas veces

Los tests, el lint y el typecheck repetidos tardan más que escribir el código, y con varios agentes compiten por la misma máquina. Cada cosa la corre uno solo:

| Qué | Quién | Cuándo |
|---|---|---|
| Los tests propios | `test-<slug>` | El archivo que está tocando; todos los suyos, con cobertura, una vez al final |
| Lint | Cada agente, **solo sus archivos** | Una vez, al terminar |
| Typecheck del proyecto | `dev-<slug>` y vos | El dev, una vez al terminar; vos, una vez antes del commit. `test-<slug>`, nunca |
| Tests afectados, con los consumidores | Vos | Una vez, antes del commit. Si algo falla, después se repite **solo lo que falló** |
| Suite completa | La CI | En el PR |

**De a un comando pesado por vez** en toda la máquina: mientras corrés los afectados o las mutaciones, no despaches otra pasada que corra tests.

**Si las fijas dicen `Local: chica`**, los tests de los consumidores y el lint del proyecto quedan para la CI, y en local corren los tests del cambio, un typecheck y las mutaciones. El baseline sale de la última CI de la base, sin correr nada. Vale solo si la CI corre **en el PR de la rama de trabajo**: si corre únicamente hacia producción, proponé cambiarla y, hasta entonces, corré los consumidores en local.

## 1. `test-<slug>`, segundo tiempo

El mismo agente, con el código terminado: corre sus archivos, corrige **el test** si está mal y, si el código hace otra cosa que el brief, lo deja rojo como `diverge <archivo:línea> — el brief dice <X>, el código hace <Y>`. Completa la cobertura con las reglas de `hd-suite-test` y revisa el diff contra el brief.

## 2. Tu revisión

`git diff` con el brief al lado, tests y código, también si lo escribiste vos. En riesgo alto, además, `revisor-<slug>`.

- El diff es exactamente el pedido: sin cambios fuera de alcance, refactors colados, restos de debug, comentarios de *qué* ni comentarios viejos borrados.
- Cada regla tiene su test y **el esperado sale del brief**, no del código.
- Ningún test pasa siempre (assert vacío o trivial, unidad mockeada, `try` que traga, test que no llama al cambio).
- Las divergencias se resuelven a favor del brief: se corrige el código, nunca el esperado.

Lo que falle vuelve a quien lo escribió, en **una ronda**, con la lista concreta. Un test viejo roto: si protegía una regla que el pedido cambia a propósito, se actualiza y se anota **comportamiento cambiado a pedido**; si no, el que está mal es el cambio.

## 3. Tests afectados

Con cobertura y duraciones: **verde** (salvo rojos del baseline con la misma firma), **90% de las líneas del diff** (diff-cover), **cada rama nueva o modificada** (`if`, `?:`, `case`, `catch`, early return) **con un test por lado**, **nada por encima de 5 s**.

**Commit**: solo las rutas del cambio y sus tests, con la convención del repo o `<tipo>: <resumen>`. Anotá el SHA.

## 4. Mutaciones, sobre el commit

Controlan los tests, así que **las elegís vos, no quien los escribió**: hasta 5 reglas, las de dinero, permisos y datos primero, y una mutación mínima por regla, donde creas que ningún test se entera.

`python <hd>/templates/mutar.py --desde <trabajo>/mutaciones.jsonl -- <tests del cambio>` las aplica, corre y revierte (formato: `mutar.py -h`). El comando corre una vez por mutación: pasale el más angosto que cubra esas reglas.

Cada una **muere**, **sobrevive** o es **inválida** (también si murió por no compilar: cambiala). Las sobrevivientes van a `test-<slug>` en una ronda (otro commit) y se re-aplican una vez; lo que siga vivo va al riesgo y a la entrega. Mientras, nadie más toca ese árbol.
