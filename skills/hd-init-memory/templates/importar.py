#!/usr/bin/env python3
"""Crea la Hiper-Driven-Memory de un proyecto a partir de sus .md. Lo usa hd-init-memory.

  importar.py plan <raíz> [--incluir <ruta.md>]... [--excluir <patrón>]...    no cambia nada
  importar.py crear <raíz> [mismas opciones]                                  crea las bases; no borra nada
  importar.py indice <raíz>                                                   entradas candidatas a fijas
  importar.py verificar <raíz>                                                compara las bases con los .md
  importar.py borrar <raíz> --confirmado [--otros]                            borra lo importado y verificado
"""
import argparse
import collections
import fnmatch
import hashlib
import os
import re
import sqlite3
import sys
import zlib
from pathlib import Path

sys.dont_write_bytecode = True
AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[1] / "hd" / "templates"))
try:
    import hdm
except ImportError:
    sys.exit("Falta la skill hd al lado de esta: hd/templates/hdm.py")

SALTEAR = {"node_modules", ".git", ".venv", "venv", "dist", "build", ".next", "__pycache__", "graphify-out", "vendor",
           "site-packages", ".claude", ".agents", ".codex", ".cursor", ".trae", "skills", "target", "coverage"}
NUNCA = {"claude.md", "agents.md", "readme.md", "changelog.md", "contributing.md", "license.md", "skill.md"}
CANDIDATO = re.compile(r"(memor(y|ia)|brief|experienc|aprendiz|leccion|learning|lessons|decisi[oó]n|handoff|bitacora|\bfacts\b)", re.I)
ESQUEMA_ARCHIVO = "create table archivos(ruta text primary key, clase text not null, sha text not null, contenido blob not null)"


def ruta_logica(rel):
    partes = rel.split("/")
    if ".hd" in partes:
        partes.remove(".hd")
    return "/".join(partes)


def clasificar(rel):
    partes = rel.split("/")
    if ".hd" not in partes:
        return "memoria"
    dentro = partes[partes.index(".hd") + 1:]
    camino = "/".join(dentro)
    if camino == "memory.md" or dentro[0] == "memory":
        return "memoria"
    if dentro[0] == "fast" and (dentro[-1] == "registro.md" or (len(dentro) == 2 and dentro[-1] != "index.md")):
        return "pedido"
    if "briefs" in dentro:
        return "brief"
    if any(p.startswith("report") for p in dentro):
        return "reporte"
    return "otro"


def recorrer(raiz, incluir, excluir):
    docs, otros, candidatos = [], [], []
    incluir = {str(Path(i)).replace(os.sep, "/") for i in incluir}
    for carpeta, subs, archivos in os.walk(raiz):
        rel_c = os.path.relpath(carpeta, raiz).replace(os.sep, "/")
        en_hd = ".hd" in rel_c.split("/")
        subs[:] = [s for s in subs if s != ".git" and (en_hd or s not in SALTEAR) and not os.path.islink(os.path.join(carpeta, s))]
        for nombre in archivos:
            rel = nombre if rel_c == "." else f"{rel_c}/{nombre}"
            if nombre.startswith(("hiper-driven-memory.db", "hiper-driven-memory-archivo.db")):
                continue
            if any(fnmatch.fnmatch(rel, e) for e in excluir):
                continue
            es_md = nombre.lower().endswith(".md")
            if en_hd:
                (docs if es_md else otros).append(rel)
            elif es_md and rel in incluir:
                docs.append(rel)
            elif es_md and nombre.lower() not in NUNCA and CANDIDATO.search(rel):
                candidatos.append(rel)
    faltan = incluir - set(docs)
    if faltan:
        raise hdm.Falla("No existe o no es un .md: " + ", ".join(sorted(faltan)))
    return sorted(docs), sorted(otros), sorted(candidatos)


def repos(raiz):
    if (raiz / ".git").exists():
        return [raiz]
    return sorted(p for p in raiz.iterdir() if p.is_dir() and (p / ".git").exists())


