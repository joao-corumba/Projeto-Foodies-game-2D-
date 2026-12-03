import pygame

import config
from src.entidades.animador_jogador import AnimadorJogador
from src.entidades.character_body import CharacterBody
from src.entidades.golpe_faca import GolpeFaca

ESTAGIOS = ["Normal", "Gordo A", "Gordo B", "Gordo C"]


class Jogador(CharacterBody):
    HITBOX = (70, 90)

    def __init__(self):
        super().__init__((config.LARGURA // 2, config.CHAO_Y - self.HITBOX[1] / 2), self.HITBOX,
                         vida=config.JOGADOR_VIDA, velocidade=config.JOGADOR_VELOCIDADE)
        self.animador = AnimadorJogador()
        self.image = self.animador.quadro_inicial()
        self.pulo = config.JOGADOR_FORCA_PULO
        self.vel_y = 0.0
        self.no_chao = True
        self.andando = False
        self.direcao = 1
        self.invencivel = 0.0
        self.cooldown_ataque = 0.0

    @property
    def estagio(self):
        return min(self.vida_maxima - self.vida, len(ESTAGIOS) - 1)

    @property
    def nome_estagio(self):
        return ESTAGIOS[self.estagio]

    def _fator_peso(self):
        return 1 - config.JOGADOR_PERDA_POR_ESTAGIO * self.estagio

    def input(self, teclas):
        dx = (teclas[pygame.K_RIGHT] or teclas[pygame.K_d]) - (teclas[pygame.K_LEFT] or teclas[pygame.K_a])
        if dx:
            self.direcao = dx
        self.andando = dx != 0
        return dx

    def pular(self):
        if self.no_chao:
            self.vel_y = -self.pulo * self._fator_peso()
            self.no_chao = False

    def atacar(self, lado):
        if self.cooldown_ataque > 0:
            return None
        if lado != "cima":
            self.direcao = 1 if lado == "direita" else -1
        self.cooldown_ataque = config.GOLPE_COOLDOWN
        return GolpeFaca(self, lado)

    def levar_dano(self, quantidade):
        if self.invencivel > 0:
            return False
        self.perder_vida(quantidade)
        self.invencivel = config.JOGADOR_INVENCIBILIDADE
        return True

    def curar(self, quantidade=1):
        self.vida = min(self.vida_maxima, self.vida + quantidade)

    def ao_morrer(self):
        pass

    def update(self, dt, teclas):
        dx = self.input(teclas)
        meia = self.rect.width / 2
        self.posicao.x = max(meia, min(config.LARGURA - meia,
                                       self.posicao.x + dx * self.velocidade * self._fator_peso() * dt))

        self.vel_y += config.GRAVIDADE * dt
        self.posicao.y += self.vel_y * dt
        chao = config.CHAO_Y - self.rect.height / 2
        if self.posicao.y >= chao:
            self.posicao.y, self.vel_y, self.no_chao = chao, 0, True

        self.invencivel = max(0, self.invencivel - dt)
        self.cooldown_ataque = max(0, self.cooldown_ataque - dt)
        self.sincronizar_rect()
        self.image = self.animador.quadro(self, dt)

    def desenhar(self, tela):
        if self.invencivel > 0 and int(self.invencivel * 15) % 2:
            return
        tela.blit(self.image, self.image.get_rect(midbottom=(self.rect.centerx, self.rect.bottom + 10)))
