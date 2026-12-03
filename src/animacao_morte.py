import pygame

import config


class AnimacaoMorte:
    def __init__(self, jogador):
        self.jogador = jogador
        self.tempo = 0.0
        self.pulou = False
        jogador.invencivel = 0
        self.veu = pygame.Surface(config.RESOLUCAO, pygame.SRCALPHA)

    @property
    def terminou(self):
        return self.pulou and self.jogador.rect.top > config.ALTURA + 200

    def atualizar(self, dt):
        self.tempo += dt
        if self.tempo < config.MORTE_PAUSA:
            return
        j = self.jogador
        if not self.pulou:
            self.pulou = True
            j.vel_y = -config.MORTE_IMPULSO
        j.vel_y += config.GRAVIDADE * dt
        j.posicao.y += j.vel_y * dt
        j.sincronizar_rect()

    def desenhar(self, tela):
        alfa = min(config.MORTE_ESCURIDAO, int(config.MORTE_ESCURIDAO * self.tempo / config.MORTE_PAUSA))
        self.veu.fill((0, 0, 0, alfa))
        tela.blit(self.veu, (0, 0))
        self.jogador.desenhar(tela)
