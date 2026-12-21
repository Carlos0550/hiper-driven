import unittest

from apoyo import PR, Temporal, bash, correr

GH_FALSO = """#!/usr/bin/env bash
echo "$*" >> "$GH_LOG"
case "$*" in
  "pr view 7 --json labels --jq .labels[].name") [ "${GH_RIESGO:-}" = 1 ] && echo "hd:riesgo-alto"; exit 0 ;;
  "pr view 7 --json baseRefName --jq .baseRefName") echo dev ;;
  "pr view 7 --json headRefName --jq .headRefName") echo feat/x ;;
  "pr create"*) echo "https://example.invalid/pr/7" ;;
  "label create"*) exit 0 ;;
esac
"""


class PrSh(Temporal):
    def setUp(self):
        super().setUp()
        bin_ = self.dir / "bin"
        bin_.mkdir()
        (bin_ / "gh").write_text(GH_FALSO, encoding="utf-8", newline="\n")
        (bin_ / "gh").chmod(0o755)
        self.log = self.dir / "gh.log"
        self.r = self.repo("repo")
        self.cuerpo = self.dir / "cuerpo.md"
        self.cuerpo.write_text("cambio\n", encoding="utf-8")
        self.bin = bin_

    def pr(self, *args, riesgo=False):
        comando = 'export PATH="$(cygpath -u "$GH_BIN" 2>/dev/null || echo "$GH_BIN"):$PATH"; bash "$0" "$@"'
        return correr([bash(), "-c", comando, PR.as_posix(), *args], self.r, GH_BIN=self.bin.as_posix(),
                      GH_LOG=self.log.as_posix(), GH_RIESGO="1" if riesgo else "0")

    def test_cerrar_un_pr_de_riesgo_alto_sin_ok_se_frena(self):
        r = self.pr("cerrar", "7", "dev", "abc", "def", riesgo=True)
        self.assertEqual(r.returncode, 3, r.stdout + r.stderr)
        self.assertIn("riesgo alto", r.stdout)

    def test_con_ok_pasa_la_puerta_del_riesgo(self):
        r = self.pr("cerrar", "7", "dev", "abc", "def", "--ok", "dale, mergealo", riesgo=True)
        self.assertNotIn("riesgo alto", r.stdout)
        self.assertIn("no es el commit que dio verde", r.stdout)

    def test_sin_riesgo_no_pide_ok(self):
        r = self.pr("cerrar", "7", "dev", "abc", "def")
        self.assertNotIn("riesgo alto", r.stdout)

    def test_abrir_a_main_exige_el_pedido_textual(self):
        r = self.pr("abrir", "main", "dev", "t", self.cuerpo.as_posix(), "normal")
        self.assertEqual(r.returncode, 3)
        self.assertFalse(self.log.exists() and "pr create" in self.log.read_text(encoding="utf-8"))

    def test_abrir_de_riesgo_alto_etiqueta_el_pr(self):
        r = self.pr("abrir", "dev", "feat/x", "t", self.cuerpo.as_posix(), "riesgo-alto")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        log = self.log.read_text(encoding="utf-8")
        self.assertIn("label create hd:riesgo-alto", log)
        self.assertIn("--label hd:riesgo-alto", log)


if __name__ == "__main__":
    unittest.main()
