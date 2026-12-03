from src.entidades.corpo import Corpo


class CharacterBody(Corpo):
    def __init__(self, posicao, tamanho, cor=(0, 0, 0, 0), vida=1, velocidade=0):
        super().__init__(posicao, tamanho, cor)
        self.vida = self.vida_maxima = vida
        self.velocidade = velocidade

    @property
    def vivo(self):
        return self.vida > 0

    def perder_vida(self, quantidade=1):
        self.vida = max(0, self.vida - quantidade)
        if not self.vivo:
            self.ao_morrer()

    def ao_morrer(self):
        self.kill()
