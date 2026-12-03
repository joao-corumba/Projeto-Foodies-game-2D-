from abc import ABC, abstractmethod
from functools import cache

import pygame

import config
from src.entidades.corpo import Corpo


@cache
def sprite_comida(nome_arquivo, tamanho=config.TAMANHO_COMIDA):
    img = pygame.image.load(config.SPRITES / "comidas" / f"{nome_arquivo}.png").convert_alpha()
    return pygame.transform.scale(img, (tamanho, tamanho))


@cache
def sprite_realcado(nome_arquivo, cor):
    sprite = sprite_comida(nome_arquivo)
    margem = config.MARGEM_REALCE
    lado = sprite.get_width() + 2 * margem
    img = pygame.Surface((lado, lado), pygame.SRCALPHA)
    centro = lado // 2
    for raio in range(centro, centro - margem - 8, -2):
        alfa = int(70 * (1 - (raio - (centro - margem - 8)) / (margem + 8)))
        pygame.draw.circle(img, (*cor, alfa), (centro, centro), raio)
    contorno = pygame.mask.from_surface(sprite).outline()
    for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2)):
        pygame.draw.polygon(img, config.BRANCO, [(x + margem + dx, y + margem + dy) for x, y in contorno])
    img.blit(sprite, (margem, margem))
    return img


class Comida(Corpo, ABC):
    cor_mensagem = config.BRANCO
    cor_realce = config.BRANCO
    rebatida = False

    def __init__(self, nome, sprite, mensagem, posicao, vel):
        super().__init__(posicao, (config.TAMANHO_COMIDA, config.TAMANHO_COMIDA))
        self.nome = nome
        self.mensagem = mensagem
        self.vel = pygame.Vector2(vel)
        self.image = sprite_realcado(sprite, self.cor_realce).copy()
        self.rect = self.image.get_rect(center=self.posicao)

    @abstractmethod
    def ao_comer(self, jogador, pontuacao):
        ...

    def pode_ser_rebatida(self):
        return False

    def update(self, dt):
        self.posicao += self.vel * dt
        self.sincronizar_rect()
        if self.rect.top >= config.CHAO_Y or self.fora_da_tela():
            self.kill()


class ComidaSaudavel(Comida):
    cor_mensagem = config.VERDE
    cor_realce = config.REALCE_SAUDAVEL

    def ao_comer(self, jogador, pontuacao):
        pontuacao.ganhar_pontos(config.PONTOS_SAUDAVEL, combo=True)
        return self.mensagem


class ComidaJunk(Comida):
    cor_mensagem = config.VERMELHO
    cor_realce = config.REALCE_JUNK
    dano = config.DANO_JUNK

    def pode_ser_rebatida(self):
        return not self.rebatida

    def rebater(self, direcao):
        self.rebatida = True
        self.vel.update(450 * direcao, -700)
        self.image.set_alpha(160)

    def ao_comer(self, jogador, pontuacao):
        if self.rebatida or not jogador.levar_dano(self.dano):
            return None
        pontuacao.quebrar_combo()
        return self.mensagem

    def update(self, dt):
        if self.rebatida:
            self.vel.y += config.GRAVIDADE * 0.3 * dt
        super().update(dt)


class ComidaJunkAgressiva(ComidaJunk):
    def __init__(self, nome, sprite, mensagem, lado, velocidade):
        x = -30 if lado > 0 else config.LARGURA + 30
        super().__init__(nome, sprite, mensagem, (x, config.CHAO_Y - config.TAMANHO_COMIDA // 2), (velocidade * lado, 0))
