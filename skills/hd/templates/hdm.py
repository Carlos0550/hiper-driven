#!/usr/bin/env python3
"""Hiper-Driven-Memory: la memoria persistente de un proyecto HD, en archivos JSONL de texto.

Solo usa la biblioteca estándar. No crea la memoria: eso lo hace hd-init-memory.

  .hd/memoria.jsonl      eventos de las entradas (alta, baja, fija, sinónimos): solo se agregan líneas
  .hd/documentos.jsonl   una línea por versión de cada documento (registros de pedidos, estado de la suite)
  El estado se arma ordenando por fecha de evento, así que git los junta sin conflictos (merge=union).

  hdm.py estado                      dónde está la memoria y qué tiene
  hdm.py contexto                    entradas fijas y pedidos sin cerrar (se lee en cada conversación)
  hdm.py buscar "<palabras>" [-n 6] [--todo] [--archivo]
  hdm.py ver <id> [<id>...]          entrada completa
  hdm.py anotar [--desde archivo]    por la entrada estándar o desde un archivo, una entrada por
                                     línea: - [tipo] texto — fuente — humano|orquestador
                                     al final: {fija} {tema: x} {reemplaza: <id>, <id>}
  hdm.py reemplazar <vieja> <nueva>
  hdm.py retirar <id> [<id>...]      deja de valer, sin reemplazo
  hdm.py fijar <id>... | soltar <id>...
  hdm.py guardar <ruta> [--estado en-cola|en-curso|listo|no-listo] [--desde archivo]
  hdm.py leer <ruta>                 documento guardado o del archivo histórico
  hdm.py pedidos [-n 15]
  hdm.py sinonimos [palabra palabra ...]
  hdm.py revisar                     tope de fijas, parecidas, fuentes que no existen y si conviene compactar
  hdm.py compactar [--forzar]        reescribe los JSONL sin lo dado de baja (solo en la rama base, sin pedidos abiertos)
  hdm.py stats [-n 30]               métricas de los últimos pedidos y posibles escapes
  hdm.py migrar [--forzar]           pasa una base SQLite vieja (.hd/hiper-driven-memory.db) a JSONL (sin pedidos abiertos)
  hdm.py respaldar                   copia fuera del proyecto, solo si la memoria no está en git
  hdm.py exportar <carpeta>          todo a .md
"""
import argparse
import datetime
import hashlib
import json
import os
import re
import shutil
import sqlite3
import statistics
import subprocess
import sys
import unicodedata
import uuid
import zlib
from pathlib import Path

MEMORIA = "memoria.jsonl"
DOCUMENTOS = "documentos.jsonl"
NOMBRE_VIEJO = "hiper-driven-memory.db"
NOMBRE_ARCHIVO = "hiper-driven-memory-archivo.db"
ATRIBUTOS = "*.jsonl merge=union text eol=lf\n"
TOPE_FIJAS = 8 * 1024
TOPE_BUSQUEDA = 4 * 1024
TIPOS = ("pedido", "decidido", "hecho", "regla", "cambio", "corrección")
ESTADOS = ("en-cola", "en-curso", "listo", "no-listo")
ABIERTOS = ("en-cola", "en-curso", "no-listo")
DIAS_ESCAPE = 14

SECRETOS = re.compile(
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----"
    r"|\b(?:sk|rk|pk)_live_[0-9A-Za-z]{10,}"
    r"|\bsk-(?:ant-|proj-)?[0-9A-Za-z_-]{24,}"
    r"|\bwhsec_[0-9A-Za-z]{16,}"
    r"|\bAKIA[0-9A-Z]{16}\b"
    r"|\b(?:ghp|gho|ghs)_[0-9A-Za-z]{30,}|\bgithub_pat_[0-9A-Za-z_]{30,}"
    r"|\bxox[abprs]-[0-9A-Za-z-]{10,}"
    r"|\beyJ[0-9A-Za-z_-]{15,}\.eyJ[0-9A-Za-z_-]{15,}\.[0-9A-Za-z_-]{10,}"
    r"|\b[a-z][a-z0-9+]*://[^\s:/@<>{}$*`]+:(?!\*|<|\$|\{|xxx)[^\s:/@<>{}$*`]{4,}@(?!localhost|127\.0\.0\.1|postgres\b|db\b|redis\b)[^\s`]+",
)

VACIAS = set(
    "que del las los una uno unos unas por para con sin como cual cuales esta este esto estas estos pero mas muy hay "
    "son ser fue han has era eso esa ese sus les nos cuando donde quien sobre entre desde hasta segun the and for with "
    "from this that pasa hace hacer tiene tienen solo cada todo toda todos todas".split())


class Falla(Exception):
    def __init__(self, mensaje, codigo=1):
        super().__init__(mensaje)
        self.codigo = codigo


def ahora():
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="microseconds")


def hoy():
    return datetime.date.today().isoformat()


def buscar_base(desde=None):
    """La carpeta .hd con la memoria JSONL, o None. HDM_DB puede apuntar a la carpeta .hd o a su memoria.jsonl."""
    fijada = os.environ.get("HDM_DB")
    if fijada:
        ruta = Path(fijada)
        ruta = ruta.parent if ruta.suffix else ruta
        return ruta if (ruta / MEMORIA).is_file() else None
    casa = Path.home().resolve()
    carpeta = Path(desde or os.getcwd()).resolve()
    for candidata in (carpeta, *carpeta.parents):
        if candidata == casa or candidata == candidata.parent:
            return None
        if (candidata / ".hd" / MEMORIA).is_file():
            return candidata / ".hd"
    return None


