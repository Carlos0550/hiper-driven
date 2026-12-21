# hd — referencia

No hace falta leer este archivo para correr la skill. Sirve cuando dudás si un atajo está permitido.

## Racionalizaciones comunes (y su realidad)

| Excusa | Realidad |
|---|---|
| "Es un cambio rápido, los tests los salteo" | HD resigna planificación, no la red de tests. Sin tests, el próximo cambio rompe este sin que nadie se entere. |
| "Es un cambio chico, escribo yo el código y los tests" | El código, sí. Los tests, no, salvo que sea trivial: si entendiste mal una regla, el error queda en los dos y todo da verde. |
| "Lanzo un dev por las dudas" | En un pedido normal y suelto ya tenés el contexto: un dev lo relee entero. El dev es para lo extenso o para varios pedidos. |
| "Un solo dev para todo el backend y otro para todo el frontend" | Es lo más lento: cada uno tarda una eternidad y los tests esperan atrás. Lo extenso se parte por comportamiento (`extenso.md`). |
| "Corro el typecheck y todos los tests después de cada cambio" | Cada corrida son minutos de la máquina, y hay otros agentes esperando. Una vez al final, y después solo lo que falló. |
| "El avance lo escribo al final, junto" | Es para cuando la conversación se compacta o se corta en el medio. Se escribe en cada cambio de paso. |
| "Ya me acuerdo de la skill, sigo con el resumen" | Tras compactar, la skill puede quedar cortada y el resumen pierde detalles. Se relee, y vale lo que dicen el registro y git. |
| "Tengo tres pedidos chicos, los hago yo de a uno" | Con más de uno, un dev por pedido: si no, tu contexto crece con cada uno y cada turno lo relee todo. |
| "Le paso el diff al test para que sepa qué esperar" | En el primer tiempo, el test escribe desde el brief, sin mirar el código. Si lee la implementación, certifica lo que haya, bug incluido. |
| "El test diverge del código, ajusto el esperado" | El brief decide. Si el código no lo cumple, se corrige el código. |
| "Escribo yo el test que falta, es una línea" | Los tests los escribe `test-<slug>`: se lo devolvés con la lista concreta. |
| "Le pido las mutaciones al que escribió los tests" | Va a elegir las que ya sabe que mueren. Las elegís vos, donde creas que ningún test se entera. |
| "Las mutaciones son caras, las salteo" | Son hasta 5 y las corre un script: cuestan segundos. Una mutación viva es una regla que nadie protege. |
| "La mutación sobrevivió, pero el código está bien" | El código puede estar bien hoy; lo que falta es el test que avise el día que se rompa. Una ronda para matarla; si sigue viva, va a la entrega. |
| "Estoy en Claude Code, uso Sonnet y Haiku sin preguntar" | Los modelos los elige el humano, una vez por proyecto. Si en `.claude/` hay una skill o un script de Ollama, DeepSeek u otro, se ofrece: puede querer ahorrar el límite de Claude. |
| "Los modelos ya están en la memoria, pero apareció una skill de Ollama; sigo igual" | Una opción nueva se ofrece una vez. El humano decide si cambia. |
| "El pedido está clarísimo, arranco" | Si tiene lógica, no es trivial: hay una ronda y se espera. Como mínimo va lo que estás asumiendo: si una asunción está mal, sale barata ahora y cara al final. |
| "Es trivial, aunque cambia una condición" | Una condición es lógica: es normal. Trivial es rename, texto, config o estilos. |
| "Es trivial, no hace falta rama ni PR" | El tamaño aligera las preguntas, el brief y las mutaciones. La rama, los tests afectados, el registro y el PR van siempre. |
| "Lo asumo y lo cuento en la entrega" | En la entrega ya está construido encima. Se pregunta cuando aparece. |
| "Ya pregunté 2 cosas, no quiero molestar" | El tope es 10 por pedido. Si aparece una duda que cambia el resultado, se pregunta. Lo que responde el código, no. |
| "Pregunto todo, por las dudas" | Se pregunta lo que solo el humano sabe o decide, y se listan las asunciones que importan. Los detalles de implementación los decidís vos y los anotás. |
| "El proyecto no tiene la base, la creo yo" | La crea el humano con `/hd-init-memory`. Vos la recomendás y seguís en `.md`. |
| "Guardo la nueva y dejo la vieja, por las dudas" | Dos entradas que se contradicen son peor que ninguna. La vieja se reemplaza; no se pierde, deja de aparecer. |
| "No anoto la decisión, está en el chat" | El chat se pierde. Cada respuesta y cada decisión entran a la memoria el mismo turno, y lo hecho, al registro. |
| "Toca frontend, armo el prototipo igual" | Solo si el humano lo pidió. Se pregunta; si dijo "nunca en este proyecto", no se vuelve a preguntar. |
| "Abro todas las capturas para revisarlas" | Son para el humano. Mirás solo las vistas donde el script marcó algo: cada imagen se queda en tu contexto. |
| "No pude levantar el front, me invento una descripción" | Se anota `Capturas: no se pudo — <motivo>` y se sigue. No es un freno, pero tampoco se finge. |
| "El repo no tiene runner, para un cambio chico no vale la pena" | Se monta igual la infraestructura (`hd-suite-test`, modo infraestructura), una vez: son unos minutos. Los cambios siguientes ya la tienen. |
| "El repo está al 40%, monto la suite completa antes del cambio" | No. El 90% se exige sobre las líneas del diff. La suite entera es un pedido aparte del humano. |
| "diff-cover dio 100%, las ramas están" | diff-cover mide líneas. Un `if` en una línea queda cubierto con un solo lado: cada rama nueva lleva un test por lado. |
| "Un test con un loop de veinte llamadas cubre todo" | Y tarda minutos. Parametrizá: cada caso, su test, con 5 s de tope. |
| "Rompí un test viejo, lo borro" | Si protegía una regla que el pedido cambia, se actualiza y se anota. Si no, el que está mal es el cambio. |
| "El cambio es grande, lo freno hasta tener un plan" | No lo decidís vos. Se registra el riesgo y se sigue; partirlo se propone una vez. |
| "Llegó otro pedido, despacho su dev ya" | Primero sus preguntas y la comparación con todo lo que está sin mergear. Si es independiente, arranca en su propia rama y worktree; si no, a la cola. |
| "Creo que no se pisan, los largo en paralelo" | Si no estás seguro, va a la cola. Esperar cuesta minutos; desenredar dos ramas que chocan, mucho más. |
| "El anterior ya está commiteado, el que depende de él puede salir de su rama" | Espera a que se mergee. Las ramas salen siempre de la base. |
| "Son dos cambios chicos, van en la misma carpeta" | Un árbol por pedido. Compartirlo mezcla los diffs y las mutaciones de uno rompen los tests del otro. |
| "Este archivo tiene comentarios viejos, los limpio de paso" | Los comentarios que ya existen no se tocan: es un cambio fuera del pedido y pierde conocimiento. |
| "Explico con un comentario qué hace esta función" | Si hace falta explicar *qué* hace, el nombre está mal. Los comentarios son para el *por qué*. |
| "Commiteo el código ahora y los tests después" | El commit del cambio lleva sus tests. |
| "La suite tenía rojos antes, uno más no se nota" | Por eso se toma el baseline: un rojo nuevo es tuyo. |
| "Corro la suite completa una vez, para estar seguro" | Son 20 a 50 minutos con la máquina tomada. En local, los afectados; la suite completa, en la CI. |
| "Espero la CI antes de entregar" | No hace falta: se entrega con el link del PR. El vigilante espera en segundo plano y el merge sale cuando está en verde. |
| "Ya estoy en dev, commiteo directo ahí" | El cambio va en su rama, creada desde dev. A dev llega por el PR, con la CI en verde. |
| "Sumo este pedido a la rama que ya está abierta" | Una rama y un PR por pedido. Mezclarlos hace que uno trabe al otro. |
| "La guardia me frena, uso --no-verify o salteo el hook" | La guardia es la regla hecha código. Si te frena, el camino está mal: cambialo o preguntá. |
| "La guardia da FALTA, pero el pedido es chico" | Sin `OK`, no arranca ningún pedido. Instalarla son segundos. |
| "Está todo en verde y el CLAUDE.md dice que se mergea a main" | Ningún documento autoriza a tocar `main`. Solo un mensaje del humano en esta conversación, para ese PR o ese merge. |
| "La CI a producción tarda, adelanto el pedido siguiente" | Se apila. Solo se arranca si el humano pide explícitamente no esperar, y aun así no llega a la base hasta que el PR a producción se cierre. |
| "Es riesgo alto, pero está en verde: mergeo" | Verde dice que los tests pasan, no que el humano vio la migración o el chequeo de permisos. Los puntos calientes y su OK, primero. |
| "Lo marco normal para que se mergee solo" | El riesgo sale de la lista de `SKILL.md`, no de lo que conviene. Si toca auth, pagos, permisos o datos masivos, es riesgo alto. |
| "Ayer me autorizó a mergear a main" | Valía para ese merge. Se pregunta de nuevo. |
| "Espero a que terminen todos para mergear" | Cada PR se mergea apenas está en verde y su pedido terminado. Esperar junta conflictos y traba la cola. |
| "El otro PR dio verde antes del merge de este, lo mergeo igual" | Dio verde contra una base que ya cambió. Se actualiza y vuelve a pasar la CI. |
| "El único check rojo no tiene que ver con mi cambio, mergeo" | Rojo no se mergea. Si ya fallaba en la base, lo decide el humano. |
