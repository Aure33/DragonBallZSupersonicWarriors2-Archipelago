"""Tire de la ROM les données des histoires : research/story_data.md et worlds/dbz_sw2/technique_data.py.

    research/.venv/bin/python research/scripts/extract_story_data.py "<ROM>"

(environnement avec ndspy, par exemple celui du dépôt Attack of the Saiyans.)

- Case de chaque niveau : romdata/scene/maptables.bin, une table par histoire (story_maptable_<code>.tbl), 20 cases
  dans l'ordre. Une case qui porte un niveau contient ses deux scènes (u16 10000 + n avant le combat, 11000 + n après) ;
  une case vide a la signature EMPTY, suivie ou non des scènes 10000 / 10000. Le niveau n est l'octet n de la fiche.
- Techniques : romdata/scene/script.bin, script anglais de l'histoire (script_en_<code>.bin, LZ10). Avant chaque
  message « Learned <genre>\\n"<nom>" », la commande 46 0C <n° de fiche> <bit> teste le bit de la technique dans le
  masque de la fiche. Une scène commence à la commande 4F 04 <n° de scène> ; 52 04 <n° de scène> y saute. La
  technique s'apprend donc :
  - scène 10000 + n (avant le combat du niveau n + 1) : en lançant ce niveau (vérifié : Kaioken, Goku niveau 1) ;
  - scène 11000 + n : en gagnant le niveau n + 1 ;
  - fin 20xxx : en gagnant le niveau dont la scène d'après-combat saute vers cette fin ;
  - scène « et si… » 12xxx / 13xxx : seulement si une condition du combat est remplie (pas encore décodée) : laissée
    de côté.
"""
from __future__ import annotations

import re
import struct
import sys
from pathlib import Path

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


def scene_commands(script: bytes, opcode: bytes) -> list[tuple[int, int]]:
    """(position, n° de scène) de chaque commande `opcode` suivie d'un n° de scène du script."""
    count = struct.unpack_from("<H", script, 2)[0]
    known = {struct.unpack_from("<I", script, 4 + 8 * i)[0] for i in range(count)}
    found = []
    for match in re.finditer(re.escape(opcode) + b"(..)", script, re.S):
        scene = struct.unpack_from("<H", match.group(1))[0]
        if scene in known:
            found.append((match.start(), scene))
    return found


MAXIMUM_LEVEL = re.compile(rb"[\x80-\x8f]\x00\x04.\x01..(.)", re.S)


def maximum_cells(table: bytes) -> tuple[int, ...] | None:
    """Case de chaque niveau d'une carte du Maximum : chaque case finit par un bloc de 5 octets (… niveau), dans l'ordre
    des cases. Le format de la table Mania (max_maptable_c) est différent : None (relevé à l'écran, voir data.py)."""
    levels = [match.group(1)[0] for match in MAXIMUM_LEVEL.finditer(table)]
    if sorted(levels) != list(range(1, 21)):
        return None
    return tuple(levels.index(level) for level in range(1, 21))


def techniques(script: bytes, record: int) -> dict[int, tuple[str, str, int, int | None]]:
    """Bit -> (nom, genre, scène, niveau dont elle dépend ou None si scène « et si… »)."""
    labels = scene_commands(script, b"\x4f\x04")
    gotos = scene_commands(script, b"\x52\x04")

    def scene_at(position: int) -> int:
        return max(labels, key=lambda label: label[0] if label[0] <= position else -1)[1]

    def level_of(scene: int) -> int | None:
        if 10000 <= scene < 12000:
            return scene % 1000 + 1
        if scene >= 20000:
            sources = {scene_at(position) for position, target in gotos if target == scene}
            assert len(sources) == 1 and 11000 <= min(sources) < 12000, (scene, sources)
            return min(sources) % 1000 + 1
        return None

    found = {}
    for message in LEARNED.finditer(script):
        window = script[max(0, message.start() - 80):message.start()]
        bits = [window[i + 3] for i in range(len(window) - 3) if window[i:i + 3] == bytes([0x46, 0x0C, record])]
        scene = scene_at(message.start())
        found[bits[-1]] = (message.group(2).decode(), message.group(1).decode(), scene, level_of(scene))
    return found


def main() -> None:
    rom = ndspy.rom.NintendoDSRom.fromFile(sys.argv[1])
    tables = archive(rom.getFileByName("romdata/scene/maptables.bin"))
    scripts = archive(rom.getFileByName("romdata/scene/script.bin"))
    root = Path(__file__).resolve().parents[2]
    doc = ["# Données des histoires (générées par research/scripts/extract_story_data.py)\n",
           "Case = ligne × 5 + colonne sur la carte de l'histoire. Scènes : 10000 + n avant le combat du niveau n + 1,",
           "11000 + n après ; 12xxx / 13xxx « et si… » ; 20xxx fins.\n",
           "| Fiche | Code | Niveaux | Case de chaque niveau (niveau 1 d'abord) |", "|---|---|---|---|"]
    found = {}
    for record, code in enumerate(CODES):
        cells = level_cells(tables[f"story_maptable_{code}.tbl"])
        doc.append(f"| {record} | `{code}` | {len(cells)} | {', '.join(map(str, cells))} |")
        found[record] = techniques(ndspy.lz10.decompress(scripts[f"script_en_{code}.bin"]), record)
    doc += ["\n## Mode Maximum : case de chaque niveau (niveau 1 d'abord)\n"]
    for rank, letter in (("Novice", "a"), ("Hard", "b"), ("Mania", "c")):
        cells = maximum_cells(tables[f"max_maptable_{letter}.tbl"])
        doc.append(f"- {rank} (`max_maptable_{letter}.tbl`) : " + (", ".join(map(str, cells)) if cells else
                   "format non décodé ; relevé à l'écran (« LEVEL n » sous le curseur) : "
                   "0, 1, 2, 3, 4, 9, 14, 19, 18, 17, 16, 15, 10, 5, 6, 7, 8, 13, 12, 11"))
    doc += ["\n## Techniques (bit du masque de la fiche, à +0x00)\n",
            "Niveau : celui qu'il faut lancer (scène 10xxx) ou gagner (11xxx, 20xxx) ; « — » : scène « et si… ».\n",
            "| Code | Bit | Technique | Genre | Scène | Niveau |", "|---|---|---|---|---|---|"]
    module = ['"""Techniques of each story (generated by research/scripts/extract_story_data.py: do not edit)."""',
              "", "TECHNIQUES: tuple[tuple[int, int, str, int], ...] = ("]
    for record, bits in found.items():
        for bit in sorted(bits):
            name, kind, scene, level = bits[bit]
            doc.append(f"| `{CODES[record]}` | {bit} | {name} | {kind} | {scene} | {level or '—'} |")
            if level is not None:
                module.append(f"    ({record}, {bit}, {name!r}, {level}),")
    module += [")", '"""(story record, bit of the record\'s technique mask, name, level to start or win to learn it)."""', ""]
    (root / "research/story_data.md").write_text("\n".join(doc) + "\n", encoding="utf-8")
    (root / "worlds/dbz_sw2/technique_data.py").write_text("\n".join(module), encoding="utf-8")


if __name__ == "__main__":
    main()