def buscar_vieja(desde=None):
    """La base SQLite vieja, o None. Con HDM_DB se busca solo ahí: puede apuntar a la base, a su carpeta o a su memoria.jsonl."""
    fijada = os.environ.get("HDM_DB")
    if fijada:
        ruta = Path(fijada).resolve()
        if ruta.suffix == ".db" and ruta.name != NOMBRE_ARCHIVO:
            return ruta if ruta.is_file() else None
        vieja = (ruta.parent if ruta.suffix else ruta) / NOMBRE_VIEJO
        return vieja if vieja.is_file() else None
    carpeta = Path(desde or os.getcwd()).resolve()
    casa = Path.home().resolve()
    for candidata in (carpeta, *carpeta.parents):
        if candidata == casa or candidata == candidata.parent:
            return None
        if (candidata / ".hd" / NOMBRE_VIEJO).is_file():
            return candidata / ".hd" / NOMBRE_VIEJO
    return None


def exigir_base():
    base = buscar_base()
    if base:
        return base
    if buscar_vieja():
        raise Falla("MIGRAR: este proyecto tiene la memoria vieja en SQLite. Se pasa a JSONL con `hdm.py migrar`, con el OK del humano.", 5)
    raise Falla("SIN_BASE: este proyecto no tiene Hiper-Driven-Memory. La crea el humano con hd-init-memory.", 4)


def leer_jsonl(ruta):
    if not ruta.is_file():
        return []
    filas = []
    for n, renglon in enumerate(ruta.read_text(encoding="utf-8").splitlines(), 1):
        renglon = renglon.strip()
        if not renglon or renglon.startswith(("<<<<<<<", "=======", ">>>>>>>")):
            continue
        try:
            filas.append((n, json.loads(renglon)))
        except ValueError as e:
            raise Falla(f"{ruta.name}, renglón {n}: no es JSON válido ({e})")
    filas.sort(key=lambda f: (f[1].get("ts", ""), f[0]))
    return [f[1] for f in filas]


def agregar(ruta, eventos):
    texto = "".join(json.dumps(e, ensure_ascii=False, sort_keys=True) + "\n" for e in eventos)
    previo = ruta.read_bytes() if ruta.is_file() else b""
    if previo and not previo.endswith(b"\n"):
        texto = "\n" + texto
    with open(ruta, "a", encoding="utf-8", newline="\n") as f:
        f.write(texto)


def reescribir(ruta, eventos):
    tmp = ruta.with_suffix(".tmp")
    tmp.write_text("".join(json.dumps(e, ensure_ascii=False, sort_keys=True) + "\n" for e in eventos), encoding="utf-8", newline="\n")
    tmp.replace(ruta)


def asegurar_atributos(carpeta):
    atributos = carpeta / ".gitattributes"
    if not atributos.is_file():
        atributos.write_text(ATRIBUTOS, encoding="utf-8", newline="\n")


class Memoria:
    """El estado de la memoria, armado en memoria a partir de los eventos."""

    def __init__(self, carpeta):
        self.carpeta = Path(carpeta)
        self.entradas, self.documentos, self.sinonimos = {}, {}, {}
        self.eventos = 0
        for e in leer_jsonl(self.carpeta / MEMORIA):
            self.aplicar(e)
        for d in leer_jsonl(self.carpeta / DOCUMENTOS):
            self.aplicar_documento(d)

    def aplicar(self, e):
        self.eventos += 1
        op, ident = e.get("op"), e.get("id", "")
        if op == "alta":
            self.entradas[ident] = {
                "id": ident, "tipo": e.get("tipo", ""), "texto": e.get("texto", ""), "tema": e.get("tema", ""),
                "autor": e.get("autor", ""), "fecha": e.get("fecha", ""), "fija": int(e.get("fija", 0)),
                "estado": e.get("estado", "vigente"), "reemplazada_por": e.get("por", ""), "origen": e.get("origen", ""),
                "actualizada": e.get("ts", "")}
        elif op == "baja" and ident in self.entradas:
            self.entradas[ident].update(estado=e.get("estado", "retirada"), reemplazada_por=e.get("por", ""), fija=0, actualizada=e.get("ts", ""))
        elif op == "fija" and ident in self.entradas and self.entradas[ident]["estado"] == "vigente":
            self.entradas[ident].update(fija=int(e.get("valor", 0)), actualizada=e.get("ts", ""))
        elif op == "sinonimos":
            self.sinonimos.setdefault(e.get("grupo", ""), set()).update(e.get("palabras", []))

    def aplicar_documento(self, d):
        ruta = d.get("ruta", "")
        previo = self.documentos.get(ruta)
        estado = d.get("estado") or (previo["estado"] if previo else "")
        self.documentos[ruta] = {"ruta": ruta, "texto": d.get("texto", ""), "estado": estado, "actualizado": d.get("ts", "")}

    def escribir(self, eventos):
        for e in eventos:
            self.aplicar(e)
        agregar(self.carpeta / MEMORIA, eventos)

    def guardar_documento(self, d):
        self.aplicar_documento(d)
        agregar(self.carpeta / DOCUMENTOS, [d])

    def vigentes(self):
        return [e for e in self.entradas.values() if e["estado"] == "vigente"]

    def obtener(self, ident):
        e = self.entradas.get(ident.lstrip("#"))
        if not e:
            raise Falla(f"No existe la entrada #{ident.lstrip('#')}")
        return e

    def peso_fijas(self):
        return sum(len(linea(e).encode()) + 1 for e in self.vigentes() if e["fija"])

    def grupos(self):
        return {g: {raiz(llano(p)) for p in palabras} for g, palabras in self.sinonimos.items()}


def cargar():
    return Memoria(exigir_base())


def git(carpeta, *args, binario=False):
    r = subprocess.run(["git", "-C", str(carpeta), *args], capture_output=True)
    if r.returncode:
        return None
    return r.stdout if binario else r.stdout.decode("utf-8", "replace").strip()


