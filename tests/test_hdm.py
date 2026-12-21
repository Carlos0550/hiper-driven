import json
import sqlite3
import sys
import unittest

from apoyo import HDM, IMPORTAR, Temporal, correr, git

ESQUEMA_VIEJO = """
create table meta(clave text primary key, valor text not null);
create table entradas(
  id text primary key, tipo text not null, texto text not null, tema text not null default '',
  autor text not null default '', fecha text not null default '', fija integer not null default 0,
  estado text not null default 'vigente', reemplazada_por text not null default '',
  origen text not null default '', actualizada text not null);
create table documentos(ruta text primary key, texto text not null, estado text not null default '', actualizado text not null);
create table sinonimos(grupo text not null, palabra text not null, primary key(grupo, palabra));
"""


class Base(Temporal):
    def setUp(self):
        super().setUp()
        self.proyecto = self.repo("proyecto")
        r = correr([sys.executable, str(IMPORTAR), "crear", str(self.proyecto)], self.proyecto)
        self.assertEqual(r.returncode, 0, r.stderr)

    def hdm(self, *args, entrada=None, cwd=None):
        return correr([sys.executable, str(HDM), *args], cwd or self.proyecto, entrada=entrada)

    def anotar(self, texto, **kw):
        r = self.hdm("anotar", entrada=texto, **kw)
        self.assertEqual(r.returncode, 0, r.stderr)
        return [l.split()[0].lstrip("#") for l in r.stdout.splitlines() if " guardada:" in l]


class Memoria(Base):
    def test_anota_y_encuentra_por_palabra_y_por_sinonimo(self):
        self.anotar("- [regla] Los reembolsos los aprueba un admin — humano {fija}\n- [hecho] El IVA vive en iva.py — fuente: iva.py:1\n")
        self.assertIn("reembolsos", self.hdm("contexto").stdout)
        self.assertNotIn("IVA", self.hdm("contexto").stdout)
        self.assertIn("IVA", self.hdm("buscar", "iva").stdout)
        self.hdm("sinonimos", "reembolso", "refund")
        self.assertIn("reembolsos", self.hdm("buscar", "refund").stdout)

    def test_reemplazar_y_retirar_dejan_de_aparecer_pero_no_se_borran(self):
        vieja, otra = self.anotar("- [decidido] El runner es jest — humano\n- [hecho] La API usa express — fuente: api.js:1\n")
        nueva, = self.anotar(f"- [decidido] El runner es vitest — humano {{reemplaza: {vieja}}}\n")
        self.hdm("retirar", otra)
        buscado = self.hdm("buscar", "runner", "express").stdout
        self.assertIn(nueva, buscado)
        self.assertNotIn(vieja, buscado)
        self.assertNotIn(otra, buscado)
        self.assertIn(f"reemplazada por #{nueva}", self.hdm("buscar", "runner", "--todo").stdout)
        self.assertIn(vieja, (self.proyecto / ".hd" / "memoria.jsonl").read_text(encoding="utf-8"))

    def test_las_fijas_no_pasan_el_tope_y_no_se_guarda_nada(self):
        memoria = self.proyecto / ".hd" / "memoria.jsonl"
        antes = memoria.read_text(encoding="utf-8")
        largas = "".join(f"- [regla] {'x' * 900} {n} — humano {{fija}}\n" for n in range(10))
        r = self.hdm("anotar", entrada=largas)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("8 KB", r.stderr)
        self.assertEqual(memoria.read_text(encoding="utf-8"), antes)

    def test_rechaza_secretos_en_entradas_y_documentos(self):
        r = self.hdm("anotar", entrada="- [hecho] la clave es sk_live_abcdefghijklmnop — humano\n")
        self.assertEqual(r.returncode, 3)
        r = self.hdm("guardar", "pedidos/2026-12-01-1000-x", entrada="token ghp_" + "a" * 36)
        self.assertEqual(r.returncode, 3)

    def test_un_documento_sin_estado_conserva_el_anterior(self):
        self.hdm("guardar", "pedidos/2026-12-01-1000-x", "--estado", "en-curso", entrada="**Pedido**: uno\n")
        self.hdm("guardar", "pedidos/2026-12-01-1000-x", entrada="**Pedido**: uno, completo\n")
        salida = self.hdm("pedidos").stdout
        self.assertIn("[en-curso] uno, completo", salida)

    def test_dos_ramas_que_anotan_a_la_vez_se_mergean_sin_conflicto(self):
        git(self.proyecto, "add", ".hd")
        git(self.proyecto, "commit", "-q", "-m", "memoria")
        comun, = self.anotar("- [decidido] Se exporta en CSV — humano\n")
        git(self.proyecto, "commit", "-q", "-am", "base")
        git(self.proyecto, "switch", "-q", "-c", "a")
        self.anotar("- [regla] Solo admins exportan — humano\n")
        git(self.proyecto, "commit", "-q", "-am", "a")
        git(self.proyecto, "switch", "-q", "dev")
        git(self.proyecto, "switch", "-q", "-c", "b")
        self.anotar(f"- [decidido] Se exporta en XLSX — humano {{reemplaza: {comun}}}\n")
        git(self.proyecto, "commit", "-q", "-am", "b")
        git(self.proyecto, "switch", "-q", "dev")
        git(self.proyecto, "merge", "-q", "--no-edit", "a")
        git(self.proyecto, "merge", "-q", "--no-edit", "b")
        buscado = self.hdm("buscar", "exporta", "admins").stdout
        self.assertIn("Solo admins", buscado)
        self.assertIn("XLSX", buscado)
        self.assertNotIn("CSV", buscado)

    def test_tras_el_merge_gana_la_version_mas_nueva_aunque_quede_antes_en_el_archivo(self):
        self.hdm("guardar", "suite/estado", entrada="original")
        git(self.proyecto, "add", ".hd")
        git(self.proyecto, "commit", "-q", "-m", "memoria")
        git(self.proyecto, "switch", "-q", "-c", "b")
        self.hdm("guardar", "suite/estado", entrada="vieja")
        git(self.proyecto, "commit", "-q", "-am", "b")
        git(self.proyecto, "switch", "-q", "dev")
        git(self.proyecto, "switch", "-q", "-c", "a")
        self.hdm("guardar", "suite/estado", entrada="nueva")
        git(self.proyecto, "commit", "-q", "-am", "a")
        git(self.proyecto, "switch", "-q", "dev")
        git(self.proyecto, "merge", "-q", "--no-edit", "a")
        git(self.proyecto, "merge", "-q", "--no-edit", "b")
        renglones = (self.proyecto / ".hd" / "documentos.jsonl").read_text(encoding="utf-8").splitlines()
        self.assertIn("vieja", renglones[-1])
        self.assertEqual(self.hdm("leer", "suite/estado").stdout.strip(), "nueva")

    def test_compactar_saca_lo_dado_de_baja_y_conserva_lo_vigente(self):
        ids = self.anotar("- [hecho] uno — fuente: a.py:1\n- [hecho] dos — fuente: b.py:1\n- [hecho] tres — fuente: c.py:1\n")
        self.hdm("retirar", ids[0], ids[1])
        self.hdm("guardar", "pedidos/2026-12-01-1000-x", "--estado", "listo", entrada="v1")
        self.hdm("guardar", "pedidos/2026-12-01-1000-x", entrada="v2")
        r = self.hdm("compactar")
        self.assertEqual(r.returncode, 0, r.stderr)
        texto = (self.proyecto / ".hd" / "memoria.jsonl").read_text(encoding="utf-8")
        self.assertNotIn(ids[0], texto)
        self.assertIn(ids[2], texto)
        self.assertEqual(len((self.proyecto / ".hd" / "documentos.jsonl").read_text(encoding="utf-8").splitlines()), 1)
        self.assertIn("v2", self.hdm("leer", "pedidos/2026-12-01-1000-x").stdout)
        self.assertIn("[listo]", self.hdm("pedidos").stdout)

    def test_compactar_se_niega_con_pedidos_abiertos(self):
        self.hdm("guardar", "pedidos/2026-12-01-1000-x", "--estado", "en-curso", entrada="x")
        r = self.hdm("compactar")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("sin cerrar", r.stderr)

    def test_stats_resume_metricas_y_marca_posibles_escapes(self):
        sha = self.commit(self.proyecto, "src/a.py", "x = 1\n", "feat: a")
        self.commit(self.proyecto, "src/a.py", "x = 2\n", "fix: a se rompía")
        registro = (f"**Pedido**: a\n**Métricas**: inicio=2026-12-01T10:00; fin=2026-12-01T10:30; tamaño=normal; modo=default; "
                    f"rondas=1; preguntas=3; correcciones=1; mutaciones=4/5; ci_rojos=0; commits={sha}\n")
        self.hdm("guardar", "pedidos/2026-12-01-1000-a", "--estado", "listo", entrada=registro)
        salida = self.hdm("stats").stdout
        self.assertIn("duración normal: mediana 30 min", salida)
        self.assertIn("mutaciones sobrevivientes: 20%", salida)
        self.assertIn("Posibles escapes (fix/revert en 14 días sobre los mismos archivos): 1 pedidos", salida)


