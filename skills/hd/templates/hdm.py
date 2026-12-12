#!/usr/bin/env python3
"""Hiper-Driven-Memory: la memoria persistente de un proyecto HD, en SQLite.

Solo usa la biblioteca estándar. No crea la base: eso lo hace hd-init-memory.

  hdm.py estado                      dónde está la base y qué tiene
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
  hdm.py fusionar <otra.db> | --git  junta dos versiones (conflicto de git)
  hdm.py revisar                     tope de fijas, parecidas y fuentes que no existen
  hdm.py respaldar                   copia fuera del proyecto, solo si la base no está en git
  hdm.py exportar <carpeta>          todo a .md
"""
import argparse
import datetime
import hashlib
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unicodedata
import uuid
import zlib
from pathlib import Path

NOMBRE = "hiper-driven-memory.db"
NOMBRE_ARCHIVO = "hiper-driven-memory-archivo.db"
TOPE_FIJAS = 8 * 1024
TOPE_BUSQUEDA = 4 * 1024
TIPOS = ("pedido", "decidido", "hecho", "regla", "cambio", "corrección")
ESTADOS = ("en-cola", "en-curso", "listo", "no-listo")

ESQUEMA = """
create table if not exists meta(clave text primary key, valor text not null);
create table if not exists entradas(
  id text primary key, tipo text not null, texto text not null, tema text not null default '',
  autor text not null default '', fecha text not null default '', fija integer not null default 0,
  estado text not null default 'vigente', reemplazada_por text not null default '',
  origen text not null default '', actualizada text not null);
create table if not exists documentos(
  ruta text primary key, texto text not null, estado text not null default '', actualizado text not null);
create table if not exists sinonimos(grupo text not null, palabra text not null, primary key(grupo, palabra));
"""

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
    fijada = os.environ.get("HDM_DB")
    if fijada:
        return Path(fijada) if Path(fijada).is_file() else None
    casa = Path.home().resolve()
    carpeta = Path(desde or os.getcwd()).resolve()
    for candidata in (carpeta, *carpeta.parents):
        if candidata == casa or candidata == candidata.parent:
            return None
        base = candidata / ".hd" / NOMBRE
        if base.is_file():
            return base
    return None


def exigir_base():
    base = buscar_base()
    if not base:
        raise Falla("SIN_BASE: este proyecto no tiene Hiper-Driven-Memory. La crea el humano con hd-init-memory, o con hd-init si el proyecto es nuevo.", 4)
    return base


def abrir(base, escribir=False):
    modo = "rw" if escribir else "ro"
    db = sqlite3.connect(f"{Path(base).resolve().as_uri()}?mode={modo}", uri=True, timeout=15)
    db.row_factory = sqlite3.Row
    return db


def git(carpeta, *args, binario=False):
    r = subprocess.run(["git", "-C", str(carpeta), *args], capture_output=True)
    if r.returncode:
        return None
    return r.stdout if binario else r.stdout.decode("utf-8", "replace").strip()


def versionada(base):
    return bool(git(base.parent, "ls-files", "--", base.name))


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


def terminos(db, consulta):
    grupos = {}
    for fila in db.execute("select grupo, palabra from sinonimos"):
        grupos.setdefault(fila["grupo"], set()).add(raiz(llano(fila["palabra"])))
    salida = []
    for clave in sorted(claves(consulta)):
        alternativas = {clave}
        for grupo in grupos.values():
            if clave in grupo:
                alternativas |= grupo
        salida.append(alternativas)
    return salida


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


def peso_fijas(db):
    return sum(len(linea(e).encode()) + 1 for e in db.execute("select * from entradas where fija = 1 and estado = 'vigente'"))


def obtener(db, ident):
    e = db.execute("select * from entradas where id = ?", (ident.lstrip("#"),)).fetchone()
    if not e:
        raise Falla(f"No existe la entrada #{ident.lstrip('#')}")
    return e