def versionada(carpeta):
    return bool(git(carpeta, "ls-files", "--", MEMORIA))


def terminos(memoria, consulta):
    grupos = memoria.grupos()
    salida = []
    for clave in sorted(claves(consulta)):
        alternativas = {clave}
        for grupo in grupos.values():
            if clave in grupo:
                alternativas |= grupo
        salida.append(alternativas)
    return salida


def llano(texto):
    sin = unicodedata.normalize("NFD", texto.lower())
    return "".join(c for c in sin if unicodedata.category(c) != "Mn")


def raiz(palabra):
    if len(palabra) > 7:
        return palabra[:-3]
    if len(palabra) > 5:
        return palabra[:-2]
    if len(palabra) > 4 and palabra.endswith("s"):
        return palabra[:-1]
    return palabra


def claves(texto):
    return {raiz(p) for p in re.findall(r"[a-z0-9]+", llano(texto)) if len(p) > 2 and p not in VACIAS}


def parecido(a, b):
    return len(a & b) / len(a | b) if a and b else 0.0


def ordenar(filas, consulta_terminos, limite):
    """filas: (clave, texto, peso). Devuelve las claves más relevantes, sin repetir contenido."""
    if not consulta_terminos or not filas:
        return []
    mem = sqlite3.connect(":memory:")
    mem.execute("create virtual table t using fts5(x, tokenize='unicode61 remove_diacritics 2')")
    mem.executemany("insert into t(rowid, x) values(?, ?)", ((i, f[1]) for i, f in enumerate(filas, 1)))
    puntos, aciertos = {}, {}
    for alternativas in consulta_terminos:
        expresion = " OR ".join(f'"{a}"*' for a in sorted(alternativas))
        for n, valor in mem.execute("select rowid, -bm25(t) from t where t match ?", (expresion,)):
            puntos[n] = puntos.get(n, 0.0) + max(valor, 0.01)
            aciertos[n] = aciertos.get(n, 0) + 1
    mem.close()
    total = len(consulta_terminos)
    orden = sorted(puntos, key=lambda n: -puntos[n] * (aciertos[n] / total) * filas[n - 1][2])
    elegidas, vistas, textos = [], [], []
    for n in orden:
        clave, texto, _ = filas[n - 1]
        propias = claves(texto)
        if any(parecido(propias, v) > 0.6 for v in vistas) or any(clave[:2] == c[:2] for c in elegidas):
            continue
        if any(f"#{clave[1]}" in t for t in textos) or any(f"#{c[1]}" in texto for c in elegidas):
            continue
        elegidas.append(clave)
        vistas.append(propias)
        textos.append(texto)
        if len(elegidas) == limite:
            break
    return elegidas


def secciones(texto, tope=1500):
    """Parte un documento por títulos y, si una parte es larga, por párrafos."""
    for parte in re.split(r"(?m)^(?=#{1,4} )", texto):
        actual = ""
        for parrafo in re.split(r"\n(?=\s*\n|- |\| )", parte):
            if actual and len(actual) + len(parrafo) > tope:
                yield actual.strip()
                actual = ""
            actual += "\n" + parrafo
        if actual.strip():
            yield actual.strip()


def recortar(texto, tope):
    texto = re.sub(r"\s+", " ", texto).strip()
    return texto if len(texto) <= tope else texto[: tope - 1].rstrip() + "…"


def linea(e, tope=None):
    texto = recortar(e["texto"], tope) if tope else e["texto"]
    marcas = "" if e["estado"] == "vigente" else f" ({e['estado']}" + (f" por #{e['reemplazada_por']}" if e["reemplazada_por"] else "") + ")"
    cola = ", ".join(x for x in (e["tema"], e["autor"], e["fecha"]) if x and x not in e["texto"])
    return f"#{e['id']} [{e['tipo']}]{marcas} {texto}" + (f" · {cola}" if cola else "")


def interpretar(renglon):
    """'- [tipo] texto {fija} {reemplaza: id}' -> dict, o None si no tiene ese formato."""
    m = re.match(r"\s*(?:[-*] )?\[([^\]]+)\]\s*(.+)$", renglon, re.S)
    if not m:
        return None
    tipo, texto = m.group(1).strip().lower(), m.group(2).strip()
    datos = {"tipo": "corrección" if tipo == "correccion" else tipo, "fija": 0, "reemplaza": [], "tema": ""}
    while True:
        marca = re.search(r"\s*\{(fija|tema:[^}]*|reemplaza:[^}]*)\}\s*$", texto)
        if not marca:
            break
        contenido = marca.group(1)
        if contenido == "fija":
            datos["fija"] = 1
        elif contenido.startswith("tema:"):
            datos["tema"] = contenido[5:].strip()
        else:
            datos["reemplaza"] = re.findall(r"[0-9a-f]{8}", contenido)
        texto = texto[: marca.start()].rstrip()
    cola = " — ".join(texto.split(" — ")[1:])
    autor = re.search(r"\b(humano|orquestador)\b", cola)
    fechas = re.findall(r"\b20\d\d-\d\d-\d\d\b", cola)
    datos.update(texto=texto, autor=autor.group(1) if autor else "", fecha=fechas[-1] if fechas else "")
    return datos




def leer_entrada(a):
    if a.desde:
        return Path(a.desde).read_text(encoding="utf-8-sig")
    if sys.stdin.isatty():
        raise Falla("Falta el texto: por la entrada estándar o con --desde <archivo>")
    return sys.stdin.read()


def abiertos(memoria):
    return sorted(d["ruta"] for d in memoria.documentos.values() if d["ruta"].startswith("pedidos/") and d["estado"] in ABIERTOS)


