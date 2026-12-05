<!--
  Notas de discovery — Framework Hiper-driven (HD)
  Las escribe el orquestador durante los pasos 1-5.
  NO son el spec: son la materia prima. El spec se escribe en hd-spec.
  No contienen código de producción ni instrucciones de implementación.

  La memoria vive aparte: el índice en .hd/memory.md y el histórico del
  trabajo en .hd/memory/<trabajo>.md. Acá van los punteros, no la copia.
-->

# Discovery notes: <trabajo>

- **Humano**: <nombre>
- **Orquestador**: <quién conduce>
- **Fecha de inicio**: <fecha>
- **Estado**: research | preguntas | prototipo | aprobado para el paquete
- **Modo**: directo | cambio chico | mega cambio (cambios: <de → a, motivo>)
- **Slug**: <kebab-case>
- **Memoria**: `.hd/memory/<trabajo>.md` — <N> entradas nuevas; índice `.hd/memory.md` — <n> líneas nuevas o reemplazadas

## Pedido en una frase

<!-- Reformulación del orquestador, confirmada por el humano. -->

## Research automático

- **Agente(s)**: `research-inicial` (<o `research-<área>` si se partió>)
- **Reporte**: `discovery/research-inicial.md`
- **Por qué se partió o no**: <...>
- **Resumen de 5 líneas**: <...>

## Hallazgos verificados a mano

<!-- Solo los que el orquestador abrió y contrastó. Cada uno con su entrada
     en .hd/memory/<trabajo>.md ([hecho] ... — fuente: archivo:línea). -->

1. <hallazgo> — `archivo:línea` — <qué implica para el pedido> — memoria: <entrada>
2. ...

## Lo que el research dijo y el código desmiente

<!-- Contradicciones, supuestos inválidos, huecos. Si no hay: "ninguna". -->

- <...>

## Suite de tests

- **Runner**: existe (<runner>, <comando>) | no existe — la cobertura global no condiciona la cadena
- **Runner decidido** (si no existe): <runner + cobertura> — humano, <fecha> — memoria: [decidido] Suite ...
- **Tests afectados**: <comando> | lo crea hd-suite-test (modo mínimo)
- **CI** (corre la suite completa; en local nunca): existe (<servicio>, <workflow>) | decidida: <servicio> — humano, <fecha> — memoria: [decidido] CI ... | ninguna (riesgo)

## Preguntas y respuestas

<!-- Rondas de hasta 4 preguntas, agrupadas por comportamiento o tema, solo
     sobre lo que es del humano: negocio, comportamiento, bordes, qué pasa si
     no se cumple, alcance, datos, costos. Cada respuesta tiene su entrada
     [decidido] en la memoria. Si dijo "no sé", se aplicó la recomendada y
     pasó a auto-decisión. -->

| Ronda | # | Pregunta (caso concreto) | Respuesta | Memoria |
|---|---|---|---|---|
| 1 | 1 | <si X pasa a mitad de Y, ¿qué hace el sistema?> | <...> | [decidido] ... |

## Auto-decisiones

<!-- Lo que decidió el modelo (nombres, estructura, defaults técnicos,
     librerías del repo). Se muestran en el resumen y entran a la memoria
     como [decidido] — modelo, aprobado con el resumen. -->

| # | Decisión | Por qué | Cómo se revierte | Corregida por el humano |
|---|---|---|---|---|
| 1 | <...> | <...> | <...> | no |

## Requisitos

### Objetivo y porqué

<!-- Qué problema resuelve, qué duele hoy, qué habilita, por qué ahora. -->

### Actores y flujos

- **Usuarios**: <...>
- **Operación**: <...>
- **Aprueba**: <...>
- **Flujo actual**: <paso a paso>
- **Flujo deseado**: <paso a paso>

### Datos

- **Entra/sale/se guarda**: <...>
- **Volúmenes**: <...>
- **Object storage / DB**: <proveedor, nombres, políticas>
- **Producción**: <hay/no hay; respaldo; prueba en seco; ventana>
- **Datos personales / compliance**: <...>

### Éxito y criterios

- [ ] <criterio verificable>

### Alcance

- **Entra**: <...>
- **No entra**: <...>
- **No se puede romper**: <...>

### Restricciones

- **Stack / arquitectura**: <...>
- **Plazos / presupuesto**: <...>
- **Compatibilidad / entornos**: <...>
- **Compliance / seguridad**: <...>

### Casos borde

- <vacío, error, permisos, concurrencia, límites, datos raros, primera vez>

### Prioridades

- **Imprescindible**: <...>
- **Deseable**: <...>

## Comportamientos nuevos en detalle

<!-- Cada comportamiento nuevo o cambiado, como va en el resumen único del
     Paso 5. Lo que no se aprobó acá no entra al spec. -->

| # | Comportamiento | Dispara | Hace | Muestra | Si falla o no se cumple | Qué NO cambia |
|---|---|---|---|---|---|---|
| 1 | <...> | <...> | <...> | <...> | <...> | <...> |

## Modelos por rol

<!-- Claude Code: tabla fija (haiku mecánico, sonnet implementación y tests,
     opus auditoría), no se pregunta. Otro harness: los elige el humano entre
     los disponibles, una vez por proyecto, y van al índice de la memoria. -->

- **Harness**: Claude Code (tabla fija) | <nombre> — modelos disponibles: <...>
- **Mecánico / research**: <modelo> — <tabla | humano, fecha>
- **Prototipo / implementación / tests**: <modelo> — <tabla | humano, fecha>
- **Auditoría (QA, revisores, adversarial)**: <modelo> — <tabla | humano, fecha>
- **Excepciones pedidas por nombre**: <modelo, rol> | ninguna
- **Memoria**: [decidido] Modelos ... | no aplica (Claude Code)

## Prototipo

- **Aplica**: sí | no (<motivo>)
- **Ruta**: `.hd/<trabajo>/prototype/`
- **Equipo** (hasta 5):

| Agente | Pieza / pantalla / estado | Archivos |
|---|---|---|
| `proto-<pieza>` | <...> | <...> |

- **Integración**: <quién escribió el index.html y el CSS base>
- **Cómo abrirlo**: <...>
- **Qué cubre / qué no**: <...>
- **Revisión del orquestador**: <ok | una ronda de ajustes>

## Resumen visual al cierre

- **Decidido**: sí | no — humano, <fecha> | preferencia de proyecto en memoria
- **Memoria**: [decidido] Resumen visual: ...

## Aprobación del humano

- **Fecha**: <fecha>
- **Aprobó**: resumen + auto-decisiones + prototipo (una sola aprobación)
- **Correcciones antes de aprobar**: <qué cambió> | ninguna
- **Observaciones**: <...>
- **Memoria**: `[decidido] aprobado ...`
- **Siguiente**: hd-spec (automático, en esta conversación); al terminar, el humano abre una conversación nueva con hd-implement
