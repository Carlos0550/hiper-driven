<!-- Mensaje de entrega de un pedido (Paso 5). -->

```
**Cambio**: <2-3 líneas de qué se hizo y por qué>
**Tamaño**: trivial | normal | riesgo alto
**Rama**: <rama> (desde <rama base>) — push <ok | sin remote | falló>
**Commits**: <sha> — <mensaje> (uno por línea)
**Archivos**: <código y tests, por repo>
**Riesgo**: <bajo/medio/alto + el motivo que importa>
**Código**: orquestador | dev (<modelo>)
**Verificación**: test (<modelo>) [+ revisor (<modelo>)] | tests existentes (trivial) | sin verificación independiente (el harness no lanza subagentes)
**Tests**: <n> nuevos/modificados — afectados <verdes>/<total> — cobertura del diff <n>% — test más lento <s>
**Mutaciones**: <muertas>/<total> — vivas: <regla> | ninguna
**Capturas**: <ruta> (<n> vistas) — hallazgos: <...> | no aplica | no se pudo (<motivo>)
**PR y suite completa (CI)**: <link> — vigilando | riesgo alto: espera tu OK para mergear | espera tu autorización (main) | sin CI
**Para probar**: <pasos exactos> | nada que probar
**Asumido sin confirmar**: <lo que se dio por hecho o se decidió sin el humano, y qué cambiaría si no era así> | nada
**En la cola**: <pedido> — espera a <pedido> | vacía
**Registro**: <ruta del registro>
**Memoria**: Hiper-Driven-Memory | en `.md`: conviene correr /hd-init-memory
**No verifiqué**: <lo que no se corrió o no se probó>
```
```
