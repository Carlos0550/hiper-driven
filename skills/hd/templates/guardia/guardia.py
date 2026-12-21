#!/usr/bin/env python3
"""Guardia de HD: hooks de git que frenan al agente antes de tocar lo que no debe.

Actúan solo con HD_AGENTE=1 en el entorno: el humano, que usa git a mano sin esa variable, no se entera.

  guardia.py instalar          instala o actualiza los hooks de git del repo (pre-push, pre-rebase, reference-transaction)
  guardia.py estado            OK, o FALTA con lo que falta (hooks, HD_AGENTE, versión de git); sale con 1 si falta algo
  guardia.py claude [<dir>]    en Claude Code: HD_AGENTE=1, el hook PreToolUse y el aviso de avance al compactar
                               o retomar, en <dir>/.claude/settings.local.json
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
HOOKS = ("pre-push", "pre-rebase", "reference-transaction")
CON_ENTRADA = {"pre-push", "reference-transaction"}
MARCA = "# hd-guardia: envoltorio"
GIT_MINIMO = (2, 28)


class Falla(Exception):
    pass


def git(*args):
    r = subprocess.run(["git", *args], capture_output=True, text=True)
    if r.returncode:
        raise Falla(f"git {' '.join(args)}: {r.stderr.strip() or 'falló'}")
    return r.stdout.strip()


def version_git():
    m = re.search(r"(\d+)\.(\d+)", git("--version"))
    return (int(m.group(1)), int(m.group(2))) if m else (0, 0)


def carpetas():
    comun = Path(git("rev-parse", "--path-format=absolute", "--git-common-dir"))
    hooks = Path(git("rev-parse", "--path-format=absolute", "--git-path", "hooks"))
    return comun, hooks


def hooks_versionados(hooks):
    """Si core.hooksPath apunta a una carpeta del repo con archivos versionados (husky y similares), no se pisa."""
    try:
        git("config", "--get", "core.hooksPath")
    except Falla:
        return False
    try:
        raiz = Path(git("rev-parse", "--show-toplevel"))
        relativa = hooks.resolve().relative_to(raiz.resolve())
    except (Falla, ValueError):
        return False
    return bool(git("ls-files", "--", str(relativa)))


def envoltorio(hook):
    leer = "entrada=$(cat)\n" if hook in CON_ENTRADA else ""
    pasar = "printf '%s\\n' \"$entrada\" | " if hook in CON_ENTRADA else ""
    return f"""#!/bin/sh
{MARCA} de {hook}. Lo instala guardia.py: no lo edites a mano.
# Con HD_AGENTE=1 corre la guardia; después, siempre, el hook que había antes ({hook}.local).
previo="$(dirname "$0")/{hook}.local"
{leer}if [ "${{HD_AGENTE:-}}" = "1" ]; then
  guardia="$(git rev-parse --git-common-dir)/hd-guardia/{hook}"
  if [ ! -f "$guardia" ]; then
    echo "hd-guardia: falta $guardia. Corré guardia.py instalar." >&2
    exit 1
  fi
  {pasar}sh "$guardia" "$@" || exit 1
fi
if [ -f "$previo" ]; then
  if [ -x "$previo" ]; then {pasar}"$previo" "$@"; else {pasar}sh "$previo" "$@"; fi
  exit $?