def sin_respaldo(raiz, rutas):
    """Rutas que git no puede recuperar: sin commitear o modificadas."""
    seguros = set()
    for repo in repos(raiz):
        prefijo = "" if repo == raiz else repo.name + "/"
        listado = hdm.git(repo, "-c", "core.quotepath=off", "ls-files") or ""
        tocados = hdm.git(repo, "-c", "core.quotepath=off", "diff", "--name-only", "HEAD") or ""
        seguros |= {prefijo + r for r in set(listado.splitlines()) - set(tocados.splitlines())}
    return [r for r in rutas if r not in seguros]


def leer(raiz, rel):
    return (raiz / rel).read_bytes()


def bloques(texto):
    """(línea, título, texto) de cada viñeta, con sus renglones de continuación."""
    titulo, actual, inicio = "", [], 0
    cerco = False
    for n, renglon in enumerate(texto.splitlines(), 1):
        if renglon.lstrip().startswith("```"):
            cerco = not cerco
        encabezado = not cerco and re.match(r"#{1,6}\s+(.+)", renglon)
        vineta = not cerco and re.match(r"[-*] \S", renglon)
        if encabezado or vineta or (actual and not renglon.strip()):
            if actual:
                yield inicio, titulo, "\n".join(actual)
            actual = []
        if encabezado:
            titulo = encabezado.group(1).strip()
        elif vineta:
            actual, inicio = [renglon], n
        elif actual:
            actual.append(renglon.strip())
    if actual:
        yield inicio, titulo, "\n".join(actual)


def extraer(rel, texto):
    for n, titulo, crudo in bloques(texto):
        cuerpo = re.sub(r"\s*\n\s*", " ", crudo).strip()
        datos = hdm.interpretar(cuerpo)
        if datos and datos["tipo"] not in hdm.TIPOS:
            datos = None
        if not datos:
            fechada = re.match(r"[-*] (20\d\d-\d\d-\d\d)\s*[—:-]+\s*(.+)", cuerpo)
            if not fechada:
                continue
            datos = {"tipo": "hecho", "texto": fechada.group(2), "autor": "", "fecha": fechada.group(1), "tema": ""}
        fecha_titulo = re.search(r"20\d\d-\d\d-\d\d", titulo)
        datos["fecha"] = datos["fecha"] or (fecha_titulo.group(0) if fecha_titulo else "")
        datos["tema"] = re.sub(r"\s*\[?\(?20\d\d-\d\d-\d\d\)?\]?\s*", " ", titulo).strip(" —-")
        datos["origen"] = f"{ruta_logica(rel)}:{n}"
        datos["id"] = hashlib.sha1(f"{datos['origen']}|{cuerpo}".encode()).hexdigest()[:8]
        yield datos


def tapar(texto):
    return hdm.SECRETOS.subn("[SECRETO QUITADO]", texto)


def enlazar(entradas):
    """Cambia 'memory/x.md:120, :340' por los ids de esas entradas."""
    por_origen = {e["origen"]: e["id"] for e in entradas}

    def de(e):
        carpeta = e["origen"].rsplit(":", 1)[0]
        prefijo = carpeta[: carpeta.index("memory")] if "memory" in carpeta else ""

        def cambio(m):
            archivo = m.group(1) if m.group(1).startswith("memory") else "memory/" + m.group(1)
            ids = [por_origen.get(f"{prefijo}{archivo}:{n}") for n in re.findall(r":(\d+)", m.group(0)[len(m.group(1)):])]
            return ", ".join(f"#{i}" for i in ids) if ids and all(ids) else m.group(0)

        return re.sub(r"((?:memory/)?[\w-]+\.md):\d+(?:(?:, | y )`?:\d+)*", cambio, e["texto"])

    for e in entradas:
        e["texto"] = de(e)


def bases(raiz):
    return raiz / ".hd" / hdm.NOMBRE, raiz / ".hd" / hdm.NOMBRE_ARCHIVO


def kb(n):
    return f"{n / 1024:.0f} KB" if n < 1024 * 1024 else f"{n / 1024 / 1024:.1f} MB"


