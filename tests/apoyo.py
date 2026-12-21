import importlib.util
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
HDM = RAIZ / "skills" / "hd" / "templates" / "hdm.py"
IMPORTAR = RAIZ / "skills" / "hd-init-memory" / "templates" / "importar.py"
GUARDIA = RAIZ / "skills" / "hd" / "templates" / "guardia"
PR = RAIZ / "skills" / "hd" / "templates" / "pr.sh"
AVANCE = RAIZ / "skills" / "hd" / "templates" / "avance.py"
MUTAR = RAIZ / "skills" / "hd" / "templates" / "mutar.py"


def modulo(ruta, nombre):
    spec = importlib.util.spec_from_file_location(nombre, ruta)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def entorno(**extra):
    env = {k: v for k, v in os.environ.items() if k not in ("HD_AGENTE", "HDM_DB")}
    env.update(GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t",
               GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1", PYTHONIOENCODING="utf-8")
    env.update(extra)
    return env


def correr(args, cwd, entrada=None, **extra):
    return subprocess.run(args, cwd=cwd, input=entrada, capture_output=True, text=True, encoding="utf-8", env=entorno(**extra))


def git(cwd, *args, **extra):
    r = correr(["git", *args], cwd, **extra)
    if r.returncode:
        raise AssertionError(f"git {' '.join(args)} falló: {r.stderr}")
    return r.stdout.strip()


def bash():
    return shutil.which("bash") or "bash"


class Temporal(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def repo(self, nombre="repo", rama="dev"):
        ruta = self.dir / nombre
        ruta.mkdir()
        git(ruta, "init", "-q", "-b", rama)
        git(ruta, "config", "core.autocrlf", "false")
        return ruta

    def commit(self, repo, archivo, texto, mensaje):
        (repo / archivo).parent.mkdir(parents=True, exist_ok=True)
        (repo / archivo).write_text(texto, encoding="utf-8")
        git(repo, "add", archivo)
        git(repo, "commit", "-q", "-m", mensaje)
        return git(repo, "rev-parse", "HEAD")
