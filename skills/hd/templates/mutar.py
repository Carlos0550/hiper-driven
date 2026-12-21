#!/usr/bin/env python3
"""Mutaciones de control: rompe el código a propósito, de a una, y mira si algún test se entera.

  mutar.py [--desde archivo] [--tope segundos] -- <comando de los tests afectados>

Se corre desde la raíz del árbol del pedido, con el cambio ya commiteado. Las mutaciones van por la
entrada estándar o en un archivo, una por línea:

  {"regla": "sin stock no se vende", "archivo": "src/venta.py", "antes": "stock > 0", "despues": "stock >= 0"}

`antes` tiene que aparecer una sola vez en el archivo. Cada mutación queda como:
  muere      algún test falló (o los tests se pasaron del tope de tiempo)
  sobrevive  los tests siguieron en verde: nadie protege esa regla
  invalida   no se pudo aplicar

`salida` trae el final de lo que imprimieron los tests: si murió por un error de sintaxis o de compilación
y no por un assert, no cuenta. Sale con 0 si murieron todas, 1 si alguna no, 2 si no se pudo empezar.
"""
import argparse
import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

RENGLONES = 4


class Falla(Exception):
    pass


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True, encoding="utf-8", errors="replace")


def leer(texto):
    mutaciones = []
    for n, renglon in enumerate(texto.splitlines(), 1):
        if not renglon.strip():
            continue
        try:
            m = json.loads(renglon)
        except ValueError as e:
            raise Falla(f"Línea {n}: no es JSON ({e})")
        faltan = [k for k in ("regla", "archivo", "antes", "despues") if not isinstance(m, dict) or not isinstance(m.get(k), str)]
        if faltan:
            raise Falla(f"Línea {n}: falta {', '.join(faltan)}")
        mutaciones.append(m)
    if not mutaciones:
        raise Falla("No hay mutaciones")
    return mutaciones


def exigir_limpios(archivos):
    raiz = Path.cwd().resolve()
    for archivo in archivos:
        ruta = Path(archivo).resolve()
        if raiz not in ruta.parents:
            raise Falla(f"{archivo}: está fuera de este árbol")
        if git("ls-files", "--error-unmatch", "--", archivo).returncode:
            raise Falla(f"{archivo}: no está en git")
        if git("diff", "--quiet", "HEAD", "--", archivo).returncode:
            raise Falla(f"{archivo}: tiene cambios sin commitear. Commiteá el cambio antes; si es una mutación que quedó de una "
                        f"corrida cortada, git restore -- {archivo}")


def matar(proceso):
    if os.name == "nt":
        subprocess.run(["taskkill", "/T", "/F", "/PID", str(proceso.pid)], capture_output=True)
    else:
        try:
            os.killpg(proceso.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    proceso.wait()


def correr(comando, tope):
    """(código o None si se pasó del tope, final de la salida)."""
    entorno = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    aparte = {} if os.name == "nt" else {"start_new_session": True}
    with tempfile.TemporaryFile() as salida:
        proceso = subprocess.Popen(comando, stdin=subprocess.DEVNULL, stdout=salida, stderr=subprocess.STDOUT, env=entorno, **aparte)
        try:
            codigo = proceso.wait(timeout=tope)
        except subprocess.TimeoutExpired:
            matar(proceso)
            codigo = None
        except BaseException:
            matar(proceso)
            raise
        salida.seek(0)
        renglones = [r.strip() for r in salida.read().decode("utf-8", "replace").splitlines() if r.strip()]
    return codigo, renglones[-RENGLONES:]


class Archivo:
    """Escribe la mutación y devuelve los bytes originales.

    Cada escritura deja una fecha más nueva que la anterior, en segundos enteros: las cachés que comparan
    la fecha (los .pyc, cargo, make) si no, correrían el código de la vuelta anterior.
    """

    def __init__(self, ruta):
        self.ruta = Path(ruta)
        self.original = self.ruta.read_bytes()
        self.fecha = int(self.ruta.stat().st_mtime)

    def escribir(self, contenido):
        self.ruta.write_bytes(contenido)
        self.fecha = max(int(time.time()), self.fecha + 1)
        os.utime(self.ruta, (self.fecha, self.fecha))

    def mutado(self, antes, despues):
        if b"\r\n" in self.original:
            antes, despues = (t.replace("\r\n", "\n").replace("\n", "\r\n") for t in (antes, despues))
        if antes == despues:
            return None, "`antes` y `despues` son iguales"
        veces = self.original.count(antes.encode("utf-8")) if antes else 0
        if veces != 1:
            return None, f"`antes` aparece {veces} veces en el archivo: tiene que ser una"
        return self.original.replace(antes.encode("utf-8"), despues.encode("utf-8")), ""


def mutar(mutaciones, comando, tope):
    archivos = {m["archivo"]: None for m in mutaciones}
    exigir_limpios(archivos)
    codigo, salida = correr(comando, tope)
    if codigo != 0:
        raise Falla("Sin ninguna mutación, los tests no están en verde" + (f" (se pasaron de {tope} s)" if codigo is None else "")
                    + ":\n" + "\n".join(salida))
    archivos = {a: Archivo(a) for a in archivos}
    muertas = 0
    for n, m in enumerate(mutaciones, 1):
        archivo = archivos[m["archivo"]]
        contenido, motivo = archivo.mutado(m["antes"], m["despues"])
        if contenido is None:
            resultado, salida = "invalida", [motivo]
        else:
            try:
                archivo.escribir(contenido)
                codigo, salida = correr(comando, tope)
            finally:
                archivo.escribir(archivo.original)
            resultado = "sobrevive" if codigo == 0 else "muere"
            if codigo is None:
                salida = [f"se pasó del tope de {tope} s"]
        muertas += resultado == "muere"
        print(json.dumps({"id": f"M{n}", "regla": m["regla"], "archivo": m["archivo"], "mutacion": f"{m['antes']} → {m['despues']}",
                          "resultado": resultado, "salida": salida}, ensure_ascii=False), flush=True)
    if git("diff", "--quiet", "HEAD", "--", *archivos).returncode:
        raise Falla("El árbol no quedó como estaba: revisá `git diff` antes de seguir")
    print(f"mutaciones={muertas}/{len(mutaciones)}")
    return muertas == len(mutaciones)


def main():
    for flujo in (sys.stdin, sys.stdout, sys.stderr):
        if hasattr(flujo, "reconfigure"):
            flujo.reconfigure(encoding="utf-8", errors="replace")
    args = sys.argv[1:]
    corte = args.index("--") if "--" in args else len(args)
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--desde")
    p.add_argument("--tope", type=float, default=300)
    a = p.parse_args(args[:corte])
    comando = args[corte + 1:]
    try:
        if not comando:
            raise Falla("Falta el comando de los tests, después de --")
        ejecutable = shutil.which(comando[0])
        if not ejecutable:
            raise Falla(f"No encuentro {comando[0]}")
        texto = Path(a.desde).read_text(encoding="utf-8-sig") if a.desde else sys.stdin.read()
        sys.exit(0 if mutar(leer(texto), [ejecutable, *comando[1:]], a.tope) else 1)
    except (Falla, OSError) as e:
        print(e, file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
