"""Gagne le combat en cours par la télécommande (états de Claude seulement) : PV du joueur au maximum, PV des
adversaires à 1, puis une série de coups. Répète jusqu'à la fin du combat.

    python3 research/scripts/win_fight.py [tours]

Fiches de PV (research/ram_map.md, « Combat ») : 3 emplacements pour le joueur à partir de 0x107812, 3 pour
l'adversaire à partir de 0x1080FA, tous les 0x2D8 octets ; u16 PV puis u16 PV max. On n'écrit que dans un emplacement
occupé (PV max non nul, PV <= PV max).
"""
from __future__ import annotations

import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from remote import send  # noqa: E402

DUMPS = Path("/mnt/c/Users/Aurelien/Desktop/archipelago/sw2_research/dumps")
PLAYER_SLOTS = [0x107812 + slot * 0x2D8 for slot in range(3)]
ENEMY_SLOTS = [0x1080FA + slot * 0x2D8 for slot in range(3)]


def fighters(ram: bytes, slots: list[int]) -> list[tuple[int, int, int]]:
    """(adresse, PV, PV max) des emplacements occupés."""
    found = []
    for address in slots:
        hp, top = struct.unpack_from("<2H", ram, address)
        if 0 < top <= 60000 and hp <= top:
            found.append((address, hp, top))
    return found


def main() -> None:
    rounds = int(sys.argv[1]) if len(sys.argv) > 1 else 8
    for _ in range(rounds):
        send(["dump combat"])
        ram = (DUMPS / "combat.bin").read_bytes()
        player, enemies = fighters(ram, PLAYER_SLOTS), fighters(ram, ENEMY_SLOTS)
        orders = [f"write {address:06X} {top & 0xFF:02X} {top >> 8:02X}" for address, _, top in player]
        orders += [f"write {address:06X} 01 00" for address, hp, _ in enemies if hp > 1]
        for _ in range(12):
            orders += ["press Y 3", "wait 5", "press B 3", "wait 5"]
        print(f"joueur {[(hex(a), hp) for a, hp, _ in player]} adversaires {[(hex(a), hp) for a, hp, _ in enemies]}")
        if player and enemies and all(hp == 0 for _, hp, _ in enemies):
            break
        send(orders)


if __name__ == "__main__":
    main()
