# hd-suite-test — referencia

No hace falta leer este archivo para correr la skill. Sirve cuando dudás si un atajo está permitido.

## Racionalizaciones comunes (y su realidad)

| Excusa | Realidad |
|---|---|
| "Llegué al 90%, la suite está" | El 90% dice que el código se ejecutó. Que esté protegido lo dicen las mutaciones. |
| "Corro el código y pongo de esperado lo que da" | Así el test aprueba también los bugs. El esperado sale de la fuente; si no hay, es una caracterización y se declara. |
| "Este `if` es raro, seguro es código muerto" | Es una pista. Se busca de dónde salió; si es del núcleo y no se sabe, se pregunta. |
| "Parece un bug, marco como esperado lo que yo haría" | Sin una fuente, lo correcto lo decide el humano. Va como hallazgo. |
| "Un test que recorre todos los casos es más completo" | Es más lento y, cuando falla, no dice cuál. Parametrizá: cada caso, su test. |
| "Subo el timeout a 30 s, el endpoint es lento" | El test mockea lo lento. Un test de 30 s es una suite de horas. |
| "Excluyo este módulo y llego al 90" | Excluir lógica de negocio es mentir con la cobertura. Se reporta lo que falta. |
| "Mockeo la función que estoy probando, es más fácil" | Entonces el test prueba el mock. Se mockea el borde, no la unidad. |
| "Toco un poco el código para poder testearlo" | Esta skill no toca producción. Lo no testeable es un hallazgo. |
| "Despacho 5 mapeadores y 5 escritores, por las dudas" | Cada agente cuesta. Un repo chico se resuelve con uno de cada uno. |
| "El modo completo corre la suite en local, `hd` también puede" | El modo completo la está creando y tiene que medirla. `hd` corre los tests afectados y lee la CI. |
| "Sin CI no hay suite completa, la corro en local" | Tampoco. Se registra el riesgo y se le avisa al humano. |
| "La suite está al 60%, `hd` tiene que completarla antes de arrancar" | `hd` solo usa el modo infraestructura. El 90% se exige sobre las líneas del diff de cada cambio. |
| "Ya que monto el runner en modo infraestructura, mapeo un poco la app" | El modo infraestructura no mapea ni escribe tests de la app. Cada cambio escribe los suyos. |