def validar_raiz(texto):
    raiz = Path(texto).resolve()
    if not raiz.is_dir():
        raise hdm.Falla(f"No existe {raiz}")
    if raiz == Path.home().resolve() or raiz == raiz.parent:
        raise hdm.Falla("La raíz tiene que ser la carpeta de un proyecto, no la carpeta personal ni el disco")
    return raiz


def cmd_plan(a, raiz):
    base, _ = bases(raiz)
    docs, otros, candidatos = recorrer(raiz, a.incluir, a.excluir)
    print(f"Raíz: {raiz}")
    lista = repos(raiz)
    if lista == [raiz]:
        print("La raíz es un repo: las bases quedan versionadas")
        if hdm.git(raiz, "check-ignore", "-q", f".hd/{hdm.NOMBRE}") is not None:
            print(f"OJO: .gitignore ignora .hd/{hdm.NOMBRE}; hay que habilitarla para que viaje con el repo")
    else:
        print(f"La raíz no es un repo: las bases quedan solo en esta PC. Repos adentro: {', '.join(r.name for r in lista) or 'ninguno'}")
    encima = hdm.buscar_base(raiz)
    if encima:
        print(f"YA EXISTE una base: {encima}")
    grupos, entradas, secretos = collections.defaultdict(list), 0, []
    for rel in docs:
        texto = leer(raiz, rel).decode("utf-8", "replace")
        clase = clasificar(rel)
        grupos[clase].append((raiz / rel).stat().st_size)
        if clase == "memoria":
            entradas += sum(1 for _ in extraer(rel, texto))
        secretos += [f"{rel}:{n}" for n, r in enumerate(texto.splitlines(), 1) if hdm.SECRETOS.search(r)]
    print(f"\nSe importan y después se borran: {len(docs)} .md, {kb(sum(map(sum, grupos.values())))}")
    for clase, t in sorted(grupos.items()):
        print(f"  {clase}: {len(t)} archivos, {kb(sum(t))}" + (f", {entradas} entradas" if clase == "memoria" else ""))
    print(f"  sin copia en git: {len(sin_respaldo(raiz, docs))} (quedan enteros en la base)")
    if otros:
        ext = collections.Counter(Path(o).suffix or Path(o).name for o in otros)
        sueltos = sin_respaldo(raiz, otros)
        print(f"\nNo se importan, quedan en .hd salvo que el humano pida borrarlos: {len(otros)} archivos, {kb(sum((raiz / o).stat().st_size for o in otros))}")
        print("  " + ", ".join(f"{e} {n}" for e, n in ext.most_common(10)))
        print(f"  sin copia en git, borrarlos es definitivo: {len(sueltos)}")
    if candidatos:
        print("\nFuera de .hd, podrían ser memoria (solo entran con --incluir):")
        print("\n".join(f"  {c}" for c in candidatos[:30]))
    if secretos:
        print(f"\nPosibles claves o contraseñas: {len(secretos)} renglones. Se tapan al importar:")
        print("\n".join(f"  {s}" for s in secretos[:20]))
    referencias = buscar_referencias(raiz, docs)
    if referencias:
        print(f"\nArchivos que nombran lo que se va a borrar ({len(referencias)}); hay que actualizarlos:")
        print("\n".join(f"  {r}: {n} menciones" for r, n in referencias[:20]))


def buscar_referencias(raiz, docs):
    externos = [d for d in docs if ".hd" not in d.split("/")]
    patron = re.compile("|".join([r"\.hd/[\w./-]+"] + [re.escape(e) for e in externos]))
    salida = []
    for carpeta, subs, archivos in os.walk(raiz):
        subs[:] = [s for s in subs if s != ".hd" and (s not in SALTEAR or s in (".claude", ".agents"))
                   and not (Path(carpeta).name == "skills" and s in ("hd", "hd-suite-test", "hd-init-memory"))]
        for nombre in archivos:
            if not nombre.lower().endswith((".md", ".yml", ".yaml", ".toml", ".sh", "ignore")) and nombre != "Makefile":
                continue
            rel = os.path.relpath(os.path.join(carpeta, nombre), raiz).replace(os.sep, "/")
            if rel in docs:
                continue
            n = len(patron.findall((raiz / rel).read_text(encoding="utf-8", errors="replace")))
            if n:
                salida.append((rel, n))
    return sorted(salida, key=lambda x: -x[1])


