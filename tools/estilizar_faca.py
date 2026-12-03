import colorsys
import os
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
import pygame

RAIZ = Path(__file__).resolve().parent.parent
ORIGEM = RAIZ / "assets" / "originais" / "weapons_new2_sword_swing1.png"
DESTINO = RAIZ / "assets" / "sprites" / "faca" / "golpe.png"

LAMINA_ESCURA = (91, 15, 0)
LAMINA_CLARA = (205, 120, 105)
CABO = (60, 8, 0)


def misturar(a, b, t):
    return tuple(int(x + (y - x) * t) for x, y in zip(a, b))


def estilizar(cor):
    r, g, b, a = cor
    if a == 0:
        return cor
    _, luz, saturacao = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
    if saturacao < 0.15:
        nova = misturar(LAMINA_ESCURA, LAMINA_CLARA, min(1, luz * 1.1))
        alfa = 175 if luz > 0.75 else a
    else:
        nova = misturar(CABO, LAMINA_ESCURA, luz)
        alfa = a
    return (*nova, alfa)


def main():
    pygame.init()
    pygame.display.set_mode((1, 1))
    folha = pygame.image.load(ORIGEM).convert_alpha()
    for y in range(folha.get_height()):
        for x in range(folha.get_width()):
            folha.set_at((x, y), estilizar(tuple(folha.get_at((x, y)))))
    DESTINO.parent.mkdir(parents=True, exist_ok=True)
    pygame.image.save(folha, DESTINO)
    print("ok", DESTINO)


if __name__ == "__main__":
    main()
