<!-- Registro de un pedido: lo abre el orquestador en el Paso 2 y lo completa en la entrega.
     La línea de Métricas va siempre con este formato (clave=valor; ...): la lee `hdm.py stats`.
     inicio: al abrir el registro. fin: en la entrega. rondas y preguntas: las del Paso 1 y las del camino.
     correcciones: las que la revisión devolvió a un agente o que te corregiste vos.
     codigo: quién lo escribió.
     ci_rojos: los ROJO del vigilante antes del verde; se actualiza en el cierre. commits: los del cambio y sus tests. -->

```md
# <slug>

**Fecha**: <YYYY-MM-DD HH:mm> (<zona>)
**Pedido**: <lo que dijo el humano, en sus palabras>
**Por qué**: <el objetivo o el motivo; si no lo dijo, lo que se infiere>
**Preguntas**: <n>/10 — ver memoria
**Asumido**: <qué> — confirmado por el humano | sin confirmar, una por línea
**Comportamiento esperado**: <regla por regla, con los casos borde> (solo si no hay briefs; si no, va en el brief)
**Alcance**: <archivos, módulos o repos>
**Tamaño**: trivial | normal | riesgo alto
**Riesgo**: bajo | medio | alto — <motivos de la tabla>
**Código**: orquestador | dev — <motivo: extenso (partes: <...>), otros pedidos en curso, lo pidió el humano>
**Rama**: <rama> (desde <rama base> @ <sha>) — <checkout principal | worktree <ruta>>
**Corre junto a**: <pedidos en paralelo y por qué no se pisan> | ninguno
**Excepción asumida**: <si el cambio es grande o riesgoso, decilo acá>
**Suite**: existía (<runner>, baseline de afectados <verdes>/<total>, CI de la base <run> <verde | n rojos | sin corridas | sin CI>) | infraestructura montada con hd-suite-test, modo infraestructura (<sha>)
**Prototipo**: no aplica | no lo pidió | <ruta> — aprobado
**Agentes**: <agente> (<modelo>) — <LISTO | TRABADO | ...>, uno por línea | ninguno (trivial) | ninguno: el harness no lanza subagentes, sin verificación independiente
**Revisión**: <ok | n correcciones: qué, quién la encontró (orquestador, test, revisor) y quién la corrigió>
**Tests**: <archivos de test nuevos o modificados> — <qué reglas cubren>
**Tests afectados después**: <verdes>/<total>, cobertura del diff <n>% — ramas nuevas <cubiertas>/<total>, test más lento <s>
**Mutaciones**: <muertas>/<total> — sobrevivientes: <regla, archivo:línea> | ninguna
**Capturas**: no aplica | <ruta> — <n> vistas × <anchos> — hallazgos del script: <n> | no se pudo (<motivo>)
**Suite completa (CI)**: en el PR de la rama | sin CI
**Resultado**: <qué quedó hecho y qué no>
**Tiempos**: <la línea `tiempos` de `avance.py ver <slug>`>
**Métricas**: inicio=<YYYY-MM-DDTHH:MM>; fin=<YYYY-MM-DDTHH:MM>; tamaño=<trivial|normal|riesgo-alto>; codigo=<orquestador|dev>; rondas=<n>; preguntas=<n>; correcciones=<n>; mutaciones=<muertas>/<total>; ci_rojos=<n>; commits=<sha>,<sha>
```
```
