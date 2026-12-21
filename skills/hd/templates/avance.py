#!/usr/bin/env python3
"""Avance de los pedidos en curso: en qué paso está cada uno, qué agentes corren y qué sigue.

Es para retomar después de una compactación, un reinicio o un cambio de sesión. Vive en .git/hd-avance/,
fuera de las ramas: no ensucia el árbol y lo ven todos los worktrees.

  avance.py poner <slug> --paso "<n nombre>" --sigue "<lo próximo>" [--agentes "<nombre (id), ...>" | --agentes -]
                         [--rama r] [--arbol ruta] [--registro ruta] [--trabajo ruta] [--commit sha] [--nota "<...>"]
                         actualiza solo lo que se pasa; lo demás queda como estaba
  avance.py ver [<slug>]   dónde está cada pedido y cuánto llevó cada paso
  avance.py cerrar <slug>  lo borra (con el PR mergeado o el pedido abandonado)
  avance.py hook           para el hook SessionStart de Claude Code (lo instala guardia.py claude)
"""
import argparse
import datetime
import json
import os
import re
import subprocess
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / "SKILL.md"
CAMPOS = ("rama", "arbol", "registro", "trabajo", "commit", "agentes", "sigue", "nota")
NOMBRES = {"arbol": "árbol", "agentes": "agentes corriendo"}


class Falla(Exception):
    pass


def ahora():
    return datetime.datetime.now().replace(microsecond=0)


def carpeta(desde=None):
    r = subprocess.run(["git", "rev-parse", "--path-format=absolute", "--git-common-dir"], cwd=desde or None,
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        raise Falla("Esta carpeta no es un repo de git")
    return Path(r.stdout.strip()) / "hd-avance"


def archivo(slug, base):
    if not re.fullmatch(r"[\w][\w.-]*", slug):
        raise Falla(f"Slug inválido: {slug}")
    return base / f"{slug}.json"


def leer(base):
    pedidos = {}
    for ruta in sorted(base.glob("*.json")) if base.is_dir() else []:
        try:
            pedidos[ruta.stem] = json.loads(ruta.read_text(encoding="utf-8"))
        except ValueError:
            pedidos[ruta.stem] = {"sigue": f"archivo dañado: {ruta}", "pasos": []}
    return pedidos


def duracion(segundos):
    minutos = round(segundos / 60)
    return f"{minutos // 60} h {minutos % 60} min" if minutos >= 60 else f"{minutos} min"


def mostrar(slug, p):
    pasos = p.get("pasos", [])
    print(f"{slug} — paso {pasos[-1]['paso'] if pasos else '?'} (última novedad {p.get('actualizado', '?')})")
    for campo in CAMPOS:
        if p.get(campo):
            print(f"  {NOMBRES.get(campo, campo)}: {p[campo]}")
    tiempos = []
    for n, paso in enumerate(pasos):
        fin = datetime.datetime.fromisoformat(pasos[n + 1]["desde"]) if n + 1 < len(pasos) else ahora()
        tiempos.append(f"{paso['paso']} {duracion((fin - datetime.datetime.fromisoformat(paso['desde'])).total_seconds())}")
    if tiempos:
        print("  tiempos: " + " · ".join(tiempos))


def cmd_poner(a):
    base = carpeta()
    ruta = archivo(a.slug, base)
    p = leer(base).get(a.slug, {})
    pasos = p.setdefault("pasos", [])
    if not a.paso and not pasos:
        raise Falla("El primer `poner` de un pedido lleva --paso")
    if a.paso and (not pasos or pasos[-1]["paso"] != a.paso):
        pasos.append({"paso": a.paso, "desde": ahora().isoformat()})
    for campo in CAMPOS:
        valor = getattr(a, campo)
        if valor is not None:
            p[campo] = "" if valor == "-" else valor
    p["actualizado"] = ahora().isoformat(sep=" ")
    base.mkdir(parents=True, exist_ok=True)
    temporal = ruta.with_suffix(".tmp")
    temporal.write_text(json.dumps(p, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    os.replace(temporal, ruta)
    print(f"{a.slug}: paso {pasos[-1]['paso']}")


def cmd_ver(a):
    pedidos = leer(carpeta())
    if a.slug and a.slug not in pedidos:
        raise Falla(f"No hay avance de {a.slug}")
    if not pedidos:
        print("Sin pedidos en curso")
    for slug, p in pedidos.items():
        if a.slug in (None, slug):
            mostrar(slug, p)


def cmd_cerrar(a):
    ruta = archivo(a.slug, carpeta())
    if not ruta.is_file():
        raise Falla(f"No hay avance de {a.slug}")
    ruta.unlink()
    print(f"{a.slug}: avance cerrado")


def cmd_hook(_):
    """Nunca falla: un error acá no puede trabar el arranque de una sesión."""
    try:
        entrada = json.loads(sys.stdin.read() or "{}")
        pedidos = leer(carpeta(entrada.get("cwd")))
        if not pedidos:
            return
        motivo = "se compactó" if entrada.get("source") == "compact" else "se retomó"
        print(f"HD: la conversación {motivo} y hay pedidos en curso en este repo. Si sos un subagente (tu pedido empieza con "
              "«Sos ...»), o esta conversación no llevaba ninguno, ignorá este aviso. Si llevabas alguno, antes de seguir:")
        print(f"1. Releé entero {SKILL}: tras compactar puede quedar cortado.")
        print("2. Leé el registro y los briefs del pedido, y mirá `git status` y `git log` de su árbol: valen más que el resumen.")
        print("3. Fijate si los agentes que figuran corriendo siguen vivos o ya terminaron, antes de lanzarlos de nuevo.")
        for slug, p in pedidos.items():
            mostrar(slug, p)
    except Exception as e:
        print(f"avance.py hook: {e}", file=sys.stderr)


def main():
    for flujo in (sys.stdin, sys.stdout, sys.stderr):
        if hasattr(flujo, "reconfigure"):
            flujo.reconfigure(encoding="utf-8", errors="replace")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="comando", required=True)
    q = s.add_parser("poner")
    q.add_argument("slug")
    q.add_argument("--paso")
    for campo in CAMPOS:
        q.add_argument(f"--{campo}")
    q.set_defaults(f=cmd_poner)
    q = s.add_parser("ver")
    q.add_argument("slug", nargs="?")
    q.set_defaults(f=cmd_ver)
    q = s.add_parser("cerrar")
    q.add_argument("slug")
    q.set_defaults(f=cmd_cerrar)
    s.add_parser("hook").set_defaults(f=cmd_hook)
    a = p.parse_args()
    try:
        a.f(a)
    except Falla as e:
        print(e, file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
