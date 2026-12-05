# hd-review — referencia

No hace falta leer este archivo para correr la skill. Sirve cuando dudás si un atajo está permitido.

## Racionalizaciones comunes (y su realidad)

| Excusa | Realidad |
|---|---|
| "Un revisor por ola es más prolijo" | Cada revisor relee el spec y la memoria. La revisión se corta por zonas del diff, no por olas: uno de cada uno si el diff es chico, hasta 3 si es grande. |
| "Lanzo el auditor adversarial igual, por las dudas" | Sin superficie nueva no hay qué atacar que no haya atacado otro trabajo. Se anota `no aplica` y se sigue. |
| "La cobertura está al 100%, los tests sirven" | La cobertura dice qué líneas se ejecutaron, no qué se verificó. La mutación sobreviviente es la prueba. |
| "Diez mutaciones dan más confianza que cinco" | Las cinco de mayor riesgo cubren lo que importa. Más es tiempo de máquina sobre reglas menores. |
| "Corrijo también las bajas, ya que estoy" | Las bajas se registran y van al cierre. Corregirlas cuesta una tanda de fixers por cosas cosméticas. |
| "Le paso los 80 hallazgos a un solo fixer" | Paquetes de 15. Un fixer con 80 hallazgos lee todo en cada turno y se pierde. |
| "Pego los reportes para consolidar" | Consolida el script. Al contexto entra una línea. |
| "Espero la CI de la tanda y después la de la corrección" | Una sola espera: la del commit que se va a cerrar. |
| "Pongo un ScheduleWakeup de respaldo" | Los agentes avisan al terminar y la CI se espera con `gh run watch` en segundo plano. |
| "El test lo ajusto a lo que devuelve el fix" | El esperado sale del plan. Si el fix no lo cumple, el fix está mal. |
| "Una segunda corrección y converge" | Una corrección y un retoque mecánico. Si no alcanza, freno real con diagnóstico. |
| "El ataque rompió, pero es improbable" | Si rompe en local, rompe en producción. Se corrige o se registra con ruling. |
| "Ataco staging, es más real" | Solo local. |
| "Uso Fable para revisar, es mejor" | En Claude Code los revisores van con Opus. Fable solo si el humano lo pidió por nombre. |
| "El proyecto delega en Ollama, pero la skill dice tabla fija en Claude Code" | La regla de delegación del proyecto manda para los roles que cubre. La tabla solo completa los que no nombra. |
