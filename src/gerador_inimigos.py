import config
from src.entidades.inimigo import Chefe, Inimigo


class GeradorInimigos:
    def __init__(self, jogador, gerador_comida, comidas, inimigos, chefes):
        self.jogador = jogador
        self.gerador_comida = gerador_comida
        self.comidas = comidas
        self.inimigos = inimigos
        self.chefes = chefes
        self.t_inimigo = config.INTERVALO_INIMIGO
        self.proximo_chefe = config.PONTOS_PRIMEIRO_CHEFE
        self.nivel_chefe = 0

    def atualizar(self, dt, tempo, pontos):
        if self.chefes:
            return None
        if pontos >= self.proximo_chefe:
            self.nivel_chefe += 1
            self.chefes.add(Chefe(self.jogador, self.gerador_comida, self.comidas, self.nivel_chefe))
            self.proximo_chefe += config.INTERVALO_CHEFE
            return "Um CHEFE apareceu!"
        self.t_inimigo -= dt
        if self.t_inimigo <= 0:
            self.t_inimigo = max(6, config.INTERVALO_INIMIGO - tempo / 20)
            self.inimigos.add(Inimigo(self.jogador, velocidade=150 + tempo))
        return None
