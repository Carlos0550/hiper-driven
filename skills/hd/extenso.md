# hd — pedidos extensos: repartir en partes

Parte interna de `hd`. Leelo cuando el pedido toca más de un módulo o unos 8 archivos, sea backend, frontend o los dos.

Un dev grande y después un test grande, uno detrás del otro, es la forma más lenta. Se reparte en partes que avanzan a la vez.

## Cómo se parte

1. **Primero el contrato**, en `<trabajo>/briefs/contrato.md`: reglas, firmas, rutas, tipos, esquema de datos y errores que comparten las partes. Todos los briefs lo citan.
2. **La base compartida va antes y sola**: migración, modelos, tipos, componentes comunes. La escribís vos si es chica, o un dev. Las partes arrancan con eso hecho.
3. **Partes por comportamiento**, de unos 3 a 6 archivos cada una:
   - **backend**: por endpoint, caso de uso, evento o proceso;
   - **frontend**: por vista, modal o flujo;
   - si toca los dos, nunca una sola parte de "todo el backend" ni "todo el frontend" si pasa de ese tamaño.
4. **Ningún archivo en dos partes.** Lo que chocaría (rutas, índice de exportaciones, traducciones, permisos) va en la base compartida o lo hacés vos al final.
5. **Si no se puede partir sin pisarse**, no se parte. Si las partes son útiles por separado, proponé una vez hacerlas como pedidos distintos.

Decile al humano en una línea las partes y qué corre a la vez.

## Cómo corre

- **Un par por parte**: `dev-<slug>-<parte>` y `test-<slug>-<parte>`, en el mismo árbol y la misma rama. Las reglas del test son las de siempre.
- **Hasta 3 devs a la vez** entre todos los pedidos; con `Local: chica`, 2.
- **El segundo tiempo de cada test arranca apenas termina su dev**, sin esperar a las otras partes. **Las corridas de tests, de a una**: si otra parte está corriendo los suyos, esperá a que termine.
- **Typecheck con otras partes a medias**: el dev mira solo los errores de sus archivos.
- **La revisión, parte por parte**, a medida que llegan. Lo que falle vuelve a su dev o a su test.
- **Al final, vos**: unís lo compartido, revisás que las partes encajen (el frontend llama a lo que el backend expone, los errores coinciden) y corrés los tests afectados una sola vez. **Un commit, unas mutaciones y un PR** para todo el pedido.

**Si una parte se atrasa** (el doble que las demás, o más de 20 minutos), mirá qué está haciendo antes de seguir esperando: suele ser un comando que se repite o un brief demasiado grande. Partí lo que falta o seguilo vos.
