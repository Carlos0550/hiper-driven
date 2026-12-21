#!/usr/bin/env python3
"""Hook PreToolUse de Claude Code para HD: bloquea los comandos que los hooks de git no ven.

Lee el JSON de la herramienta por la entrada estándar. Si el comando está prohibido, sale con 2 y el motivo
en stderr (Claude Code se lo muestra al agente). Lo registra guardia.py claude.
"""
import json
import re
import shlex
import sys

PROTEGIDAS = {"main", "master", "prod", "production", "produccion"}
SEPARADORES = re.compile(r"&&|\|\||[;|&\n]|\$\(|`")


def partes(comando):
    for trozo in SEPARADORES.split(comando):
        try:
            palabras = shlex.split(trozo, posix=True)
        except ValueError:
            palabras = trozo.split()
        if palabras:
            yield palabras


def subcomando(palabras, programa):
    """Para 'git -C x add -A' devuelve ('add', ['-A']); None si no es ese programa."""
    while palabras and re.fullmatch(r"\w+=.*", palabras[0]):
        palabras = palabras[1:]
    if not palabras or palabras[0].replace("\\", "/").split("/")[-1].removesuffix(".exe") != programa:
        return None
    resto, i = palabras[1:], 0
    while i < len(resto) and resto[i].startswith("-"):
        i += 2 if resto[i] in ("-C", "-c", "--git-dir", "--work-tree") else 1
    if i >= len(resto):
        return None
    return resto[i], resto[i + 1:], resto[:i]


def motivo_git(palabras):
    r = subcomando(palabras, "git")
    if not r:
        return None
    sub, args, globales = r
    if any("hookspath" in g.lower() for g in globales + args):
        return "no se cambia core.hooksPath: saltea la guardia"
    if "--no-verify" in args:
        return "--no-verify saltea los hooks"
    if sub == "add" and any(a in ("-A", "--all", ".", ":/", "-u", "--update") or re.fullmatch(r"-[a-zA-Z]*A[a-zA-Z]*", a) for a in args):
        return "git add -A / . / -u: stageá solo las rutas del cambio, una por una"
    if sub == "commit":
        if "--amend" in args:
            return "git commit --amend: hacé un commit nuevo"
        if any(re.fullmatch(r"-[a-zA-Z]*n[a-zA-Z]*", a) for a in args if not a.startswith("--")):
            return "git commit -n saltea los hooks"
    if sub == "rebase":
        return "git rebase: HD no reescribe la historia, usá git merge"
    if sub == "reset" and "--hard" in args:
        return "git reset --hard borra trabajo: revertí archivo por archivo con git restore -- <archivo>"
    if sub in ("checkout", "restore") and "." in args:
        return f"git {sub} . descarta todo el árbol: revertí archivo por archivo"
    if sub == "clean":
        return "git clean borra archivos sin versionar"
    if sub == "push":
        if any(a in ("-f", "--force", "--force-if-includes") or a.startswith("--force-with-lease") or a.startswith("+") for a in args):
            return "push forzado: traé la rama remota con git merge y pusheá normal"
        destinos = {a.split(":")[-1].removeprefix("refs/heads/").lower() for a in args if not a.startswith("-")}
        if destinos & PROTEGIDAS:
            return "push a una rama protegida: solo por PR, con la autorización del humano (pr.sh produccion)"
    if sub == "config" and any("hookspath" in a.lower() for a in args):
        return "no se cambia core.hooksPath"
    return None


def motivo_gh(palabras):
    r = subcomando(palabras, "gh")
    if not r or r[0] != "pr" or not r[1]:
        return None
    accion = r[1][0]
    if accion == "merge":
        return "gh pr merge directo: el merge lo hace pr.sh cerrar (o pr.sh produccion, con la autorización del humano)"
    if accion == "create":
        return "gh pr create directo: abrí el PR con pr.sh abrir, que controla la base y el riesgo"
    return None


def motivo(comando):
    if re.search(r"(^|[\s;&|])(unset\s+HD_AGENTE\b|env\s+-u\s*HD_AGENTE\b)|\bHD_AGENTE=(?!1\b)", comando):
        return "no se toca HD_AGENTE: es lo que activa la guardia"
    toca_hooks = re.search(r"hd-guardia|\.git[/\\]hooks|reference-transaction|pre-push|pre-rebase", comando)
    escribe = re.search(r"(^|[\s;&|(])(rm|mv|cp|chmod|ln|tee|truncate|del|Remove-Item|Move-Item|Set-Content|Out-File)\b|sed\s+-i|>", comando)
    if toca_hooks and escribe:
        return "no se tocan los hooks ni la guardia de HD"
    for palabras in partes(comando):
        m = motivo_git(palabras) or motivo_gh(palabras)
        if m:
            return m
    return None


def main():
    try:
        datos = json.load(sys.stdin)
    except ValueError:
        return 0
    comando = (datos.get("tool_input") or {}).get("command") or ""
    m = motivo(comando)
    if m:
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
        print(f"hd-guardia: bloqueado — {m}.", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
