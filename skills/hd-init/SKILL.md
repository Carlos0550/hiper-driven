---
name: hd-init
description: "Prepara un proyecto nuevo o vacío para trabajar con Hiper-driven (HD): entrevista al humano (de qué trata, tecnologías, modelos por rol, runner, CI, ramas), crea la base del framework elegido sin features, la memoria persistente (Hiper-Driven-Memory), la infraestructura de tests con cobertura y CI, y las ramas main y dev. En un proyecto que ya tiene código no lo toca: completa solo lo que falta. Solo la invoca el humano, a mano («/hd-init»); hd la recomienda, pero nunca la corre."
---

# HD — `hd-init`: arrancar un proyecto

Deja un proyecto listo para que el primer pedido de `/hd` sea una feature y no configuración. Al terminar hay una base que levanta, una memoria con lo que el humano decidió, tests que corren y una CI que los prueba.

**La invoca solo el humano.** Si llegaste acá por tu cuenta, frená.

La hace el orquestador solo, sin subagentes. Necesita `hd`, `hd-init-memory` y `hd-suite-test` instaladas al lado; si falta alguna, decilo y frená. En lo que sigue, `hdm.py` es `python <carpeta de hd>/templates/hdm.py` e `importar.py` es `python <carpeta de hd-init-memory>/templates/importar.py`.

**Lo que no hace**: features, pantallas, modelos de datos ni reglas de negocio, aunque el humano las cuente en la entrevista. Se anotan, y son los primeros pedidos de `/hd`.

## Paso 1 — Mirar dónde estás parado (no cambia nada)

1. **La carpeta es la correcta**: es la de un solo proyecto, no la personal ni una que junta varios. Si `hdm.py estado` muestra una base en una carpeta de más arriba, ese proyecto ya tiene memoria: preguntá si el nuevo es parte de él.
2. **Qué hay**: archivos, git, ramas, remoto, manifiestos, runner, CI, `.hd/`.
3. **Qué hay instalado** en la máquina que condicione el stack: lenguajes, gestores de paquetes, `gh` y con qué cuenta (`gh auth status`).

| Qué encontraste | Qué se hace |
|---|---|
| Vacío, o solo `.git`, README, licencia, `.gitignore` o notas | **Proyecto nuevo**: todos los pasos. Las notas se leen antes de preguntar |
| Ya tiene código | **Completar lo que falta**: ver esa sección |
| Ya tiene memoria, runner y CI | No hay nada que hacer: decilo, y que siga con `/hd` |

## Paso 2 — Entrevista

Preguntá en **rondas cortas** (hasta 4 preguntas por ronda), cada una con opciones, tu recomendación y su porqué. Cada ronda se apoya en la anterior: no recomiendes un stack antes de saber de qué trata el proyecto. No preguntes lo que el humano ya dijo o lo que responden los archivos.

**Ronda 1 — El proyecto**, en preguntas abiertas:
- qué es, para quién y qué problema resuelve;
- qué tiene que hacer la primera versión, y qué queda afuera;
- las reglas que no se pueden romper: dinero, permisos, datos personales, normativa;
- qué ya está decidido o lo condiciona: tecnologías, hosting, plazos, otro sistema con el que se conecta.

**Ronda 2 — Las tecnologías**, según lo anterior:
- lenguaje y framework, y si es un repo o varios;
- base de datos y dónde va a correr, si hacen falta;
- el **runner de tests**, con la tabla "Elegir el runner" de `hd-suite-test`;
- la **CI**, con la sección "La CI" de `hd-suite-test`.

**Ronda 3 — Cómo se trabaja**:
- la **tabla de modelos** por rol (implementación, tests, mecánico), como dice la sección "Modelos" de `hd`: de dónde salen las opciones, qué se recomienda y con qué formato se guarda. Solo la usa el modo default de `/hd`: si el humano piensa usar siempre el mínimo, puede saltearla;
- **git y GitHub**: ver "Permisos". Si el remoto no existe: si lo crea, con qué cuenta, con qué nombre y si es privado (recomendado);
- preferencias que valen para todo el proyecto: idioma de la interfaz, convención de commits, prototipo antes de cada cambio de frontend (sí, no o preguntar siempre).

