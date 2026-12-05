# hd-discovery — referencia

No hace falta leer este archivo para correr la skill. Sirve cuando dudás si un atajo está permitido.

## Racionalizaciones comunes (y su realidad)

| Excusa | Realidad |
|---|---|
| "Pregunto todo, así no asumo nada" | Cada pregunta técnica le cuesta tiempo al humano. Lo técnico lo decidís vos y lo mostrás en el resumen: el humano corrige en una línea lo que no le cierre. |
| "Decido yo si el bucket es público o privado" | Si sale mal cuesta caro: deja de ser técnica y se pregunta. |
| "Pregunto '¿cómo manejamos el stock?'" | Una pregunta abierta obliga al humano a diseñar. Se pregunta el caso: "si el stock se agota a mitad del pago, ¿qué pasa?", con opciones. |
| "Una pregunta por turno es más clara" | Alarga el proceso sin agregar claridad. Rondas cortas, agrupadas por tema, con la recomendada primero. |
| "Mando quince preguntas juntas para terminar rápido" | Hasta 4 por ronda. Si hacen falta quince, la mitad eran auto-decisiones. |
| "Explico los comportamientos, confirmo y después muestro el resumen" | Es un solo resumen con una sola aprobación. Dos confirmaciones del mismo contenido le cuestan dos turnos al humano. |
| "El runner de tests lo elige la implementación" | La implementación no le pregunta nada al humano. Si no hay suite, el runner se decide acá. |
| "El resumen es un teaser; el detalle está en el spec" | El humano no lee el spec: el resumen es su contrato real. |
| "El research ya lo verificó, no hace falta que abra el archivo" | El research es una pista, no evidencia. |
| "Ya me lo respondió en el chat, no hace falta la memoria" | La fase 3 trabaja desde el paquete y la memoria, no desde el chat, que además se compacta. |
| "El prototipo lo hago solo, es más rápido" | Con hasta 5 agentes coordinados es más rápido y el humano espera menos. |
| "El humano aprobó, le pregunto una cosita más" | Aprobado es aprobado. |
| "El humano sacó la mitad del alcance, pero el modo queda en mega" | El modo sigue al alcance: baja, con el motivo anotado. |
| "Todos los subagentes con el mejor modelo, por las dudas" | En Claude Code la tabla por rol es fija: Haiku para lo mecánico, Sonnet para implementar, Opus para auditar. Fable solo si el humano lo pide por nombre. |
| "En este harness elijo yo los modelos, total sé cuáles son buenos" | Fuera de Claude Code, los modelos por rol los elige el humano entre los disponibles, una vez por proyecto. |
| "La suite del repo está al 60%, la monto completa antes de arrancar" | La cobertura global no dispara nada en la cadena. Solo se monta la infraestructura si falta el runner o la CI; montar la suite entera es un pedido aparte. |
