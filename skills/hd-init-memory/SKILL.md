---
name: hd-init-memory
description: "Crea la Hiper-Driven-Memory de un proyecto HD a partir de sus .md de memoria y registros. Solo cuando el humano la invoca a mano con /hd-init-memory; hd la recomienda, pero nunca la corre."
---

# HD — `hd-init-memory`: crear la Hiper-Driven-Memory

**Hiper-Driven-Memory** es la memoria persistente del proyecto, en archivos JSONL de texto. Reemplaza los `.md` de `.hd/` por:

| Archivo | Qué tiene | Cuándo cambia |
|---|---|---|
| `.hd/memoria.jsonl` | La memoria viva: decisiones, reglas, hechos y cambios, como eventos que solo se agregan | En cada pedido |
| `.hd/documentos.jsonl` | El registro de cada pedido y el estado de la suite, una línea por versión | En cada pedido |
| `.hd/.gitattributes` | `merge=union`: dos ramas que anotan a la vez se mergean sin conflicto | Nunca |
| `.hd/hiper-driven-memory-archivo.db` | Los `.md` que había, enteros y comprimidos (SQLite: se escribe una vez y nunca se mergea) | Nunca |

- **Una base por proyecto.** No hay una base común: el trabajo y lo personal no se pueden mezclar.
- **Solo entra lo que `hd` anota.** No guarda conversaciones, prompts ni comandos.
- **No hay servidor ni dependencias**: un script de Python (`hd/templates/hdm.py`) con la biblioteca estándar. Esta skill necesita `hd` instalada al lado.

**La invoca solo el humano.** Si llegaste acá por tu cuenta, frená.

En lo que sigue, `importar.py` es `python <carpeta de esta skill>/templates/importar.py` y `hdm.py` es `python <carpeta de hd>/templates/hdm.py`.

## Paso 1 — Dónde va la memoria

- **Un repo**: en su raíz. La base se versiona, así que la tiene cualquiera que lo clone.
- **Una carpeta con varios repos del mismo sistema**: en la carpeta que los contiene, una sola para todos. Si esa carpeta no es un repo, la memoria queda solo en esta PC: avisalo.
- **Nunca** en una carpeta que junte proyectos distintos.

Si el humano ya dijo dónde, es ahí. Si hay más de una opción razonable, preguntale.

**No arranques** si hay un pedido de `hd` en curso, una rama de `hd` sin integrar, algo en `.git/hd-cola/` u otra sesión trabajando en el proyecto: primero se cierra eso.

## Paso 2 — Plan (no cambia nada)

`importar.py plan <raíz>`. Contale al humano, en corto:

- cuántos `.md` se importan y cuánto pesan;
- qué `.md` de fuera de `.hd/` podrían ser memoria. Leé el comienzo de cada uno y recomendá cuáles entran (`--incluir <ruta>`). `CLAUDE.md`, `AGENTS.md` y los `README` no entran nunca: son instrucciones y documentación, no memoria;
- qué otros archivos hay en `.hd/` (capturas, logs, scripts) y cuántos no tienen copia en git;
- qué archivos del proyecto nombran lo que se va a borrar;
- si hay claves o contraseñas: se tapan al importar, y conviene rotarlas si el repo es compartido.

Si un documento sigue siendo documentación viva del producto (un spec enlazado desde el README, por ejemplo), proponé dejarlo afuera con `--excluir "<patrón>"` o moverlo a `docs/`.

## Paso 3 — Crear

`importar.py crear <raíz>`, con las mismas opciones. **No borra nada.** Crea la memoria y el archivo histórico y los verifica contra los `.md`. Si la verificación falla, pará y contalo.

Un proyecto sin `.md` también sirve: crea la memoria vacía.

Si el proyecto ya tiene la memoria vieja en SQLite (`.hd/hiper-driven-memory.db`), esta skill no corre: se pasa con `hdm.py migrar`.

## Paso 4 — Ponerla a punto

1. **Elegí las fijas**: las que `hd` lee en cada conversación, con un tope de 8 KB. `importar.py indice <raíz>` lista las del índice viejo. Van las que valen para **cualquier** pedido: preferencias del humano, reglas de negocio que no se pueden romper, modelos, runner, CI, ramas. No van los hechos de un área, lo de un trabajo puntual ni lo pendiente: eso se busca. `hdm.py fijar <id> <id>...`
2. **Sacá lo que ya no vale, si es evidente**: una entrada del índice que dice que reemplaza a otra, o una que contradice las reglas actuales de `hd` (nombres de rama o skills que ya no existen). `hdm.py reemplazar <vieja> <nueva>` o `hdm.py retirar <id>`. Si dudás, preguntá. No revises las mil: el resto se corrige con el uso.
3. **Sinónimos**: la búsqueda es por palabras. Cargá los grupos que el proyecto mezcla, sobre todo entre español e inglés: `hdm.py sinonimos reembolso refund devolucion`. Con 5 a 15 alcanza.
4. **Mostrale al humano** las fijas que elegiste, en pocas líneas, y 3 búsquedas reales sobre temas del proyecto.

## Paso 5 — Aviso y borrado

**Pará y avisá antes de borrar.** En un solo mensaje:

- qué se borra: cuántos `.md` y de qué carpetas o repos;
- que quedan enteros en el archivo histórico y que `hdm.py exportar <carpeta>` los vuelve a sacar;
- por separado, si también quiere borrar los otros archivos de `.hd/`. **Esos no se importan**: los que no tienen copia en git se pierden para siempre. Decí cuántos son.

**Esperá un sí explícito para cada cosa.** Que haya pedido esta skill no es ese sí. Si dice que no, la memoria queda creada y los `.md` también; `hd` usa la memoria.

Con el sí, en cada repo afectado creá la rama `chore/hd-memoria` como dice el Paso 2 de `hd`, y después:

1. `importar.py borrar <raíz> --confirmado`, con `--otros` solo si aceptó lo segundo. Borra únicamente lo que es idéntico a lo importado.
2. **Actualizá los archivos que nombraban lo borrado** (los listó el plan). Donde diga que la memoria está en un `.md`, ahora es "Hiper-Driven-Memory (`.hd/memoria.jsonl`), con la skill `hd`". Los enlaces a un documento pasan a `hdm.py leer <ruta>`.
3. Si `.gitignore` ignora la memoria (`*.jsonl`, `*.db` o `.hd/`), habilitala: `!.hd/*.jsonl`, `!.hd/.gitattributes` y `!.hd/hiper-driven-memory-archivo.db`.

## Paso 6 — Cierre

1. `hdm.py estado` y una búsqueda desde una subcarpeta de cada repo: tienen que encontrar la memoria.
2. **Commit** de `.hd/` y los borrados, y PR a la rama base con el Paso 6 de `hd`. Nunca a `main` sin autorización explícita.
3. Si la memoria no está en git, `hdm.py respaldar`: deja una copia en la carpeta personal, separada por proyecto.
4. **Entregá**: dónde quedó la memoria y cuánto pesa, cuántas entradas y documentos tiene, qué se borró, qué quedó y el link del PR.

Las ramas viejas sin integrar todavía tienen los `.md`. Si una se mergea después, pueden volver: se borran de nuevo, y lo que tengan de nuevo se anota en la memoria.
