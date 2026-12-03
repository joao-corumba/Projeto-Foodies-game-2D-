from functools import cache

import pygame

import config

LIMITES_PULO = (-500, 0, 400)


@cache
def carregar_sprites():
    pasta = config.SPRITES / "jogador"

    def img(nome):
        return pygame.image.load(pasta / f"{nome}.png").convert_alpha()

    return {
        "andar": [img("normal_1"), img("normal_2")],
        "pulo": [img(f"pula_{i}") for i in range(1, 5)],
        "gordo": [img(f"gordo_{c}") for c in "abc"],
    }


class AnimadorJogador:
    def __init__(self):
        self.sprites = carregar_sprites()
        self.tempo = 0.0

    def quadro_inicial(self):
        return self.sprites["andar"][0]

    def quadro(self, jogador, dt):
        self.tempo += dt
        if jogador.estagio:
            img = self.sprites["gordo"][jogador.estagio - 1]
        elif not jogador.no_chao:
            img = self.sprites["pulo"][sum(jogador.vel_y >= limite for limite in LIMITES_PULO)]
        else:
            img = self.sprites["andar"][int(self.tempo * 6) % 2 if jogador.andando else 0]
        return pygame.transform.flip(img, True, False) if jogador.direcao < 0 else img
