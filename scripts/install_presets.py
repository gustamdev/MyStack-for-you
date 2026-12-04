#!/usr/bin/env python3
"""Instala skills/agentes prontos de presets/catalog.json em ~/.claude.

Nunca sobrescreve nada que o usuário já tenha: se o destino já existe, pula.

Uso: python3 install_presets.py [id ...]   # sem args: instala todos do catálogo
"""
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / "presets" / "catalog.json"
HOME = Path.home()

DEST = {
    "skill": lambda name: HOME / ".claude" / "skills" / name,
    "agent": lambda name: HOME / ".claude" / "agents" / f"{name}.md",
}


def main():
    wanted = set(sys.argv[1:])
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))["presets"]
    if wanted:
        catalog = [p for p in catalog if p["id"] in wanted]
        missing = wanted - {p["id"] for p in catalog}
        for m in missing:
            print(f"ignorado: '{m}' não está no catálogo")

    for preset in catalog:
        kind, name = preset["type"], preset["name"]
        src = ROOT / "presets" / preset["source"]
        dest = DEST[kind](name)
        if dest.exists():
            print(f"pulado (já existe): {dest}")
            continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        if kind == "skill":
            shutil.copytree(src, dest)
        else:
            shutil.copy2(src, dest)
        print(f"instalado: {preset['id']} -> {dest}")


if __name__ == "__main__":
    main()
