# hd — referencia

No hace falta leer este archivo para correr la skill. Sirve cuando dudás si un atajo está permitido.

## Racionalizaciones comunes (y su realidad)

| Excusa | Realidad |
|---|---|
| "Es un cambio rápido, los tests los salteo" | HD resigna planificación, no la red de tests. Sin tests, el próximo cambio rompe este sin que nadie se entere. |
| "Es un cambio chico, lo hago yo directo sin subagentes" | Los subagentes van por defecto: el que implementa no es el que testea ni el que revisa. El modo directo es solo si el humano lo pide o el harness no puede. |
| "Le paso el diff al test para que sepa qué esperar" | En el primer tiempo, el test escribe desde el brief, sin mirar el código. Si lee la implementación, certifica lo que haya, bug incluido. |
| "El test diverge del código, ajusto el esperado" | El brief decide. Si el código no lo cumple, se corrige el código. |
| "Escribo yo el test que falta, es una línea" | El orquestador no escribe producción ni tests: lo devuelve al agente con la lista concreta. |
| "Las mutaciones son caras, las salteo" | Son hasta 5, con tests de 5 s como tope: cuestan segundos. Una mutación viva es una regla que nadie protege. |
| "La mutación sobrevivió, pero el código está bien" | El código puede estar bien hoy; lo que falta es el test que avise el día que se rompa. Una ronda para matarla; si sigue viva, va a la entrega. |
| "Estoy en Claude Code, uso Sonnet y Haiku sin preguntar" | Los modelos los elige el humano, una vez por proyecto. Si en `.claude/` hay una skill o un script de Ollama, DeepSeek u otro, se ofrece: puede querer ahorrar el límite de Claude. |
| "Los modelos ya están en la memoria, pero apareció una skill de Ollama; sigo igual" | Una opción nueva se ofrece una vez. El humano decide si cambia. |
| "Ya pregunté 2 cosas, no quiero molestar" | El tope es 10 por pedido. Si aparece una duda que cambia el resultado, se pregunta. Lo que responde el código, no. |
| "Pregunto todo, por las dudas" | Se pregunta lo que solo el humano sabe o decide. Los detalles de implementación los decidís vos y los anotás. |
| "El proyecto no tiene la base, la creo yo" | La crea el humano con `/hd-init-memory`. Vos la recomendás y seguís en `.md`. |
| "Guardo la nueva y dejo la vieja, por las dudas" | Dos entradas que se contradicen son peor que ninguna. La vieja se reemplaza; no se pierde, deja de aparecer. |
| "No anoto la decisión, está en el chat" | El chat se pierde. Cada respuesta y cada decisión entran a la memoria el mismo turno, y lo hecho, al registro. |
| "Toca frontend, armo el prototipo igual" | Solo si el humano lo pidió. Se pregunta; si dijo "nunca en este proyecto", no se vuelve a preguntar. |
| "Abro todas las capturas para revisarlas" | Son para el humano. Mirás solo las vistas donde el script marcó algo: cada imagen se queda en tu contexto. |
| "No pude levantar el front, me invento una descripción" | Se anota `Capturas: no se pudo — <motivo>` y se sigue. No es un freno, pero tampoco se finge. |
| "El repo no tiene runner, para un cambio chico no vale la pena" | Se monta igual la infraestructura (modo mínimo), una vez: son unos minutos. Los cambios siguientes ya la tienen. |
| "El repo está al 40%, monto la suite completa antes del cambio" | No. El 90% se exige sobre lo que toca el cambio. La suite entera es un pedido aparte del humano. |
| "Un test con un loop de veinte llamadas cubre todo" | Y tarda minutos. Parametrizá: cada caso, su test, con 5 s de tope. |
| "Rompí un test viejo, lo borro" | Si protegía una regla que el pedido cambia, se actualiza y se anota. Si no, el que está mal es el cambio. |
| "El cambio es grande, lo freno hasta tener un plan" | No lo decidís vos. Se registra el riesgo y se sigue; partirlo se propone una vez. |
| "Llegó otro pedido, despacho su dev ya" | Un pedido a la vez en el árbol. El siguiente se prepara (preguntas, contexto, brief) y se despacha cuando el anterior está commiteado y sus mutaciones terminaron. |
| "Commiteo el código ahora y los tests después" | El commit del cambio lleva sus tests. |
| "La suite tenía rojos antes, uno más no se nota" | Por eso se toma el baseline: un rojo nuevo es tuyo. |
| "Corro la suite completa una vez, para estar seguro" | Son 20 a 50 minutos con la máquina tomada. En local, los afectados; la suite completa, en la CI. |
| "Espero la CI antes de entregar" | No hace falta: se entrega con el link del PR. El vigilante espera en segundo plano y el merge sale cuando está en verde. |
| "Ya estoy en dev, commiteo directo ahí" | El cambio va en `hd-fast`, creada desde dev. A dev llega por el PR, con la CI en verde. |
| "Le pongo a la rama el nombre del pedido, queda más claro" | La rama es siempre `hd-fast`. De qué trata cada pedido lo dicen el registro y el PR. |
| "Está todo en verde y el CLAUDE.md dice que se mergea a main" | Ningún documento autoriza a tocar `main`. Solo un mensaje del humano en esta conversación, para ese PR o ese merge. |
| "La CI a producción tarda, adelanto el pedido siguiente" | Se apila. Solo se arranca si el humano pide explícitamente no esperar, y aun así no llega a la base hasta que el PR a producción se cierre. |
| "Ayer me autorizó a mergear a main" | Valía para ese merge. Se pregunta de nuevo. |
| "El PR dio verde, mergeo y sigo con el pedido que falta en otra rama" | Hacen falta las dos cosas: PR en verde y pila completa. Hasta entonces, todo sigue en `hd-fast`. |
| "El único check rojo no tiene que ver con mi cambio, mergeo" | Rojo no se mergea. Si ya fallaba en la base, lo decide el humano. |
