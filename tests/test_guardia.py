import json
import os
import sys
import unittest

from apoyo import GUARDIA, Temporal, correr, git


class Guardia(Temporal):
    def setUp(self):
        super().setUp()
        self.remoto = self.dir / "remoto.git"
        git(self.dir, "init", "-q", "--bare", str(self.remoto))
        self.r = self.repo("repo", rama="main")
        git(self.r, "remote", "add", "origin", str(self.remoto))
        self.commit(self.r, "a.txt", "a\n", "a")
        git(self.r, "push", "-q", "origin", "main")
        instalar = correr([sys.executable, str(GUARDIA / "guardia.py"), "instalar"], self.r)
        self.assertEqual(instalar.returncode, 0, instalar.stderr)
        git(self.r, "switch", "-q", "-c", "feat/x")
        self.commit(self.r, "b.txt", "b\n", "b")

    def agente(self, *args):
        return correr(["git", *args], self.r, HD_AGENTE="1")

    def humano(self, *args):
        return correr(["git", *args], self.r)

    def test_estado_pide_la_variable_del_agente(self):
        sin = correr([sys.executable, str(GUARDIA / "guardia.py"), "estado"], self.r)
        self.assertEqual(sin.returncode, 1)
        self.assertIn("HD_AGENTE", sin.stdout)
        con = correr([sys.executable, str(GUARDIA / "guardia.py"), "estado"], self.r, HD_AGENTE="1")
        self.assertEqual(con.returncode, 0, con.stdout)

    def test_el_agente_no_puede_reescribir_ni_retroceder_la_rama(self):
        antes = git(self.r, "rev-parse", "HEAD")
        self.assertNotEqual(self.agente("commit", "-q", "--amend", "-m", "b2").returncode, 0)
        self.assertNotEqual(self.agente("reset", "-q", "--soft", "HEAD~1").returncode, 0)
        self.assertEqual(git(self.r, "rev-parse", "HEAD"), antes)

    def test_el_agente_no_puede_hacer_rebase(self):
        git(self.r, "switch", "-q", "main")
        self.commit(self.r, "c.txt", "c\n", "c")
        git(self.r, "switch", "-q", "feat/x")
        r = self.agente("rebase", "main")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("hd-guardia", r.stderr)

    def test_el_agente_no_pushea_a_main_ni_fuerza(self):
        r = self.agente("push", "origin", "feat/x:main")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("protegida", r.stderr)
        self.assertEqual(self.agente("push", "-q", "-u", "origin", "feat/x").returncode, 0)
        self.humano("reset", "-q", "--hard", "HEAD~1")
        self.commit(self.r, "d.txt", "d\n", "d")
        r = self.agente("push", "-f", "origin", "feat/x")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("fast-forward", r.stderr)

    def test_el_agente_puede_lo_normal(self):
        self.commit(self.r, "e.txt", "e\n", "e")
        self.assertEqual(self.agente("push", "-q", "-u", "origin", "feat/x").returncode, 0)
        self.assertEqual(self.agente("switch", "-q", "main").returncode, 0)
        self.assertEqual(self.agente("merge", "-q", "--ff-only", "feat/x").returncode, 0)
        self.assertEqual(self.agente("branch", "-q", "-D", "feat/x").returncode, 0)
        self.assertEqual(self.agente("push", "-q", "origin", "--delete", "feat/x").returncode, 0)

    def test_el_humano_sin_la_variable_no_se_entera(self):
        self.assertEqual(self.humano("commit", "-q", "--amend", "-m", "b2").returncode, 0)
        self.assertEqual(self.humano("push", "-q", "origin", "feat/x:main").returncode, 0)

    def test_encadena_el_hook_que_habia_y_reinstalar_no_lo_pierde(self):
        hooks = self.r / ".git" / "hooks"
        marca = self.dir / "previo.txt"
        (hooks / "pre-push").unlink()
        (hooks / "pre-push").write_text(f"#!/bin/sh\ncat > '{marca.as_posix()}'\n", encoding="utf-8", newline="\n")
        os.chmod(hooks / "pre-push", 0o755)
        for _ in range(2):
            r = correr([sys.executable, str(GUARDIA / "guardia.py"), "instalar"], self.r)
            self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue((hooks / "pre-push.local").is_file())
        self.assertEqual(self.agente("push", "-q", "-u", "origin", "feat/x").returncode, 0)
        self.assertIn("refs/heads/feat/x", marca.read_text(encoding="utf-8"))

    def test_con_hooks_versionados_no_pisa_nada_y_deja_la_logica(self):
        (self.r / ".husky").mkdir()
        (self.r / ".husky" / "pre-push").write_text("#!/bin/sh\nexit 0\n", encoding="utf-8", newline="\n")
        git(self.r, "add", ".husky")
        git(self.r, "commit", "-q", "-m", "husky")
        git(self.r, "config", "core.hooksPath", ".husky")
        r = correr([sys.executable, str(GUARDIA / "guardia.py"), "instalar"], self.r)
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertEqual((self.r / ".husky" / "pre-push").read_text(encoding="utf-8"), "#!/bin/sh\nexit 0\n")
        self.assertTrue((self.r / ".git" / "hd-guardia" / "pre-push").is_file())
        estado = correr([sys.executable, str(GUARDIA / "guardia.py"), "estado"], self.r, HD_AGENTE="1")
        self.assertEqual(estado.returncode, 1)

    def test_claude_deja_la_variable_y_el_hook_sin_duplicar(self):
        for _ in range(2):
            r = correr([sys.executable, str(GUARDIA / "guardia.py"), "claude", str(self.r)], self.r)
            self.assertEqual(r.returncode, 0, r.stderr)
        datos = json.loads((self.r / ".claude" / "settings.local.json").read_text(encoding="utf-8"))
        self.assertEqual(datos["env"]["HD_AGENTE"], "1")
        self.assertEqual(len(datos["hooks"]["PreToolUse"]), 1)
        self.assertIn("claude-pretooluse.py", datos["hooks"]["PreToolUse"][0]["hooks"][0]["command"])
        self.assertEqual(len(datos["hooks"]["SessionStart"]), 1)
        self.assertEqual(datos["hooks"]["SessionStart"][0]["matcher"], "compact|resume")
        self.assertTrue(datos["hooks"]["SessionStart"][0]["hooks"][0]["command"].endswith('/avance.py" hook'))

    def test_estado_avisa_sin_frenar_si_falta_el_hook_de_avance_en_claude_code(self):
        estado = [sys.executable, str(GUARDIA / "guardia.py"), "estado"]
        r = correr(estado, self.r, HD_AGENTE="1", CLAUDECODE="1")
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("AVISO", r.stdout)
        self.assertNotIn("AVISO", correr(estado, self.r, HD_AGENTE="1", CLAUDECODE="").stdout)
        correr([sys.executable, str(GUARDIA / "guardia.py"), "claude", str(self.r)], self.r)
        self.assertNotIn("AVISO", correr(estado, self.r, HD_AGENTE="1", CLAUDECODE="1").stdout)


if __name__ == "__main__":
    unittest.main()