def cmd_estado(_):
    m = cargar()
    n = {}
    for e in m.entradas.values():
        n[e["estado"]] = n.get(e["estado"], 0) + 1
    archivo = m.carpeta / NOMBRE_ARCHIVO
    pesos = sum((m.carpeta / x).stat().st_size for x in (MEMORIA, DOCUMENTOS) if (m.carpeta / x).is_file())
    print(f"Hiper-Driven-Memory: {m.carpeta}")
    print(f"versionada en git: {'sí' if versionada(m.carpeta) else 'no'} · {pesos // 1024} KB"
          + (f" · archivo histórico {archivo.stat().st_size // 1024} KB" if archivo.is_file() else ""))
    print(f"vigentes {n.get('vigente', 0)} · reemplazadas {n.get('reemplazada', 0)} · retiradas {n.get('retirada', 0)} · "
          f"documentos {len(m.documentos)} · fijas {m.peso_fijas() / 1024:.1f} de {TOPE_FIJAS // 1024} KB")


def cmd_contexto(_):
    m = cargar()
    for e in sorted((e for e in m.vigentes() if e["fija"]), key=lambda e: (e["tema"], e["fecha"], e["id"])):
        print(linea(e))
    for ruta in abiertos(m):
        print(f"pedido {m.documentos[ruta]['estado']}: {ruta}")
    print("El resto se busca: hdm.py buscar \"<palabras del pedido>\"")


def cmd_buscar(a):
    consulta = " ".join(a.palabras)
    m = cargar()
    partes = terminos(m, consulta)
    if not partes:
        raise Falla("La búsqueda no tiene palabras útiles")
    filas = []
    for e in m.entradas.values():
        if not a.todo and e["estado"] != "vigente":
            continue
        peso = (1.25 if e["tipo"] in ("regla", "decidido", "corrección") else 1.0) * (1.1 if e["autor"] == "humano" else 1.0)
        peso *= 1.3 if e["fija"] or re.search(r"(^|/)memory\.md:", e["origen"]) else 1.0
        filas.append((("e", e["id"]), f"{e['texto']} {e['tema']}", peso))
    for d in m.documentos.values():
        filas.extend((("d", d["ruta"], s), f"{d['ruta']} {s}", 0.6) for s in secciones(d["texto"]))
    if a.archivo:
        historico = m.carpeta / NOMBRE_ARCHIVO
        if not historico.is_file():
            raise Falla("Este proyecto no tiene archivo histórico")
        with abrir_archivo(historico) as db:
            filas = [(("d", f["ruta"], s), f"{f['ruta']} {s}", 1.0)
                     for f in db.execute("select ruta, contenido from archivos where clase <> 'memoria'")
                     for s in secciones(zlib.decompress(f["contenido"]).decode("utf-8", "replace"))]
    usado = 0
    elegidas = ordenar(filas, partes, a.n)
    for clave in elegidas:
        texto = linea(m.entradas[clave[1]], 700) if clave[0] == "e" else f"{clave[1]}: {recortar(clave[2], 500)}"
        usado += len(texto.encode())
        if usado > TOPE_BUSQUEDA and usado != len(texto.encode()):
            print("(hay más: bajá el alcance de la búsqueda o usá `ver`)")
            break
        print(texto)
    if not elegidas:
        print("Sin resultados. Probá con otras palabras" + ("." if a.archivo else " o con --archivo."))


def abrir_archivo(ruta):
    db = sqlite3.connect(f"{Path(ruta).resolve().as_uri()}?mode=ro", uri=True, timeout=15)
    db.row_factory = sqlite3.Row
    return db


def cmd_ver(a):
    m = cargar()
    for ident in a.ids:
        e = m.obtener(ident)
        print(linea(e) + (f" · origen: {e['origen']}" if e["origen"] else ""))


def baja(ident, estado, por=""):
    return {"ts": ahora(), "op": "baja", "id": ident, "estado": estado, "por": por}


def cmd_anotar(a):
    nuevas = []
    for n, renglon in enumerate(leer_entrada(a).splitlines(), 1):
        if not renglon.strip():
            continue
        datos = interpretar(renglon)
        if not datos or datos["tipo"] not in TIPOS:
            raise Falla(f"Renglón {n}: tiene que empezar con - [tipo], con tipo {', '.join(TIPOS)}. No se guardó nada.")
        if SECRETOS.search(datos["texto"]):
            raise Falla(f"Renglón {n}: parece tener una clave o una contraseña. No se guardó nada.", 3)
        nuevas.append(datos)
    if not nuevas:
        raise Falla("No hay nada para anotar")
    m = cargar()
    previas = [(e, claves(e["texto"])) for e in m.vigentes()]
    eventos, avisos = [], []
    for d in nuevas:
        ident = uuid.uuid4().hex[:8]
        for vieja in d["reemplaza"]:
            m.obtener(vieja)
            eventos.append(baja(vieja, "reemplazada", ident))
        eventos.append({"ts": ahora(), "op": "alta", "id": ident, "tipo": d["tipo"], "texto": d["texto"], "tema": d["tema"],
                        "autor": d["autor"], "fecha": d["fecha"] or hoy(), "fija": d["fija"]})
        avisos.append(f"#{ident} guardada: {recortar(d['texto'], 70)}")
        propias = claves(d["texto"])
        cerca = sorted(((parecido(propias, c), e) for e, c in previas if e["id"] not in d["reemplaza"]), key=lambda x: -x[0])[:2]
        avisos.extend(f"   parecida: {linea(e, 220)}" for p, e in cerca if p >= 0.3)
    prueba = Memoria.__new__(Memoria)
    prueba.__dict__.update(carpeta=m.carpeta, entradas={k: dict(v) for k, v in m.entradas.items()}, documentos={}, sinonimos={}, eventos=0)
    for e in eventos:
        prueba.aplicar(e)
    if any(d["fija"] for d in nuevas) and prueba.peso_fijas() > TOPE_FIJAS:
        raise Falla(f"Las fijas pasarían de {TOPE_FIJAS // 1024} KB. No se guardó nada: soltá alguna (`soltar <id>`) o anotá sin {{fija}}.")
    m.escribir(eventos)
    print("\n".join(avisos))
    if any("parecida:" in x for x in avisos):
        print("Si la nueva deja sin efecto a una parecida: hdm.py reemplazar <vieja> <nueva>")


