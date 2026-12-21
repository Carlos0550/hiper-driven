# hd-suite-test — modo completo

Solo cuando el humano lo pide a mano. Crea la suite de un repo, o completa la que tiene. Usa lo que define `SKILL.md`: la premisa, la elección del runner, los tests afectados y la CI.

**Es la parte cara de HD.** Lo que más cuesta es escribir los tests, así que antes de ese paso el humano ve el mapa y elige el alcance.

```
0. detección ......... qué hay y cómo está
1. elección .......... runner, CI y modelos (humano)
2. mapa .............. mapper-<área> → reglas con su fuente → alcance y dudas (humano)
3. infraestructura ... runner, cobertura, fixtures, CI
4. escritura ......... test-<área>
5. control ........... suite completa → commits → control-suite (mutaciones) → una ronda de huecos
6. entrega ........... estado, entrega y cierre de la rama (PR → verde → merge)
```

| Quién | Qué hace | Qué no hace | Modelo |
|---|---|---|---|
| **Orquestador** | Detecta, pregunta, monta la infraestructura, reparte, corre la suite, commitea y entrega | No escribe los tests de las áreas ni lee los mapas enteros | el de la sesión |
| `mapper-<área>` (hasta 5) | Lista las reglas de su área con su fuente y `archivo:línea` | No edita ni escribe tests | mecánico |
| `test-<área>` (hasta 5) | Escribe los tests de su área y corre solo sus archivos | No toca producción, la configuración del runner ni archivos de otro; no commitea | tests |
| `control-suite` (uno) | Rompe reglas del núcleo y verifica que algún test falle | No corrige ni commitea | mecánico |

Los modelos son los que eligió el humano (`[decidido] Modelos` en la memoria). Los briefs van por ruta y cada agente deja su reporte en `.hd/suite/reports/`: al contexto del orquestador vuelve solo el resumen. Usá los agentes que hagan falta, no el máximo: un repo chico se resuelve con uno de cada uno.

**Retomar**: `.hd/suite/estado.md` lleva `En curso: Paso <n>` y se actualiza al cerrar cada paso; la línea se borra en el Paso 6. Si al arrancar está, seguí desde ahí. Después del Paso 2 es buen momento para seguir en una conversación nueva: todo lo necesario ya está escrito.

## Paso 0 — Detección

1. Leé la memoria del proyecto (como en `hd`) y el estado de la suite, si existe. Con Hiper-Driven-Memory, las rutas `.hd/suite/` de este archivo cambian: ver "Dónde se guarda" en `SKILL.md`.
2. Por repo: lenguaje, framework, gestor de paquetes, runner, tests, cobertura y CI.
3. **Si ya hay suite**, el baseline (verdes, rojos, cobertura, tiempos) sale de la última corrida de la CI en la rama base. Corréla en local solo si no hay una que sirva. Los rojos previos se reportan, no se arreglan.
4. Creá la rama de trabajo, **`test/suite`**, como dice el Paso 2 de `hd`. Si hay cambios sin commitear, no los toques ni los commitees, y anotá esos archivos: `control-suite` no los muta.

## Paso 1 — Elección

En un solo mensaje, lo que la memoria no tenga decidido: el runner de cada repo, la CI, si quiere flujos en el navegador y los modelos (como en la sección "Modelos" de `hd`).

## Paso 2 — Mapa, alcance y dudas

Despachá los `mapper-<área>` en un solo mensaje, con áreas que no se pisen. **Si ya hay suite**, mapeá solo lo que el reporte de cobertura muestra sin cubrir y el núcleo.

Cada uno entrega `.hd/suite/mapa/<área>.md`, con una línea por regla:

`<prioridad> | <condición → resultado> | <archivo:línea> | fuente: <...>`

- **Prioridad**: `núcleo` (dinero, permisos, datos, estados del negocio), `soporte` o `periferia`.
- **Fuente**, la primera que exista: memoria o humano, documentación, contrato o esquema, commit que la introdujo (`git log -L`, `git blame`). Si no hay ninguna, `solo código`.
- **Bordes y errores** de cada regla: vacío, nulo, límite, duplicado, permisos, concurrencia, zona horaria, redondeo; qué lanza y con qué código.
- **Bugs viejos**: los commits de fix, hotfix y revert del área. Cada uno es un test de regresión obligatorio, si ese código sigue vivo.
- **Bordes externos** que hay que mockear, y contratos con otros repos.

Su reporte, corto: cuántas reglas por prioridad, lo que parece código muerto, lo que parece un bug y las **dudas del núcleo** (reglas `solo código` que son raras o se contradicen).

Con esos reportes armá `.hd/suite/mapa.md` (índice de áreas y prioridades) y mandale al humano **un solo mensaje**:

