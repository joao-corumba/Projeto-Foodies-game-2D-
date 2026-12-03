import math
import random

import config
from src.entidades.character_body import CharacterBody
from src.entidades.sprites_burger import CORRER, PARADO, AnimadorBurger


class Inimigo(CharacterBody):
    pontos = config.PONTOS_INIMIGO
    dano = 1

    def __init__(self, jogador, vida=2, velocidade=150, animador=None, posicao=None):
        self.animador = animador or AnimadorBurger(CORRER, escala=3, fps=10)
        largura, altura = self.animador.tamanho
        if posicao is None:
            posicao = (random.choice((-largura, config.LARGURA + largura)), config.CHAO_Y - altura / 2)
        super().__init__(posicao, self.animador.tamanho, vida=vida, velocidade=velocidade)
        self.jogador = jogador
        self.empurrao = 0.0
        self.image = self.animador.quadro(0, False)

    def _animar(self, dt):
        self.image = self.animador.quadro(dt, self.jogador.posicao.x < self.posicao.x)

    def levar_golpe(self, dano=1, direcao=1):
        self.empurrao = 500 * direcao
        self.perder_vida(dano)

    def ao_ser_derrotado(self, jogador, hud):
        pass

    def update(self, dt):
        if self.empurrao:
            self.posicao.x += self.empurrao * dt
            self.empurrao = self.empurrao * 0.85 if abs(self.empurrao) > 20 else 0
        else:
            distancia = self.jogador.posicao.x - self.posicao.x
            if abs(distancia) > 4:
                self.posicao.x += math.copysign(self.velocidade * dt, distancia)
        self.sincronizar_rect()
        self._animar(dt)


class Chefe(Inimigo):
    pontos = config.PONTOS_CHEFE

    def __init__(self, jogador, gerador, grupo_comidas, nivel=1):
        super().__init__(jogador, vida=10 + 5 * nivel, velocidade=160 + 20 * nivel,
                         animador=AnimadorBurger(PARADO, escala=6, fps=8), posicao=(config.LARGURA // 2, 120))
        self.atirador = gerador
        self.grupo_comidas = grupo_comidas
        self.intervalo_tiro = max(0.5, 1.6 - 0.2 * nivel)
        self.recarga = self.intervalo_tiro
        self.sentido = 1

    def atirar_comida(self):
        self.grupo_comidas.add(self.atirador.gerar_comida_junk(self.rect.midbottom, self.jogador.posicao, 380))

    def levar_golpe(self, dano=1, direcao=1):
        self.perder_vida(dano)

    def ao_ser_derrotado(self, jogador, hud):
        jogador.curar(2)
        hud.mostrar("Chefe derrotado! Você emagreceu!", config.VERDE)

    def update(self, dt):
        self.posicao.x += self.sentido * self.velocidade * dt
        if not 100 < self.posicao.x < config.LARGURA - 100:
            self.sentido *= -1
        self.recarga -= dt
        if self.recarga <= 0:
            self.atirar_comida()
            self.recarga = self.intervalo_tiro
        self.sincronizar_rect()
        self._animar(dt)
