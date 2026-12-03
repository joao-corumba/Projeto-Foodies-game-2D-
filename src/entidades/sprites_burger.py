from functools import cache

import pygame

import config

QUADRO = 32
PARADO, CORRER, PULAR, CAIR = 1, 2, 3, 4
QUADROS_POR_LINHA = {PARADO: 6, CORRER: 6, PULAR: 2, CAIR: 2}


@cache
def _folha():
    return pygame.image.load(config.SPRITES / "inimigo" / "burger_mau.png").convert_alpha()


@cache
def quadros(linha, escala):
    folha = _folha()
    brutos = [folha.subsurface((i * QUADRO, linha * QUADRO, QUADRO, QUADRO)) for i in range(QUADROS_POR_LINHA[linha])]
    area = brutos[0].get_bounding_rect().unionall([q.get_bounding_rect() for q in brutos[1:]])
    tamanho = (area.width * escala, area.height * escala)
    return [pygame.transform.scale(q.subsurface(area), tamanho) for q in brutos]


class AnimadorBurger:
    def __init__(self, linha, escala, fps):
        self.quadros = quadros(linha, escala)
        self.fps = fps
        self.tempo = 0.0

    @property
    def tamanho(self):
        return self.quadros[0].get_size()

    def quadro(self, dt, virado_esquerda):
        self.tempo += dt
        img = self.quadros[int(self.tempo * self.fps) % len(self.quadros)]
        return pygame.transform.flip(img, True, False) if virado_esquerda else img