def cmd_reemplazar(a):
    m = cargar()
    vieja, nueva = m.obtener(a.vieja), m.obtener(a.nueva)
    if vieja["id"] == nueva["id"]:
        raise Falla("Una entrada no se reemplaza a sí misma")
    m.escribir([baja(vieja["id"], "reemplazada", nueva["id"])])
    print(f"#{vieja['id']} reemplazada por #{nueva['id']}")


def cmd_retirar(a):
    m = cargar()
    ids = [m.obtener(i)["id"] for i in a.ids]
    m.escribir([baja(i, "retirada") for i in ids])
    print(f"Retiradas: {len(ids)}")


def cmd_fijar(a):
    valor = 1 if a.comando == "fijar" else 0
    m = cargar()
    eventos = []
    for ident in a.ids:
        e = m.obtener(ident)
        if valor and e["estado"] != "vigente":
            raise Falla(f"#{e['id']} no está vigente")
        eventos.append({"ts": ahora(), "op": "fija", "id": e["id"], "valor": valor})
    peso = m.peso_fijas() + (sum(len(linea(m.obtener(i)).encode()) + 1 for i in a.ids if not m.obtener(i)["fija"]) if valor else 0)
    if valor and peso > TOPE_FIJAS:
        raise Falla(f"Las fijas pasarían a {peso / 1024:.1f} KB, con tope de {TOPE_FIJAS // 1024}. No se cambió nada.")
    m.escribir(eventos)
    print(f"Fijas: {m.peso_fijas() / 1024:.1f} de {TOPE_FIJAS // 1024} KB")


def normalizar_ruta(ruta):
    ruta = ruta.replace("\\", "/").strip("/")
    ruta = ruta[4:] if ruta.startswith(".hd/") else ruta.replace("/.hd/", "/", 1)
    return ruta[:-3] if ruta.endswith(".md") else ruta


def cmd_guardar(a):
    texto = leer_entrada(a).strip()
    if not texto:
        raise Falla("El documento está vacío")
    if SECRETOS.search(texto):
        raise Falla("El documento parece tener una clave o una contraseña. No se guardó.", 3)
    ruta = normalizar_ruta(a.ruta)
    cargar().guardar_documento({"ts": ahora(), "ruta": ruta, "texto": texto, "estado": a.estado or ""})
    print(f"Guardado: {ruta}")


def cmd_leer(a):
    m, ruta = cargar(), normalizar_ruta(a.ruta)
    if ruta in m.documentos:
        print(m.documentos[ruta]["texto"])
        return
    historico = m.carpeta / NOMBRE_ARCHIVO
    if historico.is_file():
        with abrir_archivo(historico) as db:
            f = db.execute("select contenido from archivos where ruta = ?", (ruta + ".md",)).fetchone()
            if f:
                print(zlib.decompress(f["contenido"]).decode("utf-8", "replace"))
                return
            cerca = [x[0] for x in db.execute("select ruta from archivos where ruta like ? limit 8", (f"%{ruta.split('/')[-1]}%",))]
            if cerca:
                raise Falla("No existe. Parecidos: " + ", ".join(cerca))
    raise Falla(f"No existe el documento {ruta}")


def pedidos(memoria):
    lista = [d for d in memoria.documentos.values() if d["ruta"].startswith("pedidos/")]
    return sorted(lista, key=lambda d: re.search(r"20\d\d-.*|$", d["ruta"]).group(0), reverse=True)


def cmd_pedidos(a):
    for d in pedidos(cargar())[: a.n]:
        pedido = re.search(r"(?m)^\*\*Pedido\*\*:\s*(.+)$", d["texto"])
        print(f"{d['ruta']} [{d['estado'] or 'sin estado'}] {recortar(pedido.group(1), 140) if pedido else ''}")


def cmd_sinonimos(a):
    m = cargar()
    if a.palabras:
        if len(a.palabras) < 2:
            raise Falla("Van dos palabras o más")
        palabras = sorted({llano(p) for p in a.palabras})
        grupo = hashlib.sha1(" ".join(palabras).encode()).hexdigest()[:8]
        m.escribir([{"ts": ahora(), "op": "sinonimos", "grupo": grupo, "palabras": palabras}])
    print("\n".join(" = ".join(sorted(g)) for g in m.sinonimos.values()) or "Sin sinónimos")


def proporcion_baja(memoria):
    total = len(memoria.entradas)
    return (total - len(memoria.vigentes())) / total if total else 0.0


def cmd_revisar(_):
    m = cargar()
    proyecto = m.carpeta.parent
    vigentes = m.vigentes()
    print(f"Fijas: {m.peso_fijas() / 1024:.1f} de {TOPE_FIJAS // 1024} KB")
    juegos = [(e, claves(e["texto"])) for e in vigentes]
    pares = sorted(((parecido(a, b), x, y) for i, (x, a) in enumerate(juegos) for y, b in juegos[i + 1:] if parecido(a, b) >= 0.5), key=lambda p: -p[0])
    print(f"Pares parecidos entre las vigentes: {len(pares)}")
    for _, x, y in pares[:10]:
        print(f"  #{x['id']} ({x['fecha']}) {recortar(x['texto'], 90)}\n  #{y['id']} ({y['fecha']}) {recortar(y['texto'], 90)}\n")
    raices = [proyecto, *(p for p in proyecto.iterdir() if p.is_dir() and not p.name.startswith("."))]
    rotas = []
    for e in vigentes:
        for ruta in re.findall(r"fuente: `?([\w./@-]+/[\w.@-]+\.\w{1,5})(?::\d+)?", e["texto"]):
            if not any((r / ruta).exists() for r in raices):
                rotas.append(f"  #{e['id']} {ruta}")
    print(f"Fuentes que ya no existen: {len(rotas)}")
    print("\n".join(rotas[:10]))
    dadas = proporcion_baja(m)
    versiones = sum(1 for _ in leer_jsonl(m.carpeta / DOCUMENTOS)) - len(m.documentos)
    print(f"Dadas de baja: {dadas:.0%} de las entradas · versiones viejas de documentos: {versiones}")
    if dadas > 0.3:
        print("Conviene compactar: hdm.py compactar, en la rama base y sin pedidos abiertos")