class Migracion(Temporal):
    def test_pasa_una_base_sqlite_vieja_a_jsonl_sin_perder_nada(self):
        proyecto = self.repo("viejo")
        (proyecto / ".hd").mkdir()
        db = sqlite3.connect(proyecto / ".hd" / "hiper-driven-memory.db")
        db.executescript(ESQUEMA_VIEJO)
        ts = "2026-12-01T10:00:00.000000+00:00"
        db.executemany("insert into entradas values(?,?,?,?,?,?,?,?,?,?,?)", [
            ("aaaa0001", "regla", "Pagos solo con Stripe — humano", "", "humano", "2026-12-01", 1, "vigente", "", "", ts),
            ("aaaa0002", "decidido", "Runner jest — humano", "", "humano", "2026-12-01", 0, "reemplazada", "aaaa0003", "", ts),
            ("aaaa0003", "decidido", "Runner vitest — humano", "", "humano", "2026-12-02", 0, "vigente", "", "", ts),
        ])
        db.execute("insert into documentos values(?,?,?,?)", ("pedidos/2026-12-01-1000-x", "**Pedido**: x", "listo", ts))
        db.executemany("insert into sinonimos values(?,?)", [("g1", "pago"), ("g1", "payment")])
        db.commit()
        db.close()
        r = correr([sys.executable, str(HDM), "estado"], proyecto)
        self.assertEqual(r.returncode, 5)
        self.assertIn("MIGRAR", r.stderr)
        r = correr([sys.executable, str(HDM), "migrar"], proyecto)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("verificados", r.stdout)
        self.assertIn("merge=union", (proyecto / ".hd" / ".gitattributes").read_text(encoding="utf-8"))
        contexto = correr([sys.executable, str(HDM), "contexto"], proyecto).stdout
        self.assertIn("Stripe", contexto)
        buscado = correr([sys.executable, str(HDM), "buscar", "runner", "payment"], proyecto).stdout
        self.assertIn("vitest", buscado)
        self.assertNotIn("jest", buscado)
        self.assertIn("Stripe", buscado)
        for renglon in (proyecto / ".hd" / "memoria.jsonl").read_text(encoding="utf-8").splitlines():
            json.loads(renglon)


if __name__ == "__main__":
    unittest.main()