fi
exit 0
"""


def cmd_instalar(_):
    if version_git() < GIT_MINIMO:
        raise Falla(f"La guardia necesita git {'.'.join(map(str, GIT_MINIMO))} o más (reference-transaction).")
    comun, hooks = carpetas()
    destino = comun / "hd-guardia"
    destino.mkdir(parents=True, exist_ok=True)
    for hook in HOOKS:
        (destino / hook).write_text((AQUI / hook).read_text(encoding="utf-8").replace("\r\n", "\n"), encoding="utf-8", newline="\n")
    if hooks_versionados(hooks):
        print(f"AVISO: core.hooksPath apunta a {hooks}, que está versionada (husky o similar). Los hooks no se tocaron;")
        print(f"la lógica quedó en {destino}. Sumá la llamada a esos hooks (sección Guardia del README de HD) y corré guardia.py estado.")
        return 2
    hooks.mkdir(parents=True, exist_ok=True)
    for hook in HOOKS:
        actual = hooks / hook
        if actual.is_file() and MARCA not in actual.read_text(encoding="utf-8", errors="replace"):
            previo = hooks / f"{hook}.local"
            if previo.exists():
                raise Falla(f"Ya hay un {hook} y un {hook}.local en {hooks}: resolvelo a mano antes de instalar.")
            actual.rename(previo)
            print(f"{hook}: el hook que había quedó como {hook}.local y se sigue corriendo")
        actual.write_text(envoltorio(hook), encoding="utf-8", newline="\n")
        actual.chmod(0o755)
    print(f"Guardia instalada en {hooks} (lógica en {destino}). Actúa con HD_AGENTE=1.")
    return 0


def faltantes(entorno=None):
    entorno = os.environ if entorno is None else entorno
    falta = []
    if version_git() < GIT_MINIMO:
        falta.append(f"git {'.'.join(map(str, GIT_MINIMO))} o más")
    comun, hooks = carpetas()
    for hook in HOOKS:
        actual = hooks / hook
        texto = actual.read_text(encoding="utf-8", errors="replace") if actual.is_file() else ""
        if "hd-guardia" not in texto:
            falta.append(f"hook {hook} (guardia.py instalar)")
        elif not (comun / "hd-guardia" / hook).is_file():
            falta.append(f"lógica de {hook} en {comun / 'hd-guardia'} (guardia.py instalar)")
    if entorno.get("HD_AGENTE") != "1":
        falta.append("HD_AGENTE=1 en el entorno del agente (en Claude Code: guardia.py claude y reiniciar la sesión)")
    return falta


def falta_aviso_de_avance():
    """En Claude Code, si el proyecto se configuró con una guardia anterior, que no traía el hook SessionStart."""
    if not os.environ.get("CLAUDECODE"):
        return False
    comun, _ = carpetas()
    for raiz in (Path(git("rev-parse", "--show-toplevel")), comun.parent):
        archivo = raiz / ".claude" / "settings.local.json"
        if archivo.is_file() and "avance.py" in archivo.read_text(encoding="utf-8", errors="replace"):
            return False
    return True


def cmd_estado(_):
    falta = faltantes()
    if not falta:
        print("OK: guardia activa")
        if falta_aviso_de_avance():
            print("AVISO: falta el hook que muestra el avance al compactar o retomar. Corré guardia.py claude; vale desde la próxima "
                  "sesión y no frena el pedido.")
        return 0
    for f in falta:
        print(f"FALTA: {f}")
    return 1


def cmd_claude(a):
    proyecto = Path(a.dir or git("rev-parse", "--show-toplevel")).resolve()
    archivo = proyecto / ".claude" / "settings.local.json"
    datos = json.loads(archivo.read_text(encoding="utf-8")) if archivo.is_file() else {}
    datos.setdefault("env", {})["HD_AGENTE"] = "1"
    for evento, matcher, script, resto in (("PreToolUse", "Bash|PowerShell", AQUI / "claude-pretooluse.py", ""),
                                           ("SessionStart", "compact|resume", AQUI.parent / "avance.py", " hook")):
        comando = f'"{Path(sys.executable).as_posix()}" "{script.as_posix()}"{resto}'
        previos = datos.setdefault("hooks", {}).setdefault(evento, [])
        previos[:] = [g for g in previos if not any(script.name in h.get("command", "") for h in g.get("hooks", []))]
        previos.append({"matcher": matcher, "hooks": [{"type": "command", "command": comando}]})
    archivo.parent.mkdir(parents=True, exist_ok=True)
    archivo.write_text(json.dumps(datos, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Listo: {archivo}. Reiniciá la sesión de Claude Code para que tome HD_AGENTE=1 y los hooks.")
    try:
        git("-C", str(proyecto), "check-ignore", "-q", str(archivo))
    except Falla:
        print("OJO: .claude/settings.local.json no está ignorado por git; no lo commitees.")
    return 0


def main():
    import argparse
    for flujo in (sys.stdout, sys.stderr):
        flujo.reconfigure(encoding="utf-8", errors="replace")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="comando", required=True)
    s.add_parser("instalar").set_defaults(f=cmd_instalar)
    s.add_parser("estado").set_defaults(f=cmd_estado)
    q = s.add_parser("claude")
    q.add_argument("dir", nargs="?")
    q.set_defaults(f=cmd_claude)
    a = p.parse_args()
    try:
        sys.exit(a.f(a))
    except Falla as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
