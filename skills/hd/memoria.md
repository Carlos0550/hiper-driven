# hd — memoria

Parte interna de `hd`. Leelo al empezar el primer pedido de la conversación.

La escribe **solo el orquestador**, el mismo turno en que pasa cada cosa. Los subagentes no la leen: su brief trae copiadas las líneas que les aplican.

`python <hd>/templates/hdm.py estado` dice en qué está:

- **Muestra la memoria** (`.hd/memoria.jsonl` y `.hd/documentos.jsonl`): vale la tabla de abajo; no uses los `.md` de `.hd/` aunque haya.
- **`MIGRAR`**: memoria vieja en SQLite. Proponé pasarla con `hdm.py migrar`, en su rama (`chore/hd-memoria-jsonl`), y corrélo con el OK del humano. Con pedidos sin mergear se niega. Hasta entonces, no anotes.
- **`SIN_BASE`**: seguí con `.md` como dice `memoria-md.md`. **No crees la memoria**: recomendale al humano `/hd-init-memory` al empezar y en la entrega, en una línea con el motivo. Si no la quiere, anotalo y no insistas.
- **Falla** (sin Python, JSONL dañado): decíselo. No sigas en `.md` si la memoria existe.

Al empezar, `contexto` (fijas y pedidos sin cerrar). En el Paso 2, `buscar "<palabras>"` por cada área o regla y `ver <id>` (`--archivo` busca en lo viejo). Cada respuesta, decisión, hecho o cambio, el mismo turno: `anotar` (varias líneas por la entrada estándar o `--desde <archivo>`). Lo que dejó de valer: `{reemplaza: <id>}`, `reemplazar` o `retirar`. El registro: `guardar pedidos/<YYYY-MM-DD-HHmm>-<slug> --estado en-curso|listo|no-listo`; `pedidos` y `leer <ruta>` para verlos. El resto, `hdm.py -h`.

```md
- [pedido] <slug>: <lo que pidió> — por qué: <motivo>
- [decidido] <pregunta en corto> → <respuesta> — humano
- [decidido] <algo asumido> → <qué y por qué> — orquestador, sin confirmar
- [regla] <regla de negocio o de trabajo confirmada> — humano {fija}
- [hecho] <algo verificado en el código> — fuente: <archivo:línea>
- [cambio] <slug>: <qué se hizo y por qué> — commit <sha>
- [corrección] <qué cambia> {reemplaza: <id>}
```

- **`{fija}`**: solo lo que vale para **cualquier** pedido (modelos, runner, CI, reglas generales, preferencias). Tope de 8 KB.
- **Si `anotar` muestra una parecida** que la nueva deja sin efecto, reemplazala. Dos que se contradicen se resuelven con el código o el humano. Si una entrada contradice al código, gana el código.
- **Sin resultados** no es que no esté: probá otras palabras y cargá el sinónimo (`sinonimos refund reembolso`).
- **Cada pedido anota en la memoria de su árbol**: viaja en su rama y git junta las dos ramas sin conflicto (`merge=union`). Si una decisión afecta a dos pedidos en curso, anotala en uno y pasala al brief de los dos. Si la memoria no está en git, `HDM_DB=<carpeta .hd>` del checkout principal (y `respaldar` en la entrega).
- **Dar de baja no borra**: agrega una línea y la entrada deja de aparecer. `compactar` las saca del archivo, solo en la rama base y sin pedidos abiertos (cuando `revisar` lo sugiere).
- **Nunca** claves, tokens ni datos de clientes.
