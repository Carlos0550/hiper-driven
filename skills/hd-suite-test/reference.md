# hd-suite-test — referencia

No hace falta leer este archivo para correr la skill. Sirve cuando dudás si un atajo está permitido.

## Racionalizaciones comunes (y su realidad)

| Excusa | Realidad |
|---|---|
| "Un test que recorre todos los casos es más completo" | Es más lento y, cuando falla, no dice cuál. Parametrizá: cada caso, su test. |
| "Subo el timeout a 30 s, el endpoint es lento" | El test mockea lo lento. Un test de 30 s es una suite de horas. |
| "Este `if` es raro, seguro es código muerto" | Es una cicatriz hasta que git o el humano digan lo contrario: se cubre y se pregunta en el reporte. |
| "Excluyo este módulo y llego al 90" | Excluir lógica de negocio para llegar al número es mentir con la cobertura. Se reporta lo que falta. |
| "El código está así, escribo el esperado que da" | Si parece un bug, es fallo esperado más hallazgo. Un test que certifica un bug lo protege. |
| "Mockeo la función que estoy probando, es más fácil" | Entonces el test prueba el mock. Se mockea el borde, no la unidad. |
| "Toco un poco el código para poder testearlo" | Esta skill no toca producción. Lo no testeable es un hallazgo. |
| "Con cobertura de líneas alcanza" | Las reglas viven en las ramas. Se miden las dos. |
| "Lo corro una vez y listo" | Una segunda corrida en otro orden destapa los tests que dependen de otros. |
| "El escritor no puede ejecutar, como el resto de HD" | Es la excepción de esta skill: un test que nunca corrió no es un test. Solo corre sus archivos. |
| "Si esta skill corre la suite completa en local, las demás también pueden" | Esta la está creando y tiene que medirla. Las demás corren los tests afectados y leen la CI. |
| "Sin CI no hay suite completa, la corro en local" | Tampoco. Se registra el riesgo y se le avisa al humano: la máquina no se bloquea 50 minutos. |
| "La suite está al 60%, la cadena tiene que completarla antes de arrancar" | La cadena solo usa el modo mínimo, y solo si falta el runner o la CI. El 90% se exige sobre lo que toca cada cambio. La suite entera es un pedido aparte del humano. |
| "Ya que monto el runner en modo mínimo, mapeo un poco la app" | El modo mínimo no mapea ni escribe tests de la app. Cada cambio escribe los suyos. |