def leer_entrada(a):
    if a.desde:
        return Path(a.desde).read_text(encoding="utf-8-sig")
    if sys.stdin.isatty():
        raise Falla("Falta el texto: por la entrada estándar o con --desde <archivo>")
    return sys.stdin.read()


def cmd_estado(_):
    base = exigir_base()
    with abrir(base) as db:
        n = dict(db.execute("select estado, count(*) from entradas group by estado").fetchall())
        docs = db.execute("select count(*) from documentos").fetchone()[0]
        fijas = peso_fijas(db)
    archivo = base.with_name(NOMBRE_ARCHIVO)
    print(f"Hiper-Driven-Memory: {base}")
    print(f"versionada en git: {'sí' if versionada(base) else 'no'} · {base.stat().st_size // 1024} KB"
          + (f" · archivo histórico {archivo.stat().st_size // 1024} KB" if archivo.is_file() else ""))
    print(f"vigentes {n.get('vigente', 0)} · reemplazadas {n.get('reemplazada', 0)} · retiradas {n.get('retirada', 0)} · "
          f"documentos {docs} · fijas {fijas / 1024:.1f} de {TOPE_FIJAS // 1024} KB")


def cmd_contexto(_):
    with abrir(exigir_base()) as db:
        for e in db.execute("select * from entradas where fija = 1 and estado = 'vigente' order by tema, fecha, id"):
            print(linea(e))
        abiertos = db.execute("select ruta, estado from documentos where ruta like 'pedidos/%' and estado in ('en-cola','en-curso','no-listo') order by ruta").fetchall()
        for d in abiertos:
            print(f"pedido {d['estado']}: {d['ruta']}")
    print("El resto se busca: hdm.py buscar \"<palabras del pedido>\"")


def cmd_buscar(a):
    consulta = " ".join(a.palabras)
    base = exigir_base()
    with abrir(base) as db:
        partes = terminos(db, consulta)
        if not partes:
            raise Falla("La búsqueda no tiene palabras útiles")
        filas, entradas = [], {}
        for e in db.execute("select * from entradas" + ("" if a.todo else " where estado = 'vigente'")):
            entradas[e["id"]] = e
            peso = (1.25 if e["tipo"] in ("regla", "decidido", "corrección") else 1.0) * (1.1 if e["autor"] == "humano" else 1.0)
            peso *= 1.3 if e["fija"] or re.search(r"(^|/)memory\.md:", e["origen"]) else 1.0
            filas.append((("e", e["id"]), f"{e['texto']} {e['tema']}", peso))
        for d in db.execute("select ruta, texto from documentos"):
            filas.extend((("d", d["ruta"], s), f"{d['ruta']} {s}", 0.6) for s in secciones(d["texto"]))
    if a.archivo:
        historico = base.with_name(NOMBRE_ARCHIVO)
        if not historico.is_file():
            raise Falla("Este proyecto no tiene archivo histórico")
        with abrir(historico) as db:
            filas = [(("d", f["ruta"], s), f"{f['ruta']} {s}", 1.0)
                     for f in db.execute("select ruta, contenido from archivos where clase <> 'memoria'")
                     for s in secciones(zlib.decompress(f["contenido"]).decode("utf-8", "replace"))]
    usado = 0
    elegidas = ordenar(filas, partes, a.n)
    for clave in elegidas:
        texto = linea(entradas[clave[1]], 700) if clave[0] == "e" else f"{clave[1]}: {recortar(clave[2], 500)}"
        usado += len(texto.encode())
        if usado > TOPE_BUSQUEDA and usado != len(texto.encode()):
            print("(hay más: bajá el alcance de la búsqueda o usá `ver`)")
            break
        print(texto)
    if not elegidas:
        print("Sin resultados. Probá con otras palabras" + ("." if a.archivo else " o con --archivo."))