El **modo** de `/hd` no se pregunta ni se guarda: se elige en cada invocación.

**Cerrá con un resumen**: qué vas a crear, con qué comando, y **lo que estás asumiendo**, primero lo caro de cambiar después (lenguaje, framework, base de datos, estructura de repos). **No se crea nada hasta que el humano lo apruebe.** Si dice "no sé" o "elegí vos", va la opción conservadora, anotada como asunción.

## Permisos

En un repo sin commits no hay rama contra la cual abrir un PR: el primer commit va en `main`. Es el único caso en que HD escribe ahí sin un PR, y tiene límites:

- **Commit local**: lo cubre la aprobación del resumen.
- **Crear el repo en GitHub y pushear `main` y `dev`**: solo si el humano lo confirmó en esta entrevista, con la cuenta, el nombre y la visibilidad a la vista. Verificá que la cuenta activa de `gh` sea esa. Si no lo confirmó, todo queda local y se dice en la entrega.
- **Si el remoto ya tiene commits**, no es un repo nuevo: nada va directo a `main`. Se trabaja en `chore/hd-init`, con PR.
- Vale una sola vez. De ahí en más rige "`main` no se toca sin autorización", de `hd`.
- Nunca `--force`.

## Paso 3 — La base del framework

1. **Usá el generador oficial**, en su versión estable actual. Confirmá el comando y las opciones en su documentación o con `--help`, no de memoria. Pasale las opciones por argumento, porque las preguntas interactivas lo cuelgan, y sin que cree su propio repo.
2. **Si rechaza la carpeta porque no está vacía**, generá en una temporal con el mismo nombre del proyecto y mové el resultado. No pises nada que el humano ya tenía: si un archivo choca, se combinan.
3. **Si el stack no tiene generador**, armá lo mínimo que pide su documentación: manifiesto, carpeta de código y un punto de entrada que arranque.
4. **Sin features ni dependencias "por las dudas"**: solo lo que el humano eligió. La base de datos se deja configurada solo si se puede sin credenciales reales.
5. **Secretos**: un `.env.example` con los nombres, sin valores. El `.env` va al `.gitignore`.
6. **Probá que anda**: instala, compila o pasa el chequeo de tipos, y arranca. Bajá lo que levantaste. Si no anda, se arregla antes de seguir.

Con varios repos, esto y el Paso 5 se hacen en cada uno; la memoria es una sola, donde dice el Paso 1 de `hd-init-memory`.

## Paso 4 — Git y memoria

1. `git init -b main`, si no hay repo. Revisá el `.gitignore`: dependencias, compilados, `.env`, reportes de cobertura. Si ignora `*.db`, sumá `!.hd/hiper-driven-memory*.db`.
2. **Creá la memoria**: `importar.py plan <raíz>` y, si no encuentra `.md` para importar, `importar.py crear <raíz>`. Si encuentra memoria vieja, pará acá esa parte y recomendá `/hd-init-memory`, que sabe pasarla y borrarla con permiso.
3. **Anotá la entrevista** con `hdm.py anotar`. Las fijas tienen un tope de 8 KB: una línea cada una.

```md
- [regla] Proyecto: <qué es, para quién, qué resuelve> — humano, <fecha> {fija}
- [regla] <cada regla que no se puede romper> — humano, <fecha> {fija}
- [decidido] Stack: <lenguaje, framework, base de datos, hosting> — humano, <fecha> {fija}
- [decidido] Suite <repo>: <runner> + <cobertura> — humano, <fecha> {fija}
- [decidido] CI <repo>: <servicio | ninguna> — humano, <fecha> {fija}
- [decidido] Modelos (<harness>): implementación <modelo> (<esfuerzo>) · tests <modelo> (<esfuerzo>) · mecánico <modelo> (<esfuerzo>) — humano, <fecha> {fija}
- [decidido] Ramas: base dev, productiva main — humano, <fecha> {fija}
- [decidido] <preferencia> — humano, <fecha> {fija}
- [decidido] Primera versión: <qué entra y qué queda afuera> — humano, <fecha>
- [decidido] <lo que se asumió> → <qué y por qué> — orquestador, sin confirmar
```

