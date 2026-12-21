import json
import sys
import unittest

from apoyo import AVANCE, Temporal, correr, git


class Avance(Temporal):
    def setUp(self):
        super().setUp()
        self.r = self.repo()
        self.commit(self.r, "a.txt", "a\n", "a")

    def avance(self, *args, cwd=None, entrada=None):
        return correr([sys.executable, str(AVANCE), *args], cwd or self.r, entrada=entrada)

    def hook(self, source="compact", cwd=None):
        return self.avance("hook", cwd=self.dir, entrada=json.dumps({"source": source, "cwd": str(cwd or self.r)}))

    def test_actualiza_solo_lo_que_se_pasa_y_un_guion_lo_vacia(self):
        self.avance("poner", "cupones", "--paso", "3 implementación", "--rama", "feat/cupones", "--agentes", "dev-cupones (a1)", "--sigue", "esperar")
        self.avance("poner", "cupones", "--paso", "4 tests", "--agentes", "-", "--sigue", "revisar el diff")
        salida = self.avance("ver").stdout
        self.assertIn("cupones — paso 4 tests", salida)
        self.assertIn("rama: feat/cupones", salida)
        self.assertIn("sigue: revisar el diff", salida)
        self.assertNotIn("agentes corriendo", salida)
        self.assertIn("tiempos: 3 implementación 0 min · 4 tests 0 min", salida)

    def test_repetir_el_paso_no_reinicia_su_tiempo(self):
        for sigue in ("a", "b"):
            self.avance("poner", "x", "--paso", "3", "--sigue", sigue)
        guardado = json.loads((self.r / ".git" / "hd-avance" / "x.json").read_text(encoding="utf-8"))
        self.assertEqual(len(guardado["pasos"]), 1)

    def test_no_ensucia_el_arbol_y_se_ve_desde_otro_worktree(self):
        otro = self.dir / "otro"
        git(self.r, "worktree", "add", "-q", "-b", "feat/x", str(otro))
        self.avance("poner", "x", "--paso", "3", cwd=otro)
        self.assertIn("x — paso 3", self.avance("ver").stdout)
        self.assertEqual(git(self.r, "status", "--porcelain") + git(otro, "status", "--porcelain"), "")

    def test_cerrar_lo_borra(self):
        self.avance("poner", "x", "--paso", "3")
        self.assertEqual(self.avance("cerrar", "x").returncode, 0)
        self.assertIn("Sin pedidos en curso", self.avance("ver").stdout)

    def test_el_hook_muestra_el_avance_y_manda_a_releer_la_skill(self):
        self.avance("poner", "cupones", "--paso", "4 tests", "--sigue", "correr las mutaciones")
        r = self.hook()
        self.assertEqual(r.returncode, 0)
        self.assertIn("se compactó", r.stdout)
        self.assertIn("SKILL.md", r.stdout)
        self.assertIn("correr las mutaciones", r.stdout)
        self.assertIn("se retomó", self.hook("resume").stdout)

    def test_el_hook_calla_sin_pedidos_y_no_falla_fuera_de_un_repo(self):
        self.assertEqual((self.hook().returncode, self.hook().stdout), (0, ""))
        r = self.hook(cwd=self.dir)
        self.assertEqual((r.returncode, r.stdout), (0, ""))
        self.assertEqual(self.avance("hook", entrada="no es json").returncode, 0)

    def test_no_acepta_un_slug_que_sea_una_ruta_ni_empezar_sin_paso(self):
        self.assertEqual(self.avance("poner", "../x", "--paso", "3").returncode, 1)
        self.assertEqual(self.avance("poner", "x", "--sigue", "y").returncode, 1)


if __name__ == "__main__":
    unittest.main()
