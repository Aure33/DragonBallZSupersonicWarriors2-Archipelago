"""Lance le niveau sous le curseur de la carte, fait défiler les scènes et gagne le combat (états de Claude
seulement), puis s'arrête dès que le jeu a noté le niveau gagné (octet du niveau à 5 dans la fiche d'histoire).

    python3 research/scripts/play_level.py <adresse de l'octet du niveau, hexa>   (Goku, niveau n : 0DD62C + n)
    python3 research/scripts/play_level.py <adresse, hexa> <valeur attendue>      (Maximum Novice, niveau n : 0DD798 n)
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from remote import send  # noqa: E402
import win_fight  # noqa: E402

TIMER = 0x101B3C


def read_u16(address: int) -> int:
    reply = send([f"read {address:06X} 2"])
    low, high = reply.split("read ", 1)[1].split(": ", 1)[1].split()[:2]
    return int(low, 16) | int(high, 16) << 8


def in_fight() -> bool:
    """Le chronomètre du combat (0x101B3C) ne descend que pendant un combat."""
    before = read_u16(TIMER)
    send(["wait 30"])
    return read_u16(TIMER) < before


def level_state(address: int) -> int:
    reply = send([f"read {address:06X} 1"])
    return int(reply.split("read ", 1)[1].split(": ", 1)[1].split()[0], 16)


def main() -> None:
    address = int(sys.argv[1], 16)
    expected = int(sys.argv[2]) if len(sys.argv) > 2 else 5
    send(["press A 5", "wait 120"])
    for _ in range(40):  # scène d'avant-combat
        if in_fight():
            break
        send(["press A 4", "wait 40"])
    sys.argv = ["win_fight.py", "12"]
    win_fight.main()
    send(["wait 300"])
    for _ in range(60):  # écran de victoire et scène d'après-combat
        if level_state(address) == expected:
            print("niveau gagné")
            return
        send(["press A 4", "wait 40"])
    print("niveau pas noté gagné")


if __name__ == "__main__":
    main()
