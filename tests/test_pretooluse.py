import json
import sys
import unittest

from apoyo import GUARDIA, correr, modulo

hook = modulo(GUARDIA / "claude-pretooluse.py", "claude_pretooluse")


class Comandos(unittest.TestCase):
    def test_bloquea_lo_que_la_guardia_de_git_no_ve(self):
        for comando in ("git add -A", "git add .", "git add --all", "git -C x add -u", "git commit --amend -m x",
                        "git commit -nm x", "git commit --no-verify -m x", "git reset --hard HEAD", "git checkout .",
                        "git restore .", "git clean -fd", "git rebase main", "git push --force", "git push -f origin x",
                        "git push --force-with-lease", "git push origin +feat/x", "git push origin HEAD:main",
                        "git -c core.hooksPath=/dev/null commit -m x", "git config core.hooksPath x", "gh pr merge 3",
                        "gh pr create --base dev", "HD_AGENTE=0 git push", "unset HD_AGENTE", "rm .git/hooks/pre-push",
                        "echo > .git/hooks/reference-transaction", "cd a && git reset --hard"):
            with self.subTest(comando=comando):
                self.assertIsNotNone(hook.motivo(comando))

    def test_deja_pasar_el_trabajo_normal(self):
        for comando in ("git add src/a.py tests/test_a.py", "git commit -m 'fix: algo'", "git restore -- src/a.py",
                        "git push -u origin feat/x", "git merge origin/dev", "git status --short", "gh pr view 3",
                        "gh pr checks 3", "bash pr.sh cerrar 3 dev a b", "HD_AGENTE=1 git status", "cat .git/hooks/pre-push",
                        "git switch -c feat/x dev", "git branch -D feat/x", "python guardia.py estado"):
            with self.subTest(comando=comando):
                self.assertIsNone(hook.motivo(comando))

    def test_sale_con_2_y_el_motivo_cuando_bloquea(self):
        script = str(GUARDIA / "claude-pretooluse.py")
        r = correr([sys.executable, script], ".", entrada=json.dumps({"tool_name": "Bash", "tool_input": {"command": "git add -A"}}))
        self.assertEqual(r.returncode, 2)
        self.assertIn("hd-guardia", r.stderr)
        r = correr([sys.executable, script], ".", entrada=json.dumps({"tool_name": "Bash", "tool_input": {"command": "git status"}}))
        self.assertEqual(r.returncode, 0)


if __name__ == "__main__":
    unittest.main()
