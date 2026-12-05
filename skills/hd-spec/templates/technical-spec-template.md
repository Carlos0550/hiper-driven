<!--
  Template de technical spec — Framework Hiper-driven (HD)
  Lo escribe el orquestador para la implementación.
  Es la entrada de la fase 3, que trabaja desde el paquete y no desde el
  chat de discovery ni el de hd-spec (el chat se compacta).
  REGLA DURA: sin lógica ni implementaciones. Contratos (firmas, tipos,
  constantes, formatos): sí. Código: nunca.
  Sin planes ni olas: los escribe hd-implement. Acá van piezas y dependencias.
  TESTS: cada ola termina con tests; cobertura >= 90% de líneas y ramas
  sobre lo que toca, y ningún test por encima de 5 s.
-->

# Technical spec: <nombre-del-trabajo>

- **Para**: la implementación (orquestador y teams de subagentes)
- **De**: el orquestador
- **Paquete**: .hd/<trabajo>/
- **Spec**: .hd/<trabajo>/spec.md
- **Planes y olas**: los escribe hd-implement (plans/, waves.md)
- **Estado**: .hd/<trabajo>/estado.md (leer primero)
- **Prototipo**: .hd/<trabajo>/prototype/ | no aplica
- **Memoria**: .hd/memory.md (índice) + .hd/memory/<trabajo>.md (histórico; se busca con grep)
- **Modo**: directo | cambio chico | mega cambio
- **Fecha**: <fecha>

## Misión

<!-- Dos o tres frases: qué tiene que lograr este trabajo y por qué.
     La implementación tiene que poder repetirlo sin leer el resto. -->

## Mapa del paquete

<!-- Qué es cada archivo y en qué orden leerlo. -->

| Archivo | Qué contiene | Cuándo leerlo |
|---|---|---|
| technical_spec.md | este brief | primero |
| spec.md | contrato con el humano | segundo |
| prototype/ | referencia visual | si hay UI |
| discovery/ | notas y research | para dudas de contexto |
| estado.md | fase, comandos, modelos, rulings vigentes | antes que nada |
| .hd/memory.md | índice de hechos y decisiones vigentes (el histórico, con grep) | antes de preguntar cualquier cosa |

## Contexto y arquitectura

<!-- El mapa de impacto verificado. Rutas, no relatos.
     - Entry points y flujo actual.
     - Contratos, interfaces, eventos, permisos.
     - Consumidores y qué se rompe si cambia.
     - Modelo de datos, migraciones, volúmenes.
     - Convenciones y comandos de verificación.
     - Deuda, riesgos y trampas. -->

## Qué hay que construir

<!-- Por área o por pieza, en prosa. Qué comportamiento nuevo existe,
     qué se modifica, qué se elimina. Sin lógica. -->

## Contratos (Ola 0)

<!-- Solo si hay contratos nuevos que otras olas consumen.
     Firmas exactas, nombres de tipos, constantes, valores literales y
     formatos. Nada de implementación.
     Si no hay, "No aplica". -->

## Piezas y dependencias

<!-- Hechos, no un reparto: qué piezas hay, qué archivos tocan
     probablemente y de qué dependen. hd-implement las convierte en planes,
     olas y teams con el código verificado delante. -->

| Pieza | Archivos probables | Depende de | Toca datos | Comportamientos que cubre |
|---|---|---|---|---|
| <...> | <...> | — | no | <#1, #2 del spec> |

## Resultado esperado

<!-- Qué va a poder hacer el humano, qué cambia en el sistema y qué NO
     cambia. En lenguaje verificable. -->

## Prototipo

<!-- Ruta, cómo abrirlo, qué cubre (flujos, estados, validaciones) y qué
     queda afuera. Si no hay UI: "No aplica (<motivo>)". -->

## Verificación y tests

- **Build**: <comando> | no aplica
- **Lint**: <comando> | no aplica
- **Estándares**: <comando> | no aplica
- **Test** (suite completa, solo CI): <comando> | lo crea hd-suite-test (modo mínimo)
- **Tests afectados**: <comando> | lo crea hd-suite-test (modo mínimo) — lo único que corre en local
- **Cobertura**: <comando> | lo crea hd-suite-test (modo mínimo)
- **Suite**: existe — <runner> | hd-suite-test en modo mínimo antes de la ola 1 — runner <X> (decidido en discovery | ruling)
- **CI** (suite completa, nunca en local): <servicio> — <workflow> — se dispara con los push a hd/**, hd-fast/** y hd-backup/** | la monta hd-suite-test en modo mínimo (<servicio>) | ninguna (riesgo)
- **Cobertura mínima**: 90% de líneas y ramas sobre lo que toca cada ola, medida con los tests afectados
- **Tiempo por test**: objetivo 3 s, tope 5 s
- **Comportamiento existente a proteger**: <reglas que la suite tiene que seguir cubriendo>
- **Baseline**: pendiente (lo corre hd-implement antes de la ola 1)
- **Proyecto en local** (por si la fase 4 lanza al auditor adversarial): <comando de arranque, puerto, base local, seeds, cómo crear usuarios>
- **Superficie nueva**: <endpoints, formularios, uploads, permisos, parsers que el trabajo crea o cambia> | ninguna
- **Vistas que cambian** (inspección visual de la fase 4): <ruta — nombre — cómo se llega si es un paso de un flujo — si pide sesión> | ninguna

## Restricciones y convenciones

<!-- Stack, capas, nombres, estructura, manejo de errores, logging,
     seguridad, performance, compatibilidad, accesibilidad, i18n.
     Sin comentarios en el código: la nota va al ledger, al plan o al
     reporte. Excepción: directivas de herramienta, shebang y licencia. -->

## Trampas conocidas

<!-- Lo que el research encontró y puede morder: acoplamientos, deuda,
     comportamientos raros, dependencias frágiles. -->

## Fuera de alcance

<!-- Explícito, para que la implementación no lo absorba. -->

## Definición de terminado

- Build + lint + estándares limpios en la rama, con evidencia fresca del orquestador.
- Cada ola consolidada en un commit (código y tests) con gate verde: tests afectados, cobertura >= 90% de lo tocado y ningún test por encima de 5 s.
- Suite completa verde en la CI sobre el commit revisado (nunca corrida en local).
- Revisión de código y de tests sin hallazgos alta ni media abiertos (las bajas, registradas).
- Mutaciones de control muertas: si se rompe una regla, algún test se pone rojo.
- Si hay superficie nueva: auditoría adversarial resistida (o lo que rompió, corregido con su test de regresión).
- Si cambian vistas: inspección visual sin hallazgos abiertos en escritorio, notebook y móvil (sin elementos pegados al borde, sin scroll horizontal, sin links ni botones sin destino, alineado con el prototipo).

## Preguntas abiertas

<!-- No debería haber. Se resuelven con la memoria, con el código o con
     un ruling en el ledger. Solo un cambio de alcance vuelve al humano. -->

## Riesgos y mitigaciones

<!-- Los del spec, con el detalle técnico que la implementación necesita. -->
