# hd-implement — referencia

No hace falta leer este archivo para correr la skill. Sirve cuando dudás si un atajo está permitido.

## Racionalizaciones comunes (y su realidad)

| Excusa | Realidad |
|---|---|
| "Tengo el contexto en el chat, no hace falta releer el paquete" | Esta fase arranca en una conversación nueva a propósito: la fuente es el paquete y `estado.md`. |
| "Ya estoy en dev, trabajo acá y me ahorro la rama" | El trabajo siempre va en `hd/<trabajo>`, creada desde donde está el humano. |
| "El paquete está aprobado, ejecuto y listo" | El paquete se escribió sin el código delante. La re-derivación es el primer trabajo. |
| "La suite está al 60%, corro hd-suite-test completa antes de la ola 1" | No. La cadena solo monta la infraestructura (modo mínimo) si falta. El 90% se exige sobre lo que toca cada ola. |
| "Que el dev escriba sus tests, conoce el código" | Por eso mismo no: escribiría el esperado mirando lo que hizo. El test sale del plan, y lo escribe otro. |
| "Los tests los escribo cuando el código esté, así no fallan" | Se escriben a la vez, desde el plan. Que fallen hasta que el código esté es lo esperado. |
| "El test falla, ajusto el esperado" | El esperado es el plan. Si el código no lo cumple, se corrige el código. |
| "Un test que recorre todos los casos en un loop es más completo" | Y tarda minutos. Se parametriza: cada caso, su test, con 5 s de tope. |
| "Subo el timeout, este test necesita más" | Se mockea lo lento. Un test de más de 5 s es rojo. |
| "Corro la suite completa en el gate, por las dudas" | Son 20 a 50 minutos por ola. En local van los tests afectados; la suite completa la corre la CI. |
| "Espero la CI antes de lanzar la ola siguiente" | La ola no la espera: sus rojos entran al gate siguiente o a la revisión. |
| "Le paso al dev el spec, el ledger y la memoria, por las dudas" | Cada agente recibe su paquete: su plan, su zona y las líneas que su plan cita. Lo demás es contexto que se paga en cada turno. |
| "Pongo un ScheduleWakeup por si el agente no avisa" | Los agentes avisan al terminar. Cada turno de espera relee todo el contexto del orquestador. |
| "Parto la pieza en dos para tener un equipo" | El equipo sale de las piezas que arrancan juntas. Una pieza indivisible va con un dev. |
| "Llegamos al 85%, alcanza" | El gate pide 90% de líneas y ramas sobre lo que tocó la ola. Lo que falta va al fixer. |
| "Reviso rápido antes de consolidar" | La fase 3 no revisa. Gate e inspección de zonas nada más. |
| "Una corrección más y converge" | Una corrección y un retoque mecánico. Si no alcanza, freno real. |
| "Lo arreglo yo, lanzar un agente es overhead" | El orquestador no escribe producción ni tests. |
| "Uso Fable para los devs, es mejor" | En Claude Code la tabla es fija: Sonnet para implementación. Fable solo si el humano lo pidió por nombre. |
| "Sigo con la revisión en esta conversación, ya tengo todo cargado" | La revisión arranca en una conversación nueva: cada turno acá ya carga el contexto de todas las olas. |
| "El proyecto delega en Ollama, pero la skill dice tabla fija en Claude Code" | La regla de delegación del proyecto manda para los roles que cubre. La tabla solo completa los que no nombra. |
