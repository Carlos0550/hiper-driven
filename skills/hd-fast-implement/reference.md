# hd-fast-implement — referencia

No hace falta leer este archivo para correr la skill. Sirve cuando dudás si un atajo está permitido.

## Racionalizaciones comunes (y su realidad)

| Excusa | Realidad |
|---|---|
| "Es vía rápida, los tests los salteo" | La vía rápida resigna planificación, no la red de tests. Sin tests, el próximo cambio rompe este sin que nadie se entere. |
| "El repo no tiene runner, para un cambio chico no vale la pena" | Se monta igual la infraestructura (modo mínimo), una vez: son unos minutos. Los cambios siguientes ya la tienen. |
| "El repo está al 40%, monto la suite completa antes del cambio" | No. El 90% se exige sobre lo que toca el cambio. La suite entera es un pedido aparte del humano. |
| "El test lo escribo mirando lo que devuelve el código" | El esperado sale del pedido. Si copiás lo que devuelve, el test certifica lo que haya, bug incluido. |
| "Un test con un loop de veinte llamadas cubre todo" | Y tarda minutos. Parametrizá: cada caso, su test, con 5 s de tope. |
| "Rompí un test viejo, lo borro" | Si protegía una regla que el pedido cambia, se actualiza y se anota. Si no, el que está mal es el cambio. |
| "Toqué la interfaz, lo pruebo en el navegador" | No hay auditoría visual. El comportamiento lo cubren los tests: si una regla de la interfaz no tiene test, lo que falta es el test. |
| "Delego el cambio a un subagente para ir más rápido" | En la vía rápida el trabajo lo hace el mismo agente. |
| "El cambio es grande, lo derivo a HD" | No lo decidís vos. Se ofrece una vez y se registra el riesgo. |
| "Commiteo el código ahora y los tests después" | El commit del cambio lleva sus tests. |
| "La suite tenía rojos antes, uno más no se nota" | Por eso se toma el baseline: un rojo nuevo es tuyo. |
| "Corro la suite completa una vez, para estar seguro" | Son 20 a 50 minutos con la máquina tomada. En local, los afectados; la suite completa, en la CI. |
| "Espero la CI antes de entregar" | No hace falta: se entrega con el link del run, que es el veredicto de la suite completa. Solo se espera si el humano lo pide. |
| "No hace falta registrar, está en el chat" | El chat se pierde. El registro dice qué se pidió, por qué y con qué riesgo. |
| "Ya estoy en dev, commiteo directo ahí" | El cambio va en `hd-fast/<slug>`, creada desde dev. Dev queda intacta hasta que el humano decida integrarlo. |
