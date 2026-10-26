"""Tire de la ROM les données des histoires et écrit research/story_data.md.

    research/.venv/bin/python research/scripts/extract_story_data.py "<ROM>" > research/story_data.md

(environnement avec ndspy, par exemple celui du dépôt Attack of the Saiyans.)

- Case de chaque niveau : romdata/scene/maptables.bin, une table par histoire (story_maptable_<code>.tbl), 20 cases
  dans l'ordre. Une case qui porte un niveau contient ses deux scènes (u16 10000 + n avant le combat, 11000 + n après) ;
  une case vide a la signature EMPTY, suivie ou non des scènes 10000 / 10000. Le niveau n est l'octet n de la fiche.
- Techniques : romdata/scene/script.bin, script anglais de l'histoire (script_en_<code>.bin, LZ10). Avant chaque
  message « Learned <genre>\\n"<nom>" », la commande 46 0C <n° de fiche> <bit> teste le bit de la technique dans le
  masque de la fiche. La scène est celle qui contient le message (table des scènes en tête du script).
"""
from __future__ import annotations

import re
import struct
import sys

import ndspy.lz10
import ndspy.rom

CODES = ("gok", "goh", "crr", "pic", "veg", "trk", "gtk", "gnu", "frz", "drg", "egh", "cel", "bmr", "col", "brl")
EMPTY = re.compile(rb"\x15...........\x26...\x26...\x26...\x26...\x26...\x26...\x0f", re.S)
LEARNED = re.compile(rb'Learned ([^\\]*)\\n\\"([^\\]*)\\"')


def archive(data: bytes) -> dict[str, bytes]:
    """Fichiers d'une archive de scene/ (u16 version, u16 nombre, u32 début des données, puis 0x4C octets par fichier :
    nom sur 64 octets, u32 drapeaux, u32 taille, u32 position)."""
    _, count, start = struct.unpack_from("<HHI", data, 0)
    files = {}
    for i in range(count):
        entry = 8 + i * 0x4C
        name = data[entry:entry + 64].split(b"\0")[0].decode()
        _, size, offset = struct.unpack_from("<III", data, entry + 64)
        files[name] = data[start + offset:start + offset + size]
    return files


def level_cells(table: bytes) -> tuple[int, ...]:
    events = [(m.start(), m.end(), None) for m in EMPTY.finditer(table)]
    for i in range(len(table) - 3):
        before, after = struct.unpack_from("<HH", table, i)
        if 10000 <= before < 10030 and (after == before + 1000 or before == after == 10000):
            events.append((i, i + 4, (before, after)))
    cells: list[tuple[int, int] | None] = []
    last_end = -99
    for start, end, scenes in sorted(events):
        if scenes == (10000, 10000) and cells and cells[-1] is None and start - last_end < 8:
            cells[-1] = scenes  # case vide suivie des scènes 10000 / 10000 (format de Goku)
        else:
            cells.append(scenes)
        last_end = end
    assert len(cells) == 20, len(cells)
    levels = {scenes[0] - 10000: cell for cell, scenes in enumerate(cells) if scenes and scenes != (10000, 10000)}
    assert sorted(levels) == list(range(len(levels)))
    return tuple(levels[n] for n in range(len(levels)))


def techniques(script: bytes, record: int) -> dict[int, tuple[str, str, int]]:
    """Bit -> (nom, genre, scène)."""
    count = struct.unpack_from("<H", script, 2)[0]
    header = 4 + 8 * count
    scenes = sorted((offset + header, scene)
                    for scene, offset in (struct.unpack_from("<II", script, 4 + 8 * i) for i in range(count)))
    found = {}
    for message in LEARNED.finditer(script):
        window = script[max(0, message.start() - 80):message.start()]
        bits = [window[i + 3] for i in range(len(window) - 3) if window[i:i + 3] == bytes([0x46, 0x0C, record])]
        scene = max(scene for offset, scene in scenes if offset <= message.start())
        found[bits[-1]] = (message.group(2).decode(), message.group(1).decode(), scene)
    return found


def main() -> None:
    rom = ndspy.rom.NintendoDSRom.fromFile(sys.argv[1])
    tables = archive(rom.getFileByName("romdata/scene/maptables.bin"))
    scripts = archive(rom.getFileByName("romdata/scene/script.bin"))
    print("# Données des histoires (générées par research/scripts/extract_story_data.py)\n")
    print("Case = ligne × 5 + colonne sur la carte de l'histoire. Scène 11000 + n : après le combat du niveau n + 1 ;")
    print("12xxx / 13xxx : scènes « et si… » ; 20xxx : fins.\n")
    print("| Fiche | Code | Niveaux | Case de chaque niveau (niveau 1 d'abord) |")
    print("|---|---|---|---|")
    found = {}
    for record, code in enumerate(CODES):
        cells = level_cells(tables[f"story_maptable_{code}.tbl"])
        print(f"| {record} | `{code}` | {len(cells)} | {', '.join(map(str, cells))} |")
        found[code] = techniques(ndspy.lz10.decompress(scripts[f"script_en_{code}.bin"]), record)
    print("\n## Techniques (bit du masque de la fiche, à +0x00)\n")
    print("| Code | Bit | Technique | Genre | Scène |")
    print("|---|---|---|---|---|")
    for code, bits in found.items():
        for bit in sorted(bits):
            name, kind, scene = bits[bit]
            print(f"| `{code}` | {bit} | {name} | {kind} | {scene} |")


if __name__ == "__main__":
    main()