def cmd_ver(a):
    with abrir(exigir_base()) as db:
        for ident in a.ids:
            e = obtener(db, ident)
            print(linea(e) + (f" · origen: {e['origen']}" if e["origen"] else ""))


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
    db = abrir(exigir_base(), escribir=True)
    with db:
        previas = [(e, claves(e["texto"])) for e in db.execute("select * from entradas where estado = 'vigente'")]
        avisos = []
        for d in nuevas:
            ident = uuid.uuid4().hex[:8]
            for vieja in d["reemplaza"]:
                obtener(db, vieja)
                db.execute("update entradas set estado='reemplazada', reemplazada_por=?, fija=0, actualizada=? where id=?", (ident, ahora(), vieja))
            db.execute("insert into entradas(id,tipo,texto,tema,autor,fecha,fija,actualizada) values(?,?,?,?,?,?,?,?)",
                       (ident, d["tipo"], d["texto"], d["tema"], d["autor"], d["fecha"] or hoy(), d["fija"], ahora()))
            avisos.append(f"#{ident} guardada: {recortar(d['texto'], 70)}")
            propias = claves(d["texto"])
            cerca = sorted(((parecido(propias, c), e) for e, c in previas if e["id"] not in d["reemplaza"]), key=lambda x: -x[0])[:2]
            avisos.extend(f"   parecida: {linea(e, 220)}" for p, e in cerca if p >= 0.3)
        if any(d["fija"] for d in nuevas) and peso_fijas(db) > TOPE_FIJAS:
            raise Falla(f"Las fijas pasarían de {TOPE_FIJAS // 1024} KB. No se guardó nada: soltá alguna (`soltar <id>`) o anotá sin {{fija}}.")
    db.close()
    print("\n".join(avisos))
    if any("parecida:" in x for x in avisos):
        print("Si la nueva deja sin efecto a una parecida: hdm.py reemplazar <vieja> <nueva>")


def cmd_reemplazar(a):
    db = abrir(exigir_base(), escribir=True)
    with db:
        vieja, nueva = obtener(db, a.vieja), obtener(db, a.nueva)
        if vieja["id"] == nueva["id"]:
            raise Falla("Una entrada no se reemplaza a sí misma")
        db.execute("update entradas set estado='reemplazada', reemplazada_por=?, fija=0, actualizada=? where id=?", (nueva["id"], ahora(), vieja["id"]))
    db.close()
    print(f"#{vieja['id']} reemplazada por #{nueva['id']}")


def cmd_retirar(a):
    db = abrir(exigir_base(), escribir=True)
    with db:
        for ident in a.ids:
            db.execute("update entradas set estado='retirada', fija=0, actualizada=? where id=?", (ahora(), obtener(db, ident)["id"]))
    db.close()
    print(f"Retiradas: {len(a.ids)}")


def cmd_fijar(a):
    valor = 1 if a.comando == "fijar" else 0
    db = abrir(exigir_base(), escribir=True)
    with db:
        for ident in a.ids:
            e = obtener(db, ident)
            if valor and e["estado"] != "vigente":
                raise Falla(f"#{e['id']} no está vigente")
            db.execute("update entradas set fija=?, actualizada=? where id=?", (valor, ahora(), e["id"]))
        peso = peso_fijas(db)
        if valor and peso > TOPE_FIJAS:
            raise Falla(f"Las fijas pasarían a {peso / 1024:.1f} KB, con tope de {TOPE_FIJAS // 1024}. No se cambió nada.")
    db.close()
    print(f"Fijas: {peso / 1024:.1f} de {TOPE_FIJAS // 1024} KB")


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
    db = abrir(exigir_base(), escribir=True)
    with db:
        db.execute("insert into documentos(ruta,texto,estado,actualizado) values(?,?,?,?) on conflict(ruta) do update set "
                   "texto=excluded.texto, estado=case when excluded.estado='' then estado else excluded.estado end, actualizado=excluded.actualizado",
                   (ruta, texto, a.estado or "", ahora()))
    db.close()
    print(f"Guardado: {ruta}")


