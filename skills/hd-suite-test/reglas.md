# hd-suite-test — reglas de los tests

Las leen los escritores y el agente de control del modo completo.

## Qué se prueba

1. **Cada regla, su test.** Cada `if`, `case`, guard, early return, `catch` o helper que decide algo tiene un test que pasa por ahí **y verifica el resultado**. No se prueban el framework, las librerías ni el código que solo pasa datos.
2. **El esperado sale de la fuente que dice el mapa**, no de ejecutar el código y copiar lo que devuelve.
3. **Si la única fuente es el código** (`solo código` en el mapa), el test fija el comportamiento actual para que nadie lo cambie sin darse cuenta. Se lista en el reporte como **caracterización**: no prueba que la regla esté bien.
4. **Un test no aprueba un bug.** Si una fuente dice una cosa y el código hace otra, el esperado es el de la fuente y el test queda como fallo esperado, con un hallazgo en el reporte: `xfail(strict=True)`, `test.fails` (Vitest), `test.failing` (Jest). Si el runner no tiene fallo esperado (Go), se saltea con el motivo. Si parece un bug pero no hay fuente, no inventes el esperado: solo va el hallazgo.

## Cómo se prueba

5. **Un test, un comportamiento.** Varios casos de la misma regla van parametrizados (`pytest.mark.parametrize`, `test.each`, tablas en Go), no en un loop: cada caso tiene su nombre, su tiempo y su fallo.
6. **Ningún test pasa de 5 s; el objetivo es 3.** Si uno no baja, se parte o se mockea lo lento. No se sube el timeout.
7. **Asserts que muerden**: valor devuelto, estado guardado, error con su tipo, llamada al borde con sus argumentos. Prohibidos los tests sin assert, `expect(true)`, el snapshot como único assert, el assert sobre lo que devuelve un mock que configuró el propio test y el `try/catch` que se traga el fallo.
8. **Se prueba desde afuera**: por la interfaz que usa el resto del código, no por sus funciones privadas ni por el orden de sus llamadas internas. Un refactor que no cambia el comportamiento no tiene que romper tests.
9. **Se mockea el borde** (HTTP, SDK, cola, reloj), nunca la unidad que se prueba.
10. **Deterministas y aislados**: sin red real, sin `sleep`, sin reloj real, con semillas fijas, sin orden entre tests ni estado compartido. Base de prueba local, en memoria o con la transacción revertida. Nunca datos ni servicios de producción.
11. **El nombre dice la regla**, no un comentario: `rechaza_el_pedido_si_la_reserva_vencio`, no `test_case_3`. Un comentario solo si explica un *por qué* que el nombre no puede (un caso raro del proveedor, un bug viejo). Los que ya existen no se tocan.
12. **Flujos en el navegador**: pocos y solo los críticos, con el estado sembrado por API y la sesión reusada.

## Qué no se toca

13. **El código de producción.** Si algo no se puede probar sin cambiarlo, es un hallazgo.
14. **La medición.** Solo quedan fuera de la cobertura el código generado, las migraciones, los vendors, la configuración y el arranque, cada uno con su motivo. Nunca lógica de negocio.