def cmd_crear(a, raiz):
    base, archivo = bases(raiz)
    if base.exists() or archivo.exists():
        raise hdm.Falla(f"Ya existe una base en {base.parent}. No se tocó nada.")
    docs, _, _ = recorrer(raiz, a.incluir, a.excluir)
    base.parent.mkdir(exist_ok=True)
    tmp, tmp_archivo = base.with_suffix(".tmp"), archivo.with_suffix(".tmp")
    for t in (tmp, tmp_archivo):
        t.unlink(missing_ok=True)
    db, hist = sqlite3.connect(tmp), sqlite3.connect(tmp_archivo)
    entradas, tapados = [], 0
    try:
        db.executescript(hdm.ESQUEMA)
        hist.execute(ESQUEMA_ARCHIVO)
        for rel in docs:
            crudo = leer(raiz, rel)
            texto = crudo.decode("utf-8", "replace")
            limpio, n = tapar(texto)
            tapados += n
            clase, ruta = clasificar(rel), ruta_logica(rel)
            hist.execute("insert into archivos values(?,?,?,?)",
                         (ruta, clase, hashlib.sha256(crudo).hexdigest(), zlib.compress(limpio.encode() if n else crudo, 9)))
            if clase == "memoria":
                entradas += extraer(rel, limpio)
            elif clase == "pedido":
                camino = ruta[:-3].removesuffix("/registro")
                nombre = camino.replace("fast/", "", 1) if camino.startswith("fast/") else camino.replace("/fast/", "-", 1)
                db.execute("insert into documentos values(?,?,?,?)", (f"pedidos/{nombre}", limpio, "listo", hdm.ahora()))
            elif ruta.endswith("suite/estado.md"):
                db.execute("insert into documentos values(?,?,?,?)", (ruta[:-3], limpio, "", hdm.ahora()))
        enlazar(entradas)
        db.executemany("insert into entradas(id,tipo,texto,tema,autor,fecha,origen,actualizada) values(?,?,?,?,?,?,?,?)",
                       [(e["id"], e["tipo"], e["texto"], e["tema"], e["autor"], e["fecha"], e["origen"], hdm.ahora()) for e in entradas])
        db.executemany("insert into meta values(?,?)", [("version", "1"), ("proyecto", raiz.name), ("creada", hdm.hoy())])
        for c in (db, hist):
            c.commit()
            c.execute("vacuum")
    except BaseException:
        db.close()
        hist.close()
        tmp.unlink(missing_ok=True)
        tmp_archivo.unlink(missing_ok=True)
        raise
    db.close()
    hist.close()
    tmp.replace(base)
    if docs:
        tmp_archivo.replace(archivo)
    else:
        tmp_archivo.unlink()
    print(f"Creada: {base} ({kb(base.stat().st_size)}), {len(entradas)} entradas")
    if docs:
        print(f"Archivo histórico: {archivo} ({kb(archivo.stat().st_size)}), {len(docs)} documentos enteros")
    if tapados:
        print(f"Claves o contraseñas tapadas: {tapados}")
    cmd_verificar(a, raiz)


def cmd_indice(_, raiz):
    with hdm.abrir(bases(raiz)[0]) as db:
        for e in db.execute("select * from entradas where estado = 'vigente' and (origen like 'memory.md:%' or origen like '%/memory.md:%') "
                            "order by origen"):
            print(hdm.linea(e, 260))


