# hd — cierre: qué hacer con lo que devuelve el vigilante

Parte interna de `hd`. Leelo cuando `pr.sh vigilar` termina.

| Resultado | Qué se hace |
|---|---|
| `VERDE` | El comando `cerrar` que imprime, desde el checkout principal: mergea, actualiza la base, quita el worktree y borra la rama. De a un cierre por vez. Después, mirá la cola. |
| `VERDE_ESPERA_OK` | Riesgo alto: mandale al humano el link y **los puntos calientes del diff** (hasta 5 líneas, `archivo:región` y por qué importa: la migración, el chequeo de permisos, el cálculo de dinero) y esperá su OK. Con el OK, el comando `cerrar` que imprimió, con `--ok "<su respuesta textual>"`. Si pide cambios, van a la rama y se vuelve a vigilar. |
| `ROJO` | Es del cambio hasta que se demuestre lo contrario: ese test en local, en la rama y en la base (worktree temporal). Si lo rompió el cambio, lo corrige quien lo escribió, push y vigilar de nuevo: **dos rondas** como mucho. Inestable: `gh run rerun <id> --failed`, una vez. Si ya fallaba en la base, decide el humano. |
| `CONFLICTO` | `git merge <remote>/<rama base>` en la rama (nunca rebase), resolver, tests afectados, push, vigilar. En `.hd/*.jsonl` no debería pasar (`merge=union`); si pasa, conservá las líneas de los dos lados. Si chocó código, no eran independientes: anotalo. Dos decisiones en conflicto: preguntá. |
| `BASE_AVANZO` | Normal tras otro merge: `git fetch`, `git merge <remote>/<rama base>`, push, vigilar. |
| `SIN_CHECKS` | Sin CI no hay verde: el PR queda abierto y decide el humano. |
| Otro | No fuerces nada (`--admin`, `-D`, `stash`): contá qué quedó y qué falta. |

- Si hubo `ROJO`, actualizá `ci_rojos` en las métricas del registro.
- El árbol se conserva hasta el merge; a una rama con PR abierto solo suben correcciones de la CI.
- "No está listo" o "probalo antes de integrar" no se mergea hasta resolverse; lo que depende de eso espera.
- Varios repos: cada uno con su rama, base y PR; se mergean cuando todos los del pedido están en verde.
- Sin remote o sin `gh`: queda la rama y decide el humano. GitLab o Bitbucket: lo mismo con su herramienta.
