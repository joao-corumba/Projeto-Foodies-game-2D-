import os
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
import pygame

RAIZ = Path(__file__).resolve().parent.parent
ORIGEM = RAIZ / "assets" / "originais" / "burger_spritesheet.png"
DESTINO = RAIZ / "assets" / "sprites" / "inimigo" / "burger_mau.png"
QUADRO = 32

CONTORNO = (25, 0, 0)
OLHO = (255, 30, 30)
BRILHO = (255, 200, 120)
SOMBRANCELHA = (20, 0, 0)
BOCA = (40, 0, 0)
DENTE = (240, 235, 220)

SOMBRANCELHA_ESQ = [(-1, -2), (0, -1), (1, -1), (2, 0)]
BOCA_PIXELS = [(3, 1), (4, 1), (5, 1), (6, 1), (2, 2), (3, 2), (4, 2), (5, 2), (6, 2), (7, 2)]
DENTES = [(3, 1), (5, 1), (4, 2), (6, 2)]


def escurecer(cor):
    r, g, b, a = cor
    if a == 0:
        return cor
    if (r, g, b) == (255, 255, 255):
        return (*CONTORNO, a)
    return (min(255, int(r * 0.7 + 25)), int(g * 0.55), int(b * 0.5), a)


def pintar(img, x, y, cor):
    if 0 <= x < img.get_width() and 0 <= y < img.get_height():
        img.set_at((x, y), cor)


def assustar_quadro(quadro):
    olhos = [(x, y) for y in range(QUADRO) for x in range(QUADRO) if quadro.get_at((x, y)) == (0, 0, 0, 255)]
    bochechas = {(216, 135, 106)}
    for y in range(QUADRO):
        for x in range(QUADRO):
            c = quadro.get_at((x, y))
            if c[:3] in bochechas:
                c = pygame.Color(216, 178, 112, c[3])
            quadro.set_at((x, y), escurecer(tuple(c)))
    if not olhos:
        return
    esquerdo = [p for p in olhos if p[0] < QUADRO // 2]
    direito = [p for p in olhos if p[0] >= QUADRO // 2]
    for x, y in olhos:
        pintar(quadro, x, y, OLHO)
    if esquerdo and direito:
        lx, ly = min(esquerdo, key=lambda p: (p[1], p[0]))
        rx = max(p[0] for p in direito)
        eixo = lx + rx
        for dx, dy in SOMBRANCELHA_ESQ:
            pintar(quadro, lx + dx, ly + dy, SOMBRANCELHA)
            pintar(quadro, eixo - (lx + dx), ly + dy, SOMBRANCELHA)
        pintar(quadro, lx, ly, BRILHO)
        pintar(quadro, eixo - lx, ly, BRILHO)
        for dx, dy in BOCA_PIXELS:
            pintar(quadro, lx + dx, ly + dy, DENTE if (dx, dy) in DENTES else BOCA)


def main():
    pygame.init()
    pygame.display.set_mode((1, 1))
    folha = pygame.image.load(ORIGEM).convert_alpha()
    for y in range(0, folha.get_height(), QUADRO):
        for x in range(0, folha.get_width(), QUADRO):
            quadro = folha.subsurface((x, y, QUADRO, QUADRO))
            assustar_quadro(quadro)
    DESTINO.parent.mkdir(parents=True, exist_ok=True)
    pygame.image.save(folha, DESTINO)
    print("ok", DESTINO)


if __name__ == "__main__":
    main()