def cmd_compactar(a):
    m = cargar()
    if not a.forzar:
        if abiertos(m):
            raise Falla("Hay pedidos sin cerrar: " + ", ".join(abiertos(m)) + ". Compactá en la rama base sin pedidos abiertos.")
        arboles = (git(m.carpeta, "worktree", "list") or "").splitlines()
        if len(arboles) > 1:
            raise Falla("Hay más de un worktree: compactar con pedidos en paralelo hace que sus ramas vuelvan a traer lo borrado.")
        cola = git(m.carpeta, "rev-parse", "--path-format=absolute", "--git-common-dir")
        if cola and any(Path(cola, "hd-cola").glob("*.md")):
            raise Falla("Hay pedidos en la cola (.git/hd-cola): compactá cuando se vacíe.")
    antes = sum((m.carpeta / x).stat().st_size for x in (MEMORIA, DOCUMENTOS) if (m.carpeta / x).is_file())
    eventos = [{"ts": e["actualizada"] or ahora(), "op": "alta", "id": e["id"], "tipo": e["tipo"], "texto": e["texto"], "tema": e["tema"],
                "autor": e["autor"], "fecha": e["fecha"], "fija": e["fija"], "origen": e["origen"]}
               for e in sorted(m.vigentes(), key=lambda e: (e["actualizada"], e["id"]))]
    eventos += [{"ts": "", "op": "sinonimos", "grupo": g, "palabras": sorted(p)} for g, p in sorted(m.sinonimos.items())]
    eventos.sort(key=lambda e: e["ts"])
    docs = [{"ts": d["actualizado"], "ruta": d["ruta"], "texto": d["texto"], "estado": d["estado"]}
            for d in sorted(m.documentos.values(), key=lambda d: d["actualizado"])]
    quitadas = len(m.entradas) - len(m.vigentes())
    reescribir(m.carpeta / MEMORIA, eventos)
    reescribir(m.carpeta / DOCUMENTOS, docs)
    despues = sum((m.carpeta / x).stat().st_size for x in (MEMORIA, DOCUMENTOS))
    print(f"Compactada: {quitadas} entradas dadas de baja fuera, {antes // 1024} KB → {despues // 1024} KB. Siguen en el historial de git.")


def metricas(texto):
    m = re.search(r"(?m)^\*\*Métricas\*\*:\s*(.+)$", texto)
    if not m:
        return None
    datos = {}
    for par in m.group(1).split(";"):
        if "=" in par:
            clave, valor = par.split("=", 1)
            datos[clave.strip()] = valor.strip()
    return datos


def numero(valor):
    try:
        return float(valor)
    except (TypeError, ValueError):
        return None


def minutos(datos):
    try:
        inicio = datetime.datetime.fromisoformat(datos["inicio"])
        fin = datetime.datetime.fromisoformat(datos["fin"])
    except (KeyError, ValueError):
        return None
    return (fin - inicio).total_seconds() / 60


def escapes(carpeta, commits):
    """Commits fix/revert/hotfix en los días siguientes que tocan los mismos archivos que el pedido."""
    propios = [c for c in commits if c and git(carpeta, "cat-file", "-e", f"{c}^{{commit}}") is not None]
    if not propios:
        return None
    archivos = set()
    for c in propios:
        archivos |= set((git(carpeta, "show", "--name-only", "--format=", c) or "").splitlines())
    archivos.discard("")
    archivos = {a for a in archivos if not a.startswith(".hd/")}
    fecha = max(int(git(carpeta, "show", "-s", "--format=%ct", c) or 0) for c in propios)
    if not archivos or not fecha:
        return 0
    hasta = fecha + DIAS_ESCAPE * 86400
    salida = git(carpeta, "log", "--all", f"--since={fecha}", f"--until={hasta}", "--format=%H %s", "--", *sorted(archivos)) or ""
    completos = {git(carpeta, "rev-parse", c) for c in propios}
    return sum(1 for r in salida.splitlines()
               if r.split(" ", 1)[0] not in completos and re.match(r"\S+ (fix|revert|hotfix)\b", r, re.I))


