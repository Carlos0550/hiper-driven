# hd — modelos por rol

Parte interna de `hd`. Leelo cuando hay que preguntar o cambiar los modelos de los subagentes.

No hay tabla fija: **qué modelo y con qué esfuerzo usa cada rol lo decide el humano**, una vez por proyecto, y queda en la memoria como entrada fija. Mientras la memoria lo tenga, no se vuelve a preguntar.

**Cuándo se pregunta**: en la primera ronda de preguntas del primer pedido que va a despachar subagentes, si las fijas no tienen `[decidido] Modelos`. También si aparece una opción nueva que antes no estaba (una skill o un script de otro proveedor), o si el humano pide cambiarlos. Estas preguntas son de configuración del proyecto, como el runner y la CI: **no cuentan para el tope de 10 del pedido**.

**De dónde salen las opciones:**

1. **Los modelos del harness.** En Claude Code ya se conocen: los que acepta la herramienta de subagentes. En otro harness, el orquestador los consulta si puede (su herramienta de catálogo, su configuración o su documentación); si no puede, le pide al humano la lista.
2. **Modelos de otros proveedores que el proyecto ya tiene a mano.** Buscá en `.claude/` del proyecto y del usuario (`agents/`, `skills/`, `commands/`, scripts, `settings*.json`), en `CLAUDE.md` y en `AGENTS.md` cualquier skill, agente o script que permita delegar en otro modelo: Ollama, DeepSeek, MiniMax, OpenRouter, Qwen o lo que sea. Si hay, **entran como opciones**, con una línea de cómo se usan (qué skill o script, quién escribe los archivos). Suelen ser mucho más baratos y el humano puede quererlos para no gastar el límite de uso de Claude, así que se ofrecen siempre, aunque estemos en Claude Code.

**Si el proyecto ya tiene una regla de delegación explícita para las `hd-*`** (que asigna roles a modelos en `CLAUDE.md`, `AGENTS.md`, `.claude/rules/` o una skill de delegación), esa regla ya es la decisión del humano para los roles que cubre: se anota en la memoria desde ahí y solo se pregunta por los roles que no nombra.

**Qué se pregunta**, en una ronda, una pregunta por grupo de roles, cada una con los modelos disponibles como opciones, el esfuerzo (si el modelo lo admite) y tu recomendación con su porqué:

- **Implementación** (`dev-*`, `proto-*`; el código que escribe el orquestador usa el modelo de la sesión);
- **Tests y revisión** (`test-*`, `revisor-*`);
- **Mecánico** (`research-*`).

Para recomendar: lo mecánico, con el más barato que cumpla; en un pedido extenso el modelo más lento marca el ritmo, así que decí también cuál es más rápido; implementación, el de mejor calidad/precio; tests y revisión, **uno distinto del que escribe el código**, si hay uno que rinda: dos modelos distintos no comparten los mismos puntos ciegos; si hay modelos de otro proveedor, decí para qué rol rinden y qué se arriesga.

La respuesta va a la memoria:

```md
- [decidido] Modelos (<harness>): implementación <modelo> (<esfuerzo>) · tests <modelo> (<esfuerzo>) · mecánico <modelo> (<esfuerzo>) — vía <skill o script, si es de otro proveedor> — humano, <fecha> {fija}
```

En cada despacho, el modelo y el esfuerzo van explícitos. Si el rol va a un modelo de otro proveedor, se despacha como diga su skill o script (quién ejecuta, quién escribe los archivos); el brief es el mismo. Si ese modelo no responde o no puede con el brief, se anota y se despacha con el modelo del harness que eligió el humano como alternativa; si no eligió ninguna, se le pregunta.
