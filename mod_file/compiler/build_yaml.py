#!/usr/bin/env python3
"""Build the RomFS tree and convert YAML sources to BYML/SZS."""
import json
import shutil
import sys
from pathlib import Path

import oead

SRC = Path("mod_file/yaml")
BASE = Path("mod_file/romfs")
OUT = Path("build_yaml")
MANIFEST = Path("build_yaml_manifest.hpp")
EXT = (".yml", ".yaml")

generated = set()


def to_byml(path):
    name = path.name
    for ext in EXT:
        if name.endswith(ext):
            name = name[: -len(ext)]
            break
    if not name.endswith(".byml"):
        name += ".byml"
    try:
        data = oead.byml.from_text(path.read_text(encoding="utf-8-sig"))
        # SMO : BYML version 3, little endian
        return name, bytes(oead.byml.to_binary(data, big_endian=False, version=3))
    except Exception as e:
        sys.exit(f"Erreur dans {path} : {e}")


def write(rel, data):
    rel = Path(rel)
    key = rel.as_posix()
    if key in generated:
        sys.exit(f"Erreur : {key} est généré deux fois")
    generated.add(key)
    dest = OUT / rel
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)
    print(f"  créé : romfs/{key}")


def build_szs(folder, root):
    rel = folder.relative_to(root)
    files = {}
    base = BASE / rel
    if root == SRC and base.is_file():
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


def process_sources(root):
    if not root.is_dir():
        return
    szs = [p for p in root.rglob("*.szs") if p.is_dir()]
    for folder in szs:
        build_szs(folder, root)
    for p in sorted(root.rglob("*")):
        if p.is_file() and p.suffix in EXT and not any(d in p.parents for d in szs):
            name, data = to_byml(p)
            write(p.relative_to(root).parent / name, data)


def stage_romfs():
    if not BASE.is_dir():
        return
    szs = [p for p in BASE.rglob("*.szs") if p.is_dir()]
    for p in sorted(BASE.rglob("*")):
        if (
            not p.is_file()
            or p.name == ".gitkeep"
            or p.suffix in EXT
            or any(d in p.parents for d in szs)
        ):
            continue
        dest = OUT / p.relative_to(BASE)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, dest)


def write_manifest():
    paths = sorted("rom:/" + path for path in generated)
    entries = ",\n".join(f"    {json.dumps(path)}" for path in paths)
    MANIFEST.write_text(
        "#pragma once\n"
        "#include <cstddef>\n"
        "namespace yaml_preload {\n"
        "inline constexpr const char* files[] = {\n"
        f"{entries}{',' if entries else ''}\n"
        "    nullptr\n"
        "};\n"
        "inline constexpr std::size_t file_count = "
        "sizeof(files) / sizeof(files[0]) - 1;\n"
        "}\n",
        encoding="utf-8",
    )


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    stage_romfs()
    process_sources(SRC)
    process_sources(BASE)
    write_manifest()


if __name__ == "__main__":
    main()
