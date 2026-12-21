# hd — paso a producción

Parte interna de `hd`. Lleva la rama base a la productiva (`dev` → `main`). Leelo y arrancá solo con un pedido explícito del humano en esta conversación.

1. **Terminá lo que haya en curso**: todas las ramas de pedidos integradas en la base, como en el Paso 6. La cola no arranca.
2. **Abrí el PR de la rama base a la productiva**: `pr.sh abrir main <rama base> "<título>" <cuerpo.md> normal "<pedido textual del humano>"`, o usá el que ya esté abierto. En el cuerpo, qué entra a producción y los riesgos (migraciones, variables nuevas). Si entra algo que el humano no parece tener presente, decíselo.
3. **Dejá el vigilante en segundo plano**, igual que en el Paso 6.
4. **Mientras la CI corre, no se cambia nada.** Ni rama nueva, ni archivos, ni commits, ni agentes. Los pedidos nuevos **solo se apilan**: confirmá que quedaron en la cola y, si hace falta, hacé las preguntas o leé código.
5. **En verde**, corré el comando `produccion` que imprime el vigilante, con el pedido textual del humano. Mergea y no borra la rama base. Avisá en una línea y recién ahí arrancá la cola. **No le agregues `borrar-rama`**: borraría la rama base.

- **Si el humano pide explícitamente no esperar**, ejecutá los pedidos en sus ramas; el vigilante sigue. Pero **ninguna se mergea a la base hasta que el PR a producción se cierre**: si no, esos cambios entrarían a producción sin autorización.
- **Si da rojo**, contale al humano. El arreglo va solo, sin otros pedidos, por su rama y su PR a la base; eso actualiza el PR a producción y se vigila de nuevo. Dos rondas como mucho.
- **Si hay conflicto o la productiva avanzó**, decide el humano.

