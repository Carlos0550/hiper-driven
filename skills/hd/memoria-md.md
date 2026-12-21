# hd — la memoria en `.md` (proyectos sin Hiper-Driven-Memory)

Leé este archivo solo si `hdm.py estado` dijo `SIN_BASE`.

- **`.hd/memory.md`, el índice**: corto (menos de 150 líneas), con lo **vigente** del proyecto —runner, CI, modelos, convenciones, reglas de negocio confirmadas, preferencias del humano—, una línea cada uno. Se lee entero, siempre. Una entrada que deja de ser cierta se reemplaza, no se apilan las dos.
- **`.hd/memory/<fecha>-<slug>.md`, el histórico de la conversación** (la fecha y el slug de su primer pedido): de solo agregar, con el formato de entradas de `memoria.md`. No se lee entero: se busca con `grep` en `.hd/memory/`.
- **`<trabajo>` es `.hd/fast/<YYYY-MM-DD-HHmm>-<slug>/`**: ahí van el `registro.md`, los briefs, los reportes, el prototipo y las capturas.
- **`.hd/fast/index.md`**: una fila por pedido (fecha | pedido | commit | riesgo | tests | mutaciones). Los que esperan están en `.git/hd-cola/`.
- **Con pedidos en paralelo**, `memory.md` e `index.md` pueden chocar al mergear: se conservan las líneas de los dos lados, salvo que una reemplace a la otra.

Las entradas marcadas `{fija}` van al índice, sin la marca: solo lo que vale para todo el proyecto. Todo se commitea con el registro. Si `.hd/` está ignorado por git, se escribe igual y se avisa que queda local.
