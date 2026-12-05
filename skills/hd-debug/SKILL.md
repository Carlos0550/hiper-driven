---
name: hd-debug
description: Skill transversal del framework Hiper-driven (HD). Usar ante CUALQUIER bug, build o lint roto, o comportamiento inesperado, y de forma OBLIGATORIA para los fixers de hd-implement y hd-review y para pedidos directos de arreglo. La reproducción se convierte en un test: falla antes del fix, pasa después y queda en la suite como regresión, junto con build, lint, estándares y la suite completa limpios. Nunca proponer fixes sin investigar la causa raíz primero; 3 fixes fallidos significan cuestionar la arquitectura, no intentar un cuarto.
---

# HD — Debugging sistemático

## Ley de hierro

```
NINGÚN FIX SIN INVESTIGACIÓN DE CAUSA RAÍZ PRIMERO.
```

Si no completaste la Fase 1, no podés proponer fixes. Arreglar síntomas es fracasar con pasos extra.

## Quién ejecuta los comandos

En HD los **devs** (los que escriben código de producción en una ola) **no ejecutan scripts**: no corren build, lint, tests ni servidores, y no commitean.

- **hd-implement**: el orquestador corre build, lint, estándares y los tests afectados en la rama consolidada. La suite completa nunca corre en local: la corre la CI.
- **hd-review**: el auditor adversarial y el agente de mutaciones producen la reproducción; el orquestador corre el gate después de la corrección.
- **Un fixer** recibe la reproducción ya ejecutada (output, test rojo, request o pasos, y resultado esperado). **Puede correr los tests de los archivos que toca** para confirmar que su fix pone verde lo que estaba rojo; nada más (ni build, ni servidores, ni la suite).
- Ejecutan para probar: los **escritores de tests** (`test-*`, solo sus archivos), los **fixers** (solo los tests de sus archivos), el **auditor adversarial** y el agente de mutaciones de `hd-review`, y el agente de la vía rápida.

## Cuándo se usa

- Cualquier bug, build o lint roto, comportamiento inesperado o problema de performance.
- **Obligatoria** para los fixers de hd-implement (gate de ola) y de hd-review (corrección de revisión), y para el agente de la vía rápida ante un bug: no se arregla lo que no se entendió.
- **Especialmente** cuando hay presión ("es un fix rápido", "ya probé dos cosas"): apurarse acá es la forma más lenta de avanzar.

## Fase 1 — Investigación de causa raíz

1. **Leé el error completo.** Stack trace entero, números de línea, códigos. El error suele contener la solución; saltearlo es elegir adivinar.
2. **Conseguí una reproducción consistente.** Un test rojo, un request o pasos exactos: ¿pasa siempre? La produce quien ejecuta (orquestador, auditor, mutaciones o escritor de tests); el fixer la usa tal cual y puede re-correr ese test. Si no es reproducible: juntá más datos, no supongas.
3. **Revisá cambios recientes.** Diff, commits nuevos, dependencias, config, diferencias de entorno.
4. **Instrumentá los límites entre componentes** (API → servicio → DB, CI → build → deploy): logueá qué entra y qué sale de cada capa, corré UNA vez para juntar evidencia de DÓNDE se rompe, y recién ahí investigá ese componente.
5. **Trazá el dato malo hacia atrás.** ¿De dónde salió ese valor? ¿Quién llamó con eso? Seguí la cadena hasta el origen. **Se arregla en la fuente, no en el síntoma.**

## Fase 2 — Análisis de patrón

- Buscá **código similar que funciona** en el mismo codebase. ¿Qué tiene de distinto lo roto? Lista TODAS las diferencias, por chicas que parezcan.
- Si estás siguiendo un patrón de referencia, **leelo completo, no por encima**. Entender la mitad garantiza bugs.

## Fase 3 — Hipótesis y prueba

- **Una sola hipótesis**, escrita y específica: "creo que la causa es X porque Y".
- Cambio **mínimo** para probarla. Una variable por vez. Si no funcionó: hipótesis NUEVA — no apiles fixes.
- Si no sabés, decilo: "no entiendo X". Investigar o preguntar es más rápido que pretender.

## Fase 4 — Implementación del fix

1. **Test de regresión ANTES del fix, y el mismo test después.** La reproducción se escribe como test (por quien escribe tests en esa fase: `test-*`, `test-review` o el agente de la vía rápida): falla hoy, pasa con el fix y se queda en la suite para que el bug no vuelva. Mismas reglas que `hd-suite-test`: un comportamiento, 5 s de tope, sin red real. Si no podés reproducirlo, o no entendiste la causa (volvé a la Fase 1) o es intermitente y necesitás más instrumentación, no un fix a ciegas.
2. **Un solo cambio** que ataca la causa raíz. Nada de "ya que estoy" ni refactors colados. **Sin comentarios**: el fix no agrega ninguno y borra los del archivo que toca, salvo directivas de herramienta, shebang y licencia.
3. **El fix no está listo hasta que build, lint, estándares y los tests afectados pasan limpios en la rama, y la CI corre la suite completa en verde.** Las corridas locales que cuentan las hace el orquestador **sobre la rama consolidada**, y nunca incluyen la suite completa: esa es la corrida de la CI después del push. En revisión, además, se re-aplican las mutaciones y se re-corren los ataques.
4. Si el fix **no funciona**: STOP y contá. En las fases de HD hay **una corrección y un retoque mecánico** por gate; lo que siga rojo es freno real. Fuera de eso, menos de 3 intentos → volvé a Fase 1 con la información nueva. **3 o más fixes fallidos = problema de arquitectura**: frená, cuestioná los fundamentos y reportalo como freno real. El cuarto fix sin esa conversación está prohibido.

## Red flags — si te escuchás pensando esto, volvé a Fase 1

- "Un fix rápido ahora, investigo después" / "probemos cambiar X a ver"
- "Varios cambios a la vez y vemos qué pasa" / "lo verifico a ojo y listo"
- "Debe ser X, lo arreglo" / "un intento más" (con 2+ fallos ya hechos)
- Cada fix revela un problema nuevo en otro lugar → **eso es arquitectura, no un bug**

## Señales del humano de que lo estás haciendo mal

- "¿Eso no está pasando?" — asumiste sin verificar.
- "Dejá de adivinar" — estás proponiendo fixes sin entender.
- "¿Estamos trabados?" (frustrado) — tu enfoque no está funcionando; cambiá, no insistas.

| Excusa | Realidad |
|--------|----------|
| "Es simple, no necesita proceso" | Los bugs simples también tienen causa raíz. El proceso es rápido en bugs simples. |
| "Es una emergencia, no hay tiempo" | Sistemático es MÁS RÁPIDO que prueba y error a ciegas. |
| "Escribo el test después de confirmar que anda" | El test va antes: si no lo viste fallar, no sabés si reproduce el bug. |
| "Ajusto el test para que pase con el fix" | El esperado sale del plan o del pedido. Si el fix no lo cumple, el fix está mal. |
| "Corro el build yo para asegurarme" | El fixer corre solo los tests de sus archivos. El build, el lint y el gate los corre el orquestador en la rama: esa es la evidencia. |

## Cierre

Documentá en el reporte/ledger: causa raíz encontrada, cómo se probó, y qué monitoreo o validación conviene agregar para que no vuelva. Si la investigación concluye que es ambiental/externo, documentá todo lo investigado — y recordá que el 95% de los "no hay causa raíz" son investigaciones incompletas.