def cmd_leer(a):
    base, ruta = exigir_base(), normalizar_ruta(a.ruta)
    with abrir(base) as db:
        d = db.execute("select texto from documentos where ruta = ?", (ruta,)).fetchone()
        if d:
            print(d["texto"])
            return
    historico = base.with_name(NOMBRE_ARCHIVO)
    if historico.is_file():
        with abrir(historico) as db:
            f = db.execute("select contenido from archivos where ruta = ?", (ruta + ".md",)).fetchone()
            if f:
                print(zlib.decompress(f["contenido"]).decode("utf-8", "replace"))
                return
            cerca = [x[0] for x in db.execute("select ruta from archivos where ruta like ? limit 8", (f"%{ruta.split('/')[-1]}%",))]
            if cerca:
                raise Falla("No existe. Parecidos: " + ", ".join(cerca))
    raise Falla(f"No existe el documento {ruta}")


def cmd_pedidos(a):
    with abrir(exigir_base()) as db:
        pedidos = db.execute("select ruta, estado, texto from documentos where ruta like 'pedidos/%'").fetchall()
        for d in sorted(pedidos, key=lambda d: re.search(r"20\d\d-.*|$", d["ruta"]).group(0), reverse=True)[: a.n]:
            pedido = re.search(r"(?m)^\*\*Pedido\*\*:\s*(.+)$", d["texto"])
            print(f"{d['ruta']} [{d['estado'] or 'sin estado'}] {recortar(pedido.group(1), 140) if pedido else ''}")


def cmd_sinonimos(a):
    db = abrir(exigir_base(), escribir=bool(a.palabras))
    if a.palabras:
        if len(a.palabras) < 2:
            raise Falla("Van dos palabras o más")
        palabras = sorted({llano(p) for p in a.palabras})
        with db:
            grupo = hashlib.sha1(" ".join(palabras).encode()).hexdigest()[:8]
            db.executemany("insert or ignore into sinonimos values(?,?)", ((grupo, p) for p in palabras))
    grupos = {}
    for f in db.execute("select grupo, palabra from sinonimos order by palabra"):
        grupos.setdefault(f["grupo"], []).append(f["palabra"])
    db.close()
    print("\n".join(" = ".join(g) for g in grupos.values()) or "Sin sinónimos")


def fusionar(base, otra):
    destino, fuente = abrir(base, escribir=True), abrir(otra)
    sumadas = cambiadas = 0
    with destino:
        for e in fuente.execute("select * from entradas"):
            mia = destino.execute("select * from entradas where id = ?", (e["id"],)).fetchone()
            if mia is None:
                sumadas += 1
            elif tuple(mia) == tuple(e):
                continue
            elif (mia["estado"] != "vigente", mia["actualizada"]) >= (e["estado"] != "vigente", e["actualizada"]):
                continue
            else:
                cambiadas += 1
            destino.execute(f"insert or replace into entradas({','.join(e.keys())}) values({','.join('?' * len(e.keys()))})", tuple(e))
        for d in fuente.execute("select * from documentos"):
            mio = destino.execute("select actualizado from documentos where ruta = ?", (d["ruta"],)).fetchone()
            if mio is None or mio["actualizado"] < d["actualizado"]:
                destino.execute("insert or replace into documentos(ruta,texto,estado,actualizado) values(?,?,?,?)",
                                (d["ruta"], d["texto"], d["estado"], d["actualizado"]))
                cambiadas += mio is not None
                sumadas += mio is None
        destino.executemany("insert or ignore into sinonimos values(?,?)", [tuple(s) for s in fuente.execute("select grupo, palabra from sinonimos")])
        fijas = peso_fijas(destino)
    destino.close()
    fuente.close()
    return sumadas, cambiadas, fijas


