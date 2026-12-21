import json
import sys
import unittest

from apoyo import MUTAR, Temporal, correr, git

CODIGO = "def vende(stock):\n    if stock > 0:\n        return 'si'\n    return 'no'\n\n\ndef saluda():\n    return 'hola'\n"
TESTS = "import unittest\nfrom venta import vende\n\n\nclass T(unittest.TestCase):\n    def test_sin_stock(self):\n        self.assertEqual(vende(0), 'no')\n"


class Mutar(Temporal):
    def setUp(self):
        super().setUp()
        self.proyecto = self.repo()
        self.commit(self.proyecto, "venta.py", CODIGO, "feat: venta")
        self.commit(self.proyecto, "test_venta.py", TESTS, "test: venta")

    def mutar(self, *mutaciones, comando=("-m", "unittest", "test_venta"), args=()):
        entrada = "\n".join(json.dumps({"regla": "r", "archivo": "venta.py", "antes": a, "despues": d}) for a, d in mutaciones)
        r = correr([sys.executable, str(MUTAR), *args, "--", sys.executable, *comando], self.proyecto, entrada=entrada)
        return r, [json.loads(l) for l in r.stdout.splitlines() if l.startswith("{")]

    def intacto(self):
        self.assertEqual((self.proyecto / "venta.py").read_bytes().replace(b"\r\n", b"\n"), CODIGO.encode())
        self.assertEqual(git(self.proyecto, "status", "--porcelain", "--untracked-files=no"), "")

    def test_distingue_la_que_muere_de_la_que_sobrevive_y_deja_el_archivo_igual(self):
        r, filas = self.mutar(("stock > 0", "stock >= 0"), ("'hola'", "'chau'"))
        self.assertEqual([f["resultado"] for f in filas], ["muere", "sobrevive"], r.stderr)
        self.assertIn("mutaciones=1/2", r.stdout)
        self.assertEqual(r.returncode, 1)
        self.intacto()

    def test_sale_con_cero_si_mueren_todas(self):
        r, _ = self.mutar(("stock > 0", "stock >= 0"))
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_mutaciones_seguidas_del_mismo_largo_no_usan_el_codigo_de_la_vuelta_anterior(self):
        pares = [("stock > 0", "stock < 1"), ("'hola'", "'chau'")] * 3
        _, filas = self.mutar(*pares)
        self.assertEqual([f["resultado"] for f in filas], ["muere", "sobrevive"] * 3)

    def test_cada_escritura_deja_una_fecha_mas_nueva_para_las_caches_que_la_comparan(self):
        anotar = "import os; open('fechas', 'a').write(f\"{int(os.stat('venta.py').st_mtime)}\\n\")"
        self.mutar(("'hola'", "'chau'"), ("'si'", "'ok'"), comando=("-c", anotar))
        fechas = [int(f) for f in (self.proyecto / "fechas").read_text().split()]
        fechas.append(int((self.proyecto / "venta.py").stat().st_mtime))
        self.assertEqual(len(fechas), 4)
        self.assertEqual(fechas, sorted(set(fechas)))

    def test_es_invalida_si_el_texto_no_aparece_una_sola_vez(self):
        r, filas = self.mutar(("return", "raise"), ("no existe", "x"), ("'hola'", "'hola'"))
        self.assertEqual([f["resultado"] for f in filas], ["invalida"] * 3)
        self.assertEqual(r.returncode, 1)
        self.intacto()

    def test_cuenta_como_muerta_la_que_deja_los_tests_colgados_y_restaura(self):
        colgado = "import time, venta\nif venta.vende(0) != 'no': time.sleep(60)\n"
        r, filas = self.mutar(("stock > 0", "stock >= 0"), comando=("-c", colgado), args=("--tope", "3"))
        self.assertEqual(filas[0]["resultado"], "muere", r.stderr)
        self.assertIn("tope", filas[0]["salida"][0])
        self.intacto()

    def test_aplica_un_cambio_de_varias_lineas_en_un_archivo_con_crlf(self):
        (self.proyecto / "venta.py").write_bytes(CODIGO.replace("\n", "\r\n").encode())
        git(self.proyecto, "commit", "-q", "--allow-empty", "-am", "crlf")
        _, filas = self.mutar(("    if stock > 0:\n        return 'si'\n", "    return 'si'\n"))
        self.assertEqual(filas[0]["resultado"], "muere")
        self.intacto()

    def test_no_empieza_si_los_tests_ya_estaban_en_rojo(self):
        r, filas = self.mutar(("stock > 0", "stock >= 0"), comando=("-c", "raise SystemExit(1)"))
        self.assertEqual((r.returncode, filas), (2, []))
        self.assertIn("no están en verde", r.stderr)

    def test_no_empieza_con_cambios_sin_commitear_y_no_los_pisa(self):
        (self.proyecto / "venta.py").write_text(CODIGO + "# a medio hacer\n", encoding="utf-8")
        r, filas = self.mutar(("stock > 0", "stock >= 0"))
        self.assertEqual((r.returncode, filas), (2, []))
        self.assertIn("sin commitear", r.stderr)
        self.assertIn("a medio hacer", (self.proyecto / "venta.py").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
