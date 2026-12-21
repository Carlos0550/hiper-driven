# hd — frontend: prototipo y capturas

Parte interna de `hd`. Leelo si el humano pidió un prototipo (Paso 2) o si el diff cambia algo visible (Paso 5).

## Prototipo (solo si el humano lo pidió)

Un `proto-<slug>` arma un prototipo **estático** en `<trabajo>/prototipo/`: `index.html`, estilos y JS si hace falta, sin build ni dependencias, que se abre con doble clic. Refleja la vista nueva o el cambio, los estados (vacío, carga, error, éxito), las validaciones y los casos borde que el humano decidió, con datos mock realistas y el lenguaje visual del producto. No toca el producto y no se copia al código final.

Lo abrís, lo revisás contra las respuestas del humano (**una ronda de corrección** como mucho) y se lo mostrás: cómo abrirlo y qué mirar. **No se implementa hasta que lo apruebe.** Lo que corrija entra a la memoria y al brief. Aprobado, es el contrato visual del código y de los tests.

## Capturas (si cambió el frontend)

Si el diff cambia algo visible, **sacá capturas siempre que se pueda**, para que el humano vea cómo quedó:

1. Armá la lista de vistas que tocó el cambio: ruta, nombre y, si hace falta, los pasos para llegar (clicks y campos).
2. Levantá el frontend en segundo plano, y lo que necesite para mostrar esas vistas, sobre datos locales de prueba (con un usuario de prueba si piden sesión). Nunca contra producción.
3. Instalá la herramienta **fuera del repo**, en `.git/hd-visual/` del checkout principal (en un worktree `.git` es un archivo: usá la ruta completa): `npm init -y`, `npm i playwright`, `npx playwright install chromium` (si el navegador ya está, se reusa), y copiá ahí `templates/inspeccion-visual.mjs`.
4. Escribí el `visual.json` en `.git/hd-visual/`: `baseUrl`, `salida` (`<trabajo>`, con la ruta completa: las imágenes quedan en su `capturas/`), `vistas` (`nombre`, `ruta`, `pasos` opcionales: `click`, `fill` + `valor`, `select` + `valor`, `press`, `esperar`) y, si hace falta sesión, `login` (`url` y `pasos`) o `storageState`. Anchos por defecto: escritorio (1920×1080), notebook (1366×768) y móvil (390×844).
5. Desde la raíz del repo, corré `node .git/hd-visual/inspeccion-visual.mjs .git/hd-visual/visual.json` una vez: saca una captura por vista y por ancho, y anota los hallazgos mecánicos (vista que no abre, links sin destino, scroll horizontal, elementos pegados al borde, imágenes rotas, errores de consola) en `visual-script.jsonl`. Devuelve una línea.
6. **Las capturas son para el humano.** No las abras todas: mirá solo las de las vistas donde el script marcó algo. Una vista que no abre o un error de consola vuelve a quien escribió el código, en una ronda; el resto va a la entrega.
7. Bajá lo que levantaste.

**Si no se puede** (no hay Node ni navegador, la vista necesita servicios o secretos que no hay en local, el proyecto no levanta): `Capturas: no se pudo — <motivo>` en el registro y en la entrega, y se sigue. No es un freno.

