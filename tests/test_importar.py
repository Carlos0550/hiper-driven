import sys
import unittest

from apoyo import HDM, IMPORTAR, Temporal, correr


class Importar(Temporal):
    def test_importa_los_md_verifica_y_borra_solo_lo_importado(self):
        proyecto = self.repo("p")
        (proyecto / ".hd" / "memory").mkdir(parents=True)
        (proyecto / ".hd" / "memory.md").write_text("# Memoria\n\n- [regla] Pagos solo con Stripe — humano\n", encoding="utf-8")
        (proyecto / ".hd" / "memory" / "2026-11-01-x.md").write_text("## 2026-11-01\n\n- [hecho] La API vive en api/ — fuente: api/main.py:1\n", encoding="utf-8")
        (proyecto / ".hd" / "fast" / "2026-11-01-1000-x").mkdir(parents=True)
        (proyecto / ".hd" / "fast" / "2026-11-01-1000-x" / "registro.md").write_text("# x\n**Pedido**: exportar\n", encoding="utf-8")
        r = correr([sys.executable, str(IMPORTAR), "crear", str(proyecto)], proyecto)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("entradas 2 de 2", r.stdout)
        self.assertIn("Stripe", correr([sys.executable, str(IMPORTAR), "indice", str(proyecto)], proyecto).stdout)
        self.assertIn("exportar", correr([sys.executable, str(HDM), "pedidos"], proyecto).stdout)
        r = correr([sys.executable, str(IMPORTAR), "borrar", str(proyecto), "--confirmado", "--otros"], proyecto)
        self.assertEqual(r.returncode, 0, r.stderr)
        quedan = sorted(p.name for p in (proyecto / ".hd").iterdir())
        self.assertEqual(quedan, [".gitattributes", "documentos.jsonl", "hiper-driven-memory-archivo.db", "memoria.jsonl"])
        self.assertIn("API", correr([sys.executable, str(HDM), "buscar", "api"], proyecto).stdout)

    def test_no_pisa_una_memoria_existente(self):
        proyecto = self.repo("p")
        self.assertEqual(correr([sys.executable, str(IMPORTAR), "crear", str(proyecto)], proyecto).returncode, 0)
        r = correr([sys.executable, str(IMPORTAR), "crear", str(proyecto)], proyecto)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("Ya existe", r.stderr)


if __name__ == "__main__":
    unittest.main()