def cmd_fusionar(a):
    base = exigir_base()
    if bool(a.otra) == a.git:
        raise Falla("Va una base o --git, no las dos cosas")
    if a.otra:
        if not Path(a.otra).is_file():
            raise Falla(f"No existe {a.otra}")
        sumadas, cambiadas, fijas = fusionar(base, a.otra)
    else:
        mia, suya = (git(base.parent, "show", f":{n}:./{base.name}", binario=True) for n in (2, 3))
        if mia is None or suya is None:
            raise Falla("La base no está en conflicto")
        with tempfile.TemporaryDirectory() as carpeta:
            nueva, otra = Path(carpeta, "mia.db"), Path(carpeta, "suya.db")
            nueva.write_bytes(mia)
            otra.write_bytes(suya)
            sumadas, cambiadas, fijas = fusionar(nueva, otra)
            shutil.copyfile(nueva, base)
    print(f"Fusionada: {sumadas} sumadas, {cambiadas} actualizadas." + (f" Seguí con: git add {base}" if a.git else ""))
    if fijas > TOPE_FIJAS:
        print(f"Las fijas quedaron en {fijas / 1024:.1f} KB: soltá algunas.")


def cmd_revisar(_):
    base = exigir_base()
    proyecto = base.parent.parent
    with abrir(base) as db:
        vigentes = db.execute("select * from entradas where estado = 'vigente'").fetchall()
        print(f"Fijas: {peso_fijas(db) / 1024:.1f} de {TOPE_FIJAS // 1024} KB")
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


def cmd_respaldar(_):
    base = exigir_base()
    if versionada(base):
        print("No hace falta: la base está en git")
        return
    proyecto = base.parent.parent
    marca = hashlib.sha1(str(proyecto).lower().encode()).hexdigest()[:6]
    carpeta = Path.home() / ".hiper-driven-memory" / f"{proyecto.name}-{marca}"
    carpeta.mkdir(parents=True, exist_ok=True)
    origen, copia = abrir(base), sqlite3.connect(carpeta / f"{hoy()}.db")
    origen.backup(copia)
    copia.close()
    origen.close()
    historico = base.with_name(NOMBRE_ARCHIVO)
    if historico.is_file() and not (carpeta / NOMBRE_ARCHIVO).is_file():
        shutil.copyfile(historico, carpeta / NOMBRE_ARCHIVO)
    for vieja in sorted(carpeta.glob("20*.db"))[:-5]:
        vieja.unlink()
    print(f"Copia en {carpeta}")


def cmd_exportar(a):
    base, carpeta = exigir_base(), Path(a.carpeta)
    if carpeta.exists() and any(carpeta.iterdir()):
        raise Falla("La carpeta tiene que estar vacía")
    carpeta.mkdir(parents=True, exist_ok=True)
    with abrir(base) as db:
        Path(carpeta, "memoria.md").write_text(
            "\n".join("- " + linea(e) for e in db.execute("select * from entradas order by estado desc, fija desc, tema, fecha, id")) + "\n", encoding="utf-8")
        for d in db.execute("select ruta, texto from documentos"):
            destino = carpeta / "documentos" / f"{d['ruta']}.md"
            destino.parent.mkdir(parents=True, exist_ok=True)
            destino.write_text(d["texto"] + "\n", encoding="utf-8")
    historico = base.with_name(NOMBRE_ARCHIVO)
    if historico.is_file():
        with abrir(historico) as db:
            for f in db.execute("select ruta, contenido from archivos"):
                destino = carpeta / "archivo" / f["ruta"]
                destino.parent.mkdir(parents=True, exist_ok=True)
                destino.write_bytes(zlib.decompress(f["contenido"]))
    print(f"Exportada en {carpeta}")


def argumentos():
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
    q = s.add_parser("fusionar")
    q.add_argument("otra", nargs="?")
    q.add_argument("--git", action="store_true")
    q.set_defaults(f=cmd_fusionar)
    q = s.add_parser("exportar")
    q.add_argument("carpeta")
    q.set_defaults(f=cmd_exportar)
    return p.parse_args()


def main():
    for flujo in (sys.stdin, sys.stdout, sys.stderr):
        flujo.reconfigure(encoding="utf-8", errors="replace")
    a = argumentos()
    try:
        a.f(a)
    except Falla as e:
        print(e, file=sys.stderr)
        sys.exit(e.codigo)
    except sqlite3.DatabaseError as e:
        print(f"ERROR en la base: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
