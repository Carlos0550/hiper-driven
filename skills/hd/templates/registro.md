<!-- Registro de un pedido: lo abre el orquestador en el Paso 2 y lo completa en la entrega. -->

```md
# <slug>

**Fecha**: <YYYY-MM-DD HH:mm> (<zona>)
**Pedido**: <lo que dijo el humano, en sus palabras>
**Por qué**: <el objetivo o el motivo; si no lo dijo, lo que se infiere>
**Preguntas**: <n>/10 — ver memoria
**Asumido**: <qué> — confirmado por el humano | sin confirmar, una por línea
**Comportamiento esperado**: <regla por regla, con los casos borde> (solo en el modo mínimo; en el default va en el brief)
**Alcance**: <archivos, módulos o repos>
**Tamaño**: trivial | normal | riesgo alto
**Riesgo**: bajo | medio | alto — <motivos de la tabla>
**Modo**: default | mínimo
**Rama**: <rama> (desde <rama base> @ <sha>) — <checkout principal | worktree <ruta>>
**Corre junto a**: <pedidos en paralelo y por qué no se pisan> | ninguno
**Excepción asumida**: <si el cambio es grande o riesgoso, decilo acá>
**Suite**: existía (<runner>, baseline de afectados <verdes>/<total>, CI de la base <run> <verde | n rojos | sin corridas | sin CI>) | infraestructura montada con hd-suite-test, modo infraestructura (<sha>)
**Prototipo**: no aplica | no lo pidió | <ruta> — aprobado
**Agentes**: <agente> (<modelo>) — <LISTO | TRABADO | ...>, uno por línea | ninguno (modo mínimo)
**Revisión del orquestador**: <ok | n correcciones devueltas a <agente>: qué>
**Tests**: <archivos de test nuevos o modificados> — <qué reglas cubren>
**Tests afectados después**: <verdes>/<total>, cobertura del diff <n>% — ramas nuevas <cubiertas>/<total>, test más lento <s>
**Mutaciones**: <muertas>/<total> — sobrevivientes: <regla, archivo:línea> | ninguna
**Capturas**: no aplica | <ruta> — <n> vistas × <anchos> — hallazgos del script: <n> | no se pudo (<motivo>)
**Suite completa (CI)**: en el PR de la rama | sin CI
**Resultado**: <qué quedó hecho y qué no>
```
```
