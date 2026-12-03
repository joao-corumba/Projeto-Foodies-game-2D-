import pygame

import config


class Corpo(pygame.sprite.Sprite):
    def __init__(self, posicao, tamanho, cor=(0, 0, 0, 0)):
        super().__init__()
        self.posicao = pygame.Vector2(posicao)
        self.image = pygame.Surface(tamanho, pygame.SRCALPHA)
        self.image.fill(cor)
        self.rect = self.image.get_rect(center=self.posicao)

    def sincronizar_rect(self):
        self.rect.center = round(self.posicao.x), round(self.posicao.y)

    def fora_da_tela(self, margem=120):
        return not self.rect.colliderect(pygame.Rect(-margem, -margem, config.LARGURA + 2 * margem,
                                                     config.ALTURA + 2 * margem))
