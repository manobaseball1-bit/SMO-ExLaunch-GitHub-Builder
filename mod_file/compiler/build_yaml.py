#!/usr/bin/env python3
"""Convertit mod_file/yaml/ en fichiers de jeu (BYML et SZS).

  yaml/Dossier/Nom.byml.yml        -> romfs/Dossier/Nom.byml
  yaml/Dossier/Nom.szs/X.byml.yml  -> romfs/Dossier/Nom.szs (contient X.byml)

Si mod_file/romfs/Dossier/Nom.szs existe, il sert de base et seuls les
fichiers présents dans yaml/ sont ajoutés ou remplacés.
"""
import sys
from pathlib import Path

import oead

SRC = Path("mod_file/yaml")
BASE = Path("mod_file/romfs")
OUT = Path("build_yaml")
EXT = (".yml", ".yaml")


def to_byml(path):
    name = path.name
    for ext in EXT:
        if name.endswith(ext):
            name = name[: -len(ext)]
    if not name.endswith(".byml"):
        sys.exit(f"Erreur : {path} doit s'appeler Nom.byml.yml")
    try:
        data = oead.byml.from_text(path.read_text(encoding="utf-8-sig"))
        # SMO : BYML version 3, little endian
        return name, bytes(oead.byml.to_binary(data, big_endian=False, version=3))
    except Exception as e:
        sys.exit(f"Erreur dans {path} : {e}")


def write(rel, data):
    dest = OUT / rel
    if dest.exists():
        sys.exit(f"Erreur : {rel} est généré deux fois")
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)
    print(f"  créé : romfs/{rel}")


def build_szs(folder):
    rel = folder.relative_to(SRC)
    files = {}
    base = BASE / rel
    if base.is_file():
        raw = base.read_bytes()
        if raw[:4] == b"Yaz0":
            raw = bytes(oead.yaz0.decompress(raw))
        for f in oead.Sarc(raw).get_files():
            files[f.name] = bytes(f.data)
    for p in sorted(folder.rglob("*")):
        if not p.is_file() or p.name == ".gitkeep":
            continue
        inner = p.relative_to(folder)
        if p.suffix in EXT:
            name, data = to_byml(p)
        else:
            name, data = p.name, p.read_bytes()
        files[(inner.parent / name).as_posix()] = data
    writer = oead.SarcWriter(oead.Endianness.Little)
    for name, data in files.items():
        writer.files[name] = data
    _, sarc = writer.write()
    write(rel, bytes(oead.yaz0.compress(sarc)))


def main():
    if not SRC.is_dir():
        return
    szs = [p for p in SRC.rglob("*.szs") if p.is_dir()]
    for folder in szs:
        build_szs(folder)
    for p in sorted(SRC.rglob("*")):
        if p.is_file() and p.suffix in EXT and not any(d in p.parents for d in szs):
            name, data = to_byml(p)
            write(p.relative_to(SRC).parent / name, data)


if __name__ == "__main__":
    main()