def comparar(raiz):
    base, archivo = bases(raiz)
    if not base.is_file():
        raise hdm.Falla("No hay base para verificar")
    iguales, distintos, ausentes, esperadas = [], [], 0, 0
    if not archivo.is_file():
        return iguales, distintos, ausentes, 0, 0
    with hdm.abrir(archivo) as db:
        filas = {f["ruta"]: f for f in db.execute("select * from archivos")}
    presentes = {}
    for carpeta, subs, archivos in os.walk(raiz):
        subs[:] = [s for s in subs if s not in (".git", "node_modules")]
        for nombre in archivos:
            if nombre.lower().endswith(".md"):
                rel = os.path.relpath(os.path.join(carpeta, nombre), raiz).replace(os.sep, "/")
                if ruta_logica(rel) in filas:
                    presentes[ruta_logica(rel)] = rel
    for ruta, f in filas.items():
        rel = presentes.get(ruta)
        guardado = zlib.decompress(f["contenido"])
        if f["clase"] == "memoria":
            esperadas += sum(1 for _ in extraer(ruta, guardado.decode("utf-8", "replace")))
        if not rel:
            ausentes += 1
            continue
        crudo = leer(raiz, rel)
        mismo = hashlib.sha256(crudo).hexdigest() == f["sha"]
        entero = guardado == crudo or guardado == tapar(crudo.decode("utf-8", "replace"))[0].encode()
        (iguales if mismo and entero else distintos).append(rel)
    with hdm.abrir(base) as db:
        guardadas = db.execute("select count(*) from entradas where origen <> ''").fetchone()[0]
    return iguales, distintos, ausentes, esperadas, guardadas


def cmd_verificar(_, raiz):
    iguales, distintos, ausentes, esperadas, guardadas = comparar(raiz)
    print(f"Verificados: {len(iguales)} idénticos, {len(distintos)} distintos, {ausentes} ya no están en el disco · entradas {guardadas} de {esperadas}")
    if distintos:
        print("Cambiaron después de importar (no se borran):\n" + "\n".join(f"  {d}" for d in distintos[:20]))
    if guardadas != esperadas:
        raise hdm.Falla("VERIFICACIÓN FALLIDA: faltan entradas. No borres nada.")


def cmd_borrar(a, raiz):
    if not a.confirmado:
        raise hdm.Falla("Falta --confirmado: solo con el OK explícito del humano", 3)
    iguales, distintos, _, esperadas, guardadas = comparar(raiz)
    if guardadas != esperadas:
        raise hdm.Falla("VERIFICACIÓN FALLIDA: no se borró nada")
    _, otros, _ = recorrer(raiz, [], [])
    a_borrar = iguales + (otros if a.otros else [])
    for rel in a_borrar:
        (raiz / rel).unlink()
    carpetas = {p for rel in a_borrar for p in (raiz / rel).parents if raiz in p.parents}
    carpetas |= {Path(c) for hd in {p for p in carpetas if p.name == ".hd"} for c, _, _ in os.walk(hd)}
    for carpeta in sorted(carpetas, key=lambda p: -len(p.parts)):
        if carpeta.is_dir() and not any(carpeta.iterdir()):
            carpeta.rmdir()
    print(f"Borrados: {len(iguales)} .md importados" + (f" y {len(otros)} archivos más de .hd" if a.otros else ""))
    if distintos:
        print(f"Quedaron {len(distintos)} .md que cambiaron después de importar")
    if not a.otros and otros:
        print(f"Quedaron {len(otros)} archivos que no son .md")


def main():
    for flujo in (sys.stdout, sys.stderr):
        flujo.reconfigure(encoding="utf-8", errors="replace")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="comando", required=True)
    for nombre, f in (("plan", cmd_plan), ("crear", cmd_crear), ("indice", cmd_indice), ("verificar", cmd_verificar), ("borrar", cmd_borrar)):
        q = s.add_parser(nombre)
        q.add_argument("raiz")
        q.set_defaults(f=f)
        if nombre in ("plan", "crear"):
            q.add_argument("--incluir", action="append", default=[])
            q.add_argument("--excluir", action="append", default=[])
        if nombre == "borrar":
            q.add_argument("--confirmado", action="store_true")
            q.add_argument("--otros", action="store_true")
    a = p.parse_args()
    try:
        a.f(a, validar_raiz(a.raiz))
    except hdm.Falla as e:
        print(e, file=sys.stderr)
        sys.exit(e.codigo)


if __name__ == "__main__":
    main()
