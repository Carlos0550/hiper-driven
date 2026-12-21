# hd — modo mínimo

Parte interna de `hd`. Leelo cuando el humano elige el modo mínimo.

El orquestador hace **todo solo, de punta a punta**: investiga, implementa, escribe los tests, hace las mutaciones, arma el prototipo si lo pidieron, saca las capturas y las mira. **No lanza ningún subagente**, tampoco para investigar ni para una tarea mecánica. Donde `SKILL.md`, `debug.md` o `reference.md` nombran a `dev-<slug>`, `test-<slug>` u otro agente, sos vos.

No cambia nada de esto: las preguntas, la rama por pedido, la memoria, el registro, los tests, las mutaciones, la entrega, el PR y la regla de `main`.

Lo que cambia:

- **Sin briefs ni reportes.** El comportamiento esperado, regla por regla y con los casos borde, va en el registro **antes de escribir código**: es contra lo que se testea y se revisa.
- **Los tests primero.** Como nadie más va a revisar tu trabajo, se escriben desde el comportamiento esperado y antes de tocar producción. Si es un bug, el test que lo reproduce tiene que fallar antes del fix. Después implementás, corrés los afectados y completás la cobertura.
- **La revisión la hacés vos**, como si el diff fuera de otro: releé el comportamiento esperado y después `git diff` entero, con la lista del Paso 4. Lo que falle lo corregís ahí.
- **Las mutaciones las aplicás vos** sobre el commit, con las mismas reglas: hasta 5, revertir cada una y verificar que el árbol quedó limpio.
- **Las capturas las mirás vos**: una por vista tocada, más las que marcó el script. Corregís lo que se vea mal antes de entregar.
- **De a un pedido, en el checkout principal.** Sin paralelismo ni worktrees de trabajo. Los demás esperan en la cola.
- **Si se pasa a mínimo con pedidos en paralelo**, esos terminan como empezaron y el mínimo arranca después.
- **El siguiente arranca** cuando el actual está entregado y con su PR abierto, si es independiente de todo lo que sigue sin mergear; si no, cuando se mergee lo que espera. Si en el medio un PR anterior da rojo, conflicto o `BASE_AVANZO`, llegá al commit del actual, cambiá a esa rama, resolvelo y volvé. Para no subir trabajo a medias, ese PR espera.

