# hd-spec — referencia

No hace falta leer este archivo para correr la skill. Sirve cuando dudás si un atajo está permitido.

## Racionalizaciones comunes (y su realidad)

| Excusa | Realidad |
|---|---|
| "Es chico, salteamos el technical spec" | La fase 3 arranca sin tu chat. Sin technical spec, adivina. |
| "Ya que estoy, escribo los planes" | Los planes son de `hd-implement`, que los escribe con el código verificado delante. |
| "La implementación la sigo yo en esta conversación, así no se pierde nada" | La implementación arranca en una conversación nueva: con todo el chat de discovery y spec cargado, cada turno de las olas cuesta el doble. Lo que no está escrito en el paquete se pierde, y por eso se escribe. |
| "Cargo hd-implement acá mismo, es más cómodo" | El traspaso a una conversación nueva es a propósito: es lo que más baja el costo de las olas. |
| "Lanzo un QA del paquete acá, por las dudas" | Hay un solo QA independiente, en `hd-implement`, que audita el paquete junto con los planes. Acá alcanza el chequeo propio del Paso 7. |
| "Pongo el código en el spec así no se equivocan" | Firmas exactas sí; lógica nunca. |
| "Los tests los define la implementación" | El runner, la cobertura y el tope de tiempo son contrato: los fija el paquete. |
| "El repo no tiene tests, lo dejo para después" | Se anota que `hd-suite-test` monta la infraestructura (modo mínimo) antes de la ola 1, con el runner decidido. Los tests los escribe cada ola. |
| "El alcance se achicó pero dejo el modo mega por las dudas" | El modo sigue al alcance. Si se achicó, baja, con ruling. |
| "Me falta un dato, le pregunto al humano" | Se resuelve con la memoria, el código o un ruling. Solo un cambio de alcance lo despierta. |
| "Commiteo el paquete acá, total ya está aprobado" | Commitearlo acá lo deja en la rama del humano (`dev`, `testing`). El paquete es el primer commit de la rama de trabajo, y esa rama la crea `hd-implement`. |