def cmd_stats(a):
    m = cargar()
    filas = []
    for d in pedidos(m)[: a.n]:
        datos = metricas(d["texto"])
        if datos:
            filas.append((d["ruta"], datos))
    if not filas:
        print("Sin pedidos con **Métricas** en el registro todavía.")
        return
    print(f"Pedidos con métricas: {len(filas)} (de los últimos {a.n})")
    por_tamano = {}
    for _, datos in filas:
        dur = minutos(datos)
        if dur is not None:
            por_tamano.setdefault(datos.get("tamaño", "?"), []).append(dur)
    for tamano, durs in sorted(por_tamano.items()):
        print(f"  duración {tamano}: mediana {statistics.median(durs):.0f} min ({len(durs)} pedidos)")
    for quien in ("orquestador", "dev"):
        suyos = [d for _, d in filas if d.get("codigo") == quien]
        durs = [v for v in map(minutos, suyos) if v is not None]
        correcciones = [v for v in (numero(d.get("correcciones")) for d in suyos) if v is not None]
        if suyos:
            print(f"  código del {quien}: {len(suyos)} pedidos"
                  + (f", mediana {statistics.median(durs):.0f} min" if durs else "")
                  + (f", {statistics.mean(correcciones):.1f} correcciones en promedio" if correcciones else ""))
    for clave, nombre in (("preguntas", "preguntas por pedido"), ("rondas", "rondas de preguntas"),
                          ("correcciones", "correcciones en la revisión"), ("ci_rojos", "CI en rojo antes del verde")):
        valores = [v for v in (numero(d.get(clave)) for _, d in filas) if v is not None]
        if valores:
            print(f"  {nombre}: {statistics.mean(valores):.1f} en promedio")
    vivas = total = 0
    for _, datos in filas:
        muertas, _, todas = datos.get("mutaciones", "").partition("/")
        if numero(muertas) is not None and numero(todas):
            vivas += numero(todas) - numero(muertas)
            total += numero(todas)
    if total:
        print(f"  mutaciones sobrevivientes: {vivas / total:.0%} ({vivas:.0f} de {total:.0f})")
    raiz_repo = m.carpeta.parent
    sospechosos = []
    for ruta, datos in filas:
        n = escapes(raiz_repo, [c.strip() for c in datos.get("commits", "").split(",")])
        if n:
            sospechosos.append(f"  {ruta}: {n}")
    print(f"Posibles escapes (fix/revert en {DIAS_ESCAPE} días sobre los mismos archivos): {len(sospechosos)} pedidos")
    print("\n".join(sospechosos))


def pendientes_de_migrar(vieja, documentos):
    """Lo que quedaría afuera de la migración: pedidos sin cerrar y anotaciones que todavía no llegaron a esta rama."""
    carpeta = vieja.parent
    motivos = [f"pedido {d['estado']}: {d['ruta']}" for d in documentos if d["ruta"].startswith("pedidos/") and d["estado"] in ABIERTOS]
    cola = git(carpeta, "rev-parse", "--path-format=absolute", "--git-common-dir")
    if cola:
        motivos += [f"pedido en la cola: {p.stem}" for p in sorted(Path(cola, "hd-cola").glob("*.md"))]
    ramas = git(carpeta, "for-each-ref", "--no-merged", "HEAD", "--format=%(refname)", "refs/heads", "refs/remotes") or ""
    for rama in ramas.splitlines():
        if git(carpeta, "log", "-1", "--format=%h", f"HEAD..{rama}", "--", vieja.name):
            motivos.append(f"rama sin mergear que anotó en la base vieja: {rama.split('/', 2)[2]}")
    aqui = git(carpeta, "rev-parse", "--show-toplevel")
    prefijo = git(carpeta, "rev-parse", "--show-prefix") or ""
    for renglon in (git(carpeta, "worktree", "list", "--porcelain") or "").splitlines():
        arbol = renglon[len("worktree "):] if renglon.startswith("worktree ") else ""
        if arbol and arbol != aqui and git(arbol, "status", "--porcelain", "--untracked-files=no", "--", prefijo + vieja.name):
            motivos.append(f"worktree con anotaciones sin commitear: {arbol}")
    return motivos


def cmd_migrar(a):
    if buscar_base():
        raise Falla("Este proyecto ya tiene la memoria en JSONL")
    vieja = buscar_vieja()
    if not vieja:
        raise Falla("No hay base SQLite vieja para migrar (.hd/hiper-driven-memory.db, o donde apunte HDM_DB)")
    carpeta = vieja.parent
    db = abrir_archivo(vieja)
    entradas = [dict(e) for e in db.execute("select * from entradas order by actualizada, id")]
    documentos = [dict(d) for d in db.execute("select * from documentos order by actualizado, ruta")]
    sinonimos = {}
    for f in db.execute("select grupo, palabra from sinonimos"):
        sinonimos.setdefault(f["grupo"], []).append(f["palabra"])
    db.close()
    motivos = [] if a.forzar else pendientes_de_migrar(vieja, documentos)
    if motivos:
        raise Falla("No se migró: lo que anoten estos pedidos en la base vieja no pasaría a la nueva.\n"
                    + "\n".join(f"- {m}" for m in motivos)
                    + "\nCerralos y volvé a correr `migrar`. Si alguno está abandonado, `migrar --forzar` con el OK del humano.")
    eventos = [{"ts": e["actualizada"], "op": "alta", "id": e["id"], "tipo": e["tipo"], "texto": e["texto"], "tema": e["tema"],
                "autor": e["autor"], "fecha": e["fecha"], "fija": e["fija"], "estado": e["estado"], "por": e["reemplazada_por"],
                "origen": e["origen"]} for e in entradas]
    eventos += [{"ts": "", "op": "sinonimos", "grupo": g, "palabras": sorted(p)} for g, p in sorted(sinonimos.items())]
    eventos.sort(key=lambda e: e["ts"])
    docs = [{"ts": d["actualizado"], "ruta": d["ruta"], "texto": d["texto"], "estado": d["estado"]} for d in documentos]
    reescribir(carpeta / DOCUMENTOS, docs)
    reescribir(carpeta / MEMORIA, eventos)
    asegurar_atributos(carpeta)
    nueva = Memoria(carpeta)
    problemas = []
    for e in entradas:
        n = nueva.entradas.get(e["id"])
        if not n or any(n[k] != e[k] for k in ("tipo", "texto", "tema", "autor", "fecha", "fija", "estado", "reemplazada_por", "origen")):
            problemas.append(e["id"])
    if len(nueva.documentos) != len(documentos) or any(nueva.documentos[d["ruta"]]["texto"] != d["texto"] for d in documentos):
        problemas.append("documentos")
    if problemas:
        (carpeta / MEMORIA).unlink()
        (carpeta / DOCUMENTOS).unlink()
        raise Falla(f"VERIFICACIÓN FALLIDA ({len(problemas)}: {', '.join(problemas[:5])}). Se deshizo la migración; la base vieja quedó intacta.")
    print(f"Migrada: {len(entradas)} entradas, {len(documentos)} documentos y {len(sinonimos)} grupos de sinónimos, verificados.")
    en_git = git(carpeta, "ls-files", "--", vieja.name)
    print(f"La base vieja quedó en {vieja}. Con el OK del humano: "
          + (f"git rm {vieja.relative_to(carpeta.parent).as_posix()} y commit de {carpeta.name}/." if en_git else "borrala; no está en git."))


