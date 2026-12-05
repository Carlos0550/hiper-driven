#!/usr/bin/env python3
"""Consolida los hallazgos de la revisión de HD.

Uso: python consolidar.py <dir-reports> [--baseline <archivo-de-firmas>]

Lee todos los *.jsonl de <dir-reports> (revisores, mutaciones, auditor, ci),
deduplica, ordena por severidad y escribe:
  a-corregir.jsonl, sobrevivientes.jsonl, bajas.md
Imprime una sola línea de resumen.
"""
import json
import sys
from pathlib import Path

SEV = {"alta": 0, "media": 1, "baja": 2}
SALIDAS = {"a-corregir.jsonl", "sobrevivientes.jsonl", "confirmacion.jsonl"}


INVALIDAS = []


def leer(path):
    out = []
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = line.strip()
        if not line:
            continue
        try:
            d = json.loads(line)
        except json.JSONDecodeError:
            INVALIDAS.append(f"{path}:{n}: {line[:200]}")
            continue
        d.setdefault("origen", path.stem)
        out.append(d)
    return out


def main():
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        sys.exit(2)
    base = Path(args[0])
    firmas = set()
    if "--baseline" in args:
        bf = Path(args[args.index("--baseline") + 1])
        if bf.exists():
            firmas = {l.strip() for l in bf.read_text(encoding="utf-8").splitlines() if l.strip()}

    hallazgos, mutaciones, veredicto = [], [], "no aplica"
    for p in sorted(base.rglob("*.jsonl")):
        if p.name in SALIDAS or p.name.startswith("fix-"):
            continue
        for d in leer(p):
            if "veredicto" in d:
                veredicto = d["veredicto"]
                continue
            if "resultado" in d and "mutacion" in d:
                mutaciones.append(d)
                continue
            if d.get("sev") == "ninguno":
                continue
            if d.get("firma") and d["firma"] in firmas:
                continue
            hallazgos.append(d)

    vistos, unicos = {}, []
    for h in hallazgos:
        texto = (h.get("hallazgo") or h.get("ataque") or "").strip().lower()[:60]
        if h.get("vista"):
            clave = ("vista", h.get("vista"), h.get("elemento") or h.get("captura"), texto)
        else:
            clave = (h.get("archivo"), h.get("linea"), texto)
        if clave in vistos:
            prev = vistos[clave]
            if SEV.get(h.get("sev"), 1) < SEV.get(prev.get("sev"), 1):
                prev["sev"] = h["sev"]
            prev["origen"] = ",".join(sorted(set(prev["origen"].split(",")) | {h["origen"]}))
            continue
        vistos[clave] = h
        unicos.append(h)

    def es_comentario(h):
        return "comentario" in (h.get("hallazgo", "") + h.get("regla", "")).lower()

    corregir = [h for h in unicos if h.get("sev") in ("alta", "media") or es_comentario(h)]
    bajas = [h for h in unicos if h not in corregir]
    corregir.sort(key=lambda h: (SEV.get(h.get("sev"), 1), str(h.get("archivo")), h.get("linea") or 0))
    for i, h in enumerate(corregir, 1):
        h["id"] = f"H{i}"
    sobrev = [m for m in mutaciones if m.get("resultado") == "sobrevive"]

    with open(base / "a-corregir.jsonl", "w", encoding="utf-8") as f:
        for h in corregir:
            f.write(json.dumps(h, ensure_ascii=False) + "\n")
    with open(base / "sobrevivientes.jsonl", "w", encoding="utf-8") as f:
        for m in sobrev:
            f.write(json.dumps(m, ensure_ascii=False) + "\n")
    with open(base / "bajas.md", "w", encoding="utf-8") as f:
        f.write("# Bajas registradas (no se corrigen en la revisión)\n\n")
        for h in bajas:
            if h.get("vista"):
                donde = f"vista {h['vista']} ({', '.join(h.get('anchos') or [])})"
            else:
                donde = f"{h.get('archivo')}:{h.get('linea')}"
            que = h.get("hallazgo") or h.get("ataque")
            if h.get("elemento"):
                que = f"{que}: {h['elemento']}"
            f.write(f"- {donde} — {que} — {h['origen']}\n")
        if not bajas:
            f.write("- ninguna\n")

    if INVALIDAS:
        (base / "invalidos.txt").write_text("\n".join(INVALIDAS) + "\n", encoding="utf-8")
    alta = sum(1 for h in corregir if h.get("sev") == "alta")
    media = sum(1 for h in corregir if h.get("sev") == "media")
    muertas = sum(1 for m in mutaciones if m.get("resultado") == "muere")
    validas = sum(1 for m in mutaciones if m.get("resultado") != "invalida")
    print(f"{len(corregir)} a corregir (alta {alta}, media {media}) · {len(bajas)} bajas · "
          f"mutaciones {muertas}/{validas} · adversarial {veredicto}"
          + (f" · {len(INVALIDAS)} líneas inválidas en invalidos.txt (devolver al autor)" if INVALIDAS else ""))


if __name__ == "__main__":
    main()