- las áreas, con sus reglas por prioridad;
- **el alcance**, si no lo dijo: todo el repo, o solo el núcleo. Con solo el núcleo cuesta bastante menos, y el resto se va cubriendo con los cambios de `hd`;
- **hasta 10 dudas del núcleo**, con las opciones y tu recomendación. Si contesta "no sé", la regla queda `solo código`.

Cada respuesta va a la memoria y pasa a ser la fuente de esa regla en el mapa.

## Paso 3 — Infraestructura

1. Lo que falte de los puntos 2 a 5 del modo infraestructura (`SKILL.md`).
2. Corrida en paralelo, en orden aleatorio si el runner lo soporta, y reporte de duraciones.
3. Fixtures base: datos de prueba, reloj y HTTP falsos, base de prueba aislada.
4. Exclusiones de cobertura, cada una con su motivo (`reglas.md`, regla 14).
5. Commit: `hd(suite): infraestructura — <runner> + CI <servicio>`.

## Paso 4 — Escritura

Despachá los `test-<área>` en un solo mensaje, cada uno con sus propios archivos de test. El brief lleva:

- la ruta de su mapa y la de `reglas.md`;
- el alcance elegido, y que empiece por el núcleo y las regresiones;
- las convenciones del repo que aplican, copiadas;
- el comando para correr **solo sus archivos**, con cobertura y duraciones;
- la ruta de su reporte: reglas sin cubrir y por qué, caracterizaciones, hallazgos y tests de más de 3 s.

Termina cuando sus archivos pasan y cada regla de su alcance tiene su test o su motivo.

## Paso 5 — Control

1. **Corré la suite completa una vez**, con cobertura y duraciones y la salida a un log en `.hd/suite/logs/` (no se commitea). Se busca:
   - verde, salvo los fallos esperados y los rojos previos;
   - 90% de líneas y ramas **en cada módulo de núcleo** y, si el alcance es todo el repo, también en el total: un `utils` al 100% no puede esconder un núcleo al 70%;
   - ningún test por encima de 5 s.
2. **Commiteá** las áreas en verde, una por commit: `hd(suite): tests de <área>`.
3. **Despachá `control-suite`**, solo y con el árbol quieto. Los escritores no pueden certificar sus propios tests. Por cada área de núcleo elige hasta 5 reglas (20 en total), las de mayor riesgo. Por cada una aplica una mutación mínima (invertir una condición, correr un límite, saltear una validación), corre los tests afectados, anota si alguno falla y revierte con `git restore -- <archivo>`. No muta archivos que tenían cambios sin commitear. Al terminar, el código de producción queda como estaba. Reporta las mutaciones que sobrevivieron y los tests que violan la regla 7 o la 8.
4. **Una sola ronda de huecos**: cada escritor recibe la lista exacta de su área (líneas y ramas sin cubrir, tests rojos o lentos, mutaciones vivas) y corrige. Después se commitea, se repiten las mutaciones que sobrevivieron y se corre la suite completa una última vez. Si no hubo huecos, este punto no corre.
5. **Dejá el umbral de la CI** en su comando: 90% si se llegó. Si no se llegó, el número alcanzado, para que no retroceda sin dejar la CI siempre en rojo; el objetivo sigue siendo 90%, y en la entrega va qué falta y por qué. No se excluye código para llegar.

La estabilidad la prueba la CI, que es la segunda corrida, en otro orden y en otra máquina. Sin CI, repetí la suite en local una vez.

## Paso 6 — Entrega

1. **`.hd/suite/estado.md`**: runner, comandos, CI, alcance, cobertura total y por módulo de núcleo, umbral de la CI, duración, tests lentos, exclusiones, fallos esperados y mutaciones vivas. Una entrada fija en la memoria que apunte ahí. Commit: `hd(suite): estado y mapa`.
2. **Push, PR y vigilante**, como dicen los Pasos 5 y 6 de `hd`: PR de `test/suite` a la rama base, merge y limpieza cuando está en verde. Nunca a `main` sin la autorización explícita del humano.
3. **Si la CI da distinto que en local**, buscá la causa: si es del entorno, se corrige el workflow; si un test depende del orden, del reloj o de la máquina, se corrige el test.
4. **Entregá**, en este orden:
   - los hallazgos, con los que parecen bugs primero;
   - qué quedó protegido y qué no: cobertura, mutaciones muertas y vivas, reglas sin cubrir;
   - cuántas reglas del núcleo quedaron como caracterización, y cuáles conviene que confirme;
   - duración de la suite, link del PR y comando de tests afectados.

## Varios repos

- **Cada repo, su runner, su cobertura, su CI y sus commits.** El mapa vive en el repo principal y cada repo lleva su `estado.md`.
- **Los contratos se prueban de los dos lados**, contra el mismo esquema: el consumidor con un mock armado desde ese esquema, y el productor verificando que lo cumple.
- **Un flujo que cruza repos** se prueba de punta a punta solo si todos se levantan en local y entra en 5 s. Si no, lo cubren los contratos y se declara.