def cmd_respaldar(_):
    m = cargar()
    if versionada(m.carpeta):
        print("No hace falta: la memoria está en git")
        return
    proyecto = m.carpeta.parent
    marca = hashlib.sha1(str(proyecto).lower().encode()).hexdigest()[:6]
    carpeta = Path.home() / ".hiper-driven-memory" / f"{proyecto.name}-{marca}"
    destino = carpeta / hoy()
    destino.mkdir(parents=True, exist_ok=True)
    for nombre in (MEMORIA, DOCUMENTOS):
        if (m.carpeta / nombre).is_file():
            shutil.copyfile(m.carpeta / nombre, destino / nombre)
    historico = m.carpeta / NOMBRE_ARCHIVO
    if historico.is_file() and not (carpeta / NOMBRE_ARCHIVO).is_file():
        shutil.copyfile(historico, carpeta / NOMBRE_ARCHIVO)
    for vieja in sorted(p for p in carpeta.glob("20*") if p.is_dir())[:-5]:
        shutil.rmtree(vieja)
    print(f"Copia en {destino}")


def cmd_exportar(a):
    m, carpeta = cargar(), Path(a.carpeta)
    if carpeta.exists() and any(carpeta.iterdir()):
        raise Falla("La carpeta tiene que estar vacía")
    carpeta.mkdir(parents=True, exist_ok=True)
    orden = sorted(m.entradas.values(), key=lambda e: (e["estado"] != "vigente", -e["fija"], e["tema"], e["fecha"], e["id"]))
    Path(carpeta, "memoria.md").write_text("\n".join("- " + linea(e) for e in orden) + "\n", encoding="utf-8")
    for d in m.documentos.values():
        destino = carpeta / "documentos" / f"{d['ruta']}.md"
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(d["texto"] + "\n", encoding="utf-8")
    historico = m.carpeta / NOMBRE_ARCHIVO
    if historico.is_file():
        with abrir_archivo(historico) as db:
            for f in db.execute("select ruta, contenido from archivos"):
                destino = carpeta / "archivo" / f["ruta"]
                destino.parent.mkdir(parents=True, exist_ok=True)
                destino.write_bytes(zlib.decompress(f["contenido"]))
    print(f"Exportada en {carpeta}")


def argumentos(args=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="comando", required=True)
    for nombre, f in (("estado", cmd_estado), ("contexto", cmd_contexto), ("revisar", cmd_revisar), ("respaldar", cmd_respaldar)):
        s.add_parser(nombre).set_defaults(f=f)
    for nombre, f in (("ver", cmd_ver), ("retirar", cmd_retirar), ("fijar", cmd_fijar), ("soltar", cmd_fijar)):
        q = s.add_parser(nombre)
        q.add_argument("ids", nargs="+")
        q.set_defaults(f=f)
    q = s.add_parser("anotar")
    q.add_argument("--desde")
    q.set_defaults(f=cmd_anotar)
    q = s.add_parser("buscar")
    q.add_argument("palabras", nargs="+")
    q.add_argument("-n", type=int, default=6)
    q.add_argument("--todo", action="store_true")
    q.add_argument("--archivo", action="store_true")
    q.set_defaults(f=cmd_buscar)
    q = s.add_parser("reemplazar")
    q.add_argument("vieja")
    q.add_argument("nueva")
    q.set_defaults(f=cmd_reemplazar)
    q = s.add_parser("guardar")
    q.add_argument("ruta")
    q.add_argument("--estado", choices=ESTADOS)
    q.add_argument("--desde")
    q.set_defaults(f=cmd_guardar)
    q = s.add_parser("leer")
    q.add_argument("ruta")
    q.set_defaults(f=cmd_leer)
    q = s.add_parser("pedidos")
    q.add_argument("-n", type=int, default=15)
    q.set_defaults(f=cmd_pedidos)
    q = s.add_parser("sinonimos")
    q.add_argument("palabras", nargs="*")
    q.set_defaults(f=cmd_sinonimos)
    q = s.add_parser("compactar")
    q.add_argument("--forzar", action="store_true")
    q.set_defaults(f=cmd_compactar)
    q = s.add_parser("migrar")
    q.add_argument("--forzar", action="store_true")
    q.set_defaults(f=cmd_migrar)
    q = s.add_parser("stats")
    q.add_argument("-n", type=int, default=30)
    q.set_defaults(f=cmd_stats)
    q = s.add_parser("exportar")
    q.add_argument("carpeta")
    q.set_defaults(f=cmd_exportar)
    return p.parse_args(args)


def main(args=None):
    for flujo in (sys.stdin, sys.stdout, sys.stderr):
        if hasattr(flujo, "reconfigure"):
            flujo.reconfigure(encoding="utf-8", errors="replace")
    a = argumentos(args)
    try:
        a.f(a)
    except Falla as e:
        print(e, file=sys.stderr)
        sys.exit(e.codigo)
    except sqlite3.DatabaseError as e:
        print(f"ERROR en el archivo histórico o la base vieja: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
