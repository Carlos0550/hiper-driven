# hd — varios pedidos a la vez

Parte interna de `hd`. Leelo cuando hay más de un pedido sin mergear: varios en un mismo mensaje, uno nuevo con otro en curso, o algo en la cola.

Los pedidos **independientes corren en paralelo**, cada uno en su rama; los que dependen de otro **esperan en la cola**. Aplica igual a varios pedidos en un mismo mensaje y a los que llegan con otro en curso.

## ¿Puede arrancar ya?

Todo pedido nuevo pasa primero por sus preguntas (Paso 1). Con eso claro, comparalo con **cada pedido sin mergear**: los que están en curso, los que tienen el PR abierto y los que están antes en la cola. Arranca solo si, contra todos:

- **no depende** de algo que el otro crea o cambia;
- **no toca los mismos módulos**: ni los mismos archivos, ni uno lo que consume el otro;
- **no hay migraciones en los dos**: entre los pedidos sin mergear, como mucho uno crea migraciones;
- **no coinciden en archivos compartidos** que chocan siempre: dependencias y lockfile, configuración global, CI, generados, esquema.

**Si falla una, o no estás seguro, va a la cola** y sale cuando **se mergeó** aquello a lo que espera, no antes: ni cuando se terminó ni cuando se abrió el PR. El orden de llegada no frena: el quinto pedido arranca aunque el cuarto esté esperando, si no choca con ninguno.

**Tope: 3 devs a la vez** entre todos los pedidos (2 con `Local: chica`), contando las partes de los extensos; los que solo esperan la CI no cuentan. Decile al humano en una línea qué corre en paralelo, qué espera y a quién.

## Cómo corre en paralelo

1. **Un árbol por pedido.** El checkout principal, si está libre (ningún pedido sin mergear lo usa); si no, un worktree al lado del repo: `git worktree add -b <rama> ../<repo>-hd/<slug> <rama base>`. Dos pedidos nunca comparten carpeta. No uses el aislamiento automático del harness: el dev y el test de un pedido tienen que ver el mismo árbol.
2. **Prepará el worktree**: instalá las dependencias desde el lockfile y copiá los archivos de entorno **locales** ignorados por git que necesiten los tests. Nunca credenciales de producción, y nunca los commitees.
3. **El orquestador conduce todos**: cada pedido tiene sus `dev-<slug>` y `test-<slug>` (el código no lo escribís vos, salvo el que ya habías empezado), con la ruta de su árbol en el brief. Los Pasos 2 a 6 corren completos para cada uno. Atendé al que avise; no mezcles diffs ni reportes de dos pedidos en una misma revisión.
4. **Los comandos pesados, de a uno en toda la máquina** (`verificacion.md`): dos suites a la vez tardan más que una detrás de la otra. **Recursos compartidos**: si los tests usan una base de datos, un puerto o un servicio local, cada árbol usa el suyo. Si no se puede separar, los tests afectados y las mutaciones corren **de a un pedido por vez**. Las capturas, también.
5. **Si en el camino se pisan** (un dev necesita un archivo del otro pedido, o aparece una migración en los dos): frená el más nuevo y dejá su árbol como está. Cuando el otro se mergee, traé la base con `git merge --autostash` y seguilo. Avisale al humano.
6. **Los merges van de a uno.** Después de cada uno, los PR que siguen abiertos dan `BASE_AVANZO`: se actualizan y vuelven a pasar la CI.

## La cola

- **Vive en `.git/hd-cola/<slug>.md`** (en la carpeta que da `git rev-parse --path-format=absolute --git-common-dir`), fuera de las ramas: el registro a medio completar, `Espera a: <slug> — <motivo>`, las respuestas del humano y las entradas de memoria pendientes. Cualquier otra cosa para anotar sin un pedido abierto también va ahí, en `pendiente.md`.
- **Cuando el pedido arranca**, todo eso pasa a la memoria en su rama y se borra el archivo.
- **Al empezar una conversación, miralo**: si quedó algo, contale al humano qué es y preguntale si sigue.
- **Mientras espera** se adelantan las preguntas y la investigación. El brief se escribe al arrancar, contra la base ya mergeada: si el código cambió lo que se había asumido, se vuelve a preguntar.
- Si el humano pregunta, decís en qué está cada uno y a quién espera.

Con un paso a producción en curso, solo se apila (ver `produccion.md`).

