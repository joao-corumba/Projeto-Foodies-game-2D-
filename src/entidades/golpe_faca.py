from functools import cache

import pygame

import config

LARGURA_QUADRO = 64
DIRECOES = {"esquerda": -1, "direita": 1, "cima": 0}


@cache
def quadros(lado):
    folha = pygame.image.load(config.SPRITES / "faca" / "golpe.png").convert_alpha()
    altura = folha.get_height()
    tamanho = (int(LARGURA_QUADRO * config.GOLPE_ESCALA), int(altura * config.GOLPE_ESCALA))
    base = [pygame.transform.scale(folha.subsurface((x, 0, LARGURA_QUADRO, altura)), tamanho)
            for x in range(0, folha.get_width(), LARGURA_QUADRO)]
    if lado == "esquerda":
        return [pygame.transform.flip(q, True, False) for q in base]
    if lado == "cima":
        return [pygame.transform.rotate(q, 90) for q in base]
    return base


class GolpeFaca(pygame.sprite.Sprite):
    def __init__(self, jogador, lado="direita"):
        super().__init__()
        self.jogador = jogador
        self.lado = lado
        self.direcao = DIRECOES[lado]
        self.quadros = quadros(lado)
        self.tempo = 0.0
        self.acertados = set()
        self.image = self.quadros[0]
        self.rect = self.image.get_rect()
        self._posicionar()

    def _posicionar(self):
        j = self.jogador.rect
        if self.lado == "cima":
            self.rect.midbottom = (j.centerx, j.top + 25)
        elif self.lado == "direita":
            self.rect.midleft = (j.right - 25, j.centery - 10)
        else:
            self.rect.midright = (j.left + 25, j.centery - 10)

    def update(self, dt):
        self.tempo += dt
        if self.tempo >= config.GOLPE_DURACAO:
            self.kill()
            return
        indice = int(self.tempo / config.GOLPE_DURACAO * len(self.quadros))
        self.image = self.quadros[indice]
        self._posicionar()