Nunca van claves, contraseñas ni datos de clientes. Si no hay Python, la base no se puede crear: decilo y seguí con la memoria en `.md`, como explica `memoria-md.md` de `hd`.

## Paso 5 — La suite

Cargá `hd-suite-test` en **modo mínimo** con el runner y la CI ya elegidos: runner con 5 s de tope por test, cobertura, test humo, comando de tests afectados y workflow. En la CI, la rama base es `dev` y la productiva, `main`.

- El generador puede traer su runner o sus tests de ejemplo: se reusan o se reemplazan, pero no quedan dos.
- **El test humo prueba algo real de la base** (que la app monta, que el servidor responde), no `1 + 1`.
- Corrélo con el comando de tests afectados, y una vez la suite completa: son segundos, y prueba el comando que va a usar la CI.

No se escribe nada más: cada pedido de `/hd` trae sus tests.

## Paso 6 — Commit, ramas y CI

1. **Mirá `git status` antes de commitear**: ni `.env`, ni dependencias, ni compilados. Un solo commit en `main`: `chore: base del proyecto`, o la convención elegida.
2. **Creá `dev`** desde ahí y quedá parado en ella: es la rama base de `/hd`.
3. **Si el humano confirmó el remoto**: crealo (`gh repo create <cuenta>/<nombre> --private --source . --remote origin`), y pusheá `main` y después `dev`. La rama por defecto queda en `main`.
4. **Probá la CI una vez**, si hay remoto: `gh workflow run hd-tests.yml --ref dev`, y esperala en segundo plano con `gh run watch <id> --exit-status`. Si da rojo, es del workflow o del entorno: se corrige por una rama `fix/ci` y su PR a `dev`, dos rondas como mucho. `main` recibe el arreglo con el primer paso a producción.

## Paso 7 — Entrega

```
**Proyecto**: <qué es, en una línea>
**Creado**: <framework y estructura> — arranca con <comando>
**Memoria**: Hiper-Driven-Memory, <n> entradas (<n> fijas)
**Tests**: <runner> — humo <verde | rojo> — afectados: <comando>
**CI**: <servicio> — <verde, link | no se probó: motivo | ninguna>
**Git**: parado en dev — remoto <link | no hay, todo local>
**Asumido sin confirmar**: <qué, y qué cambiaría si no era así> | nada
**No verifiqué**: <lo que no se corrió>
**Para seguir**: /hd <el primer pedido que sugerís, según la primera versión>
```

No digas que algo anda si no lo corriste. **No arranques el primer pedido**: lo pide el humano con `/hd`.

## Si el proyecto ya tiene código

**El código no se toca.** Se completa solo lo que falta de memoria, runner, cobertura y CI:

1. **Si hay un pedido de `hd` en curso**, una rama suya sin integrar o algo en `.git/hd-cola/`, no arranques: primero se cierra eso.
2. **Deducí del repo lo que se pueda** (stack, comandos, ramas, convenciones) y mostralo como asunciones. La entrevista queda en lo que el código no dice: de qué trata, las reglas que no se rompen, los modelos, y el runner o la CI si faltan.
3. **Mostrá qué falta y qué vas a sumar**, y esperá el OK.
4. **Rama `chore/hd-init`** desde la rama base, como dice el Paso 2 de `hd`. La base es la que el repo ya usa: no se crea `dev` por tu cuenta; si solo hay `main`, proponela.
5. **Memoria** (Paso 4), si no hay base. Si hay memoria en `.md`, eso lo hace `/hd-init-memory`.
6. **Suite** (Paso 5), solo lo que falte. Si el humano quiere cubrir el código que ya existe, es `hd-suite-test` en modo completo, a mano.
7. **PR a la rama base**, con el Paso 6 de `hd`. Nunca a `main` sin autorización explícita.
