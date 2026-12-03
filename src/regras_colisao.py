import pygame

import config


class RegrasColisao:
    def __init__(self, jogador, comidas, inimigos, chefes, golpes, pontuacao, hud):
        self.jogador = jogador
        self.comidas = comidas
        self.inimigos = inimigos
        self.chefes = chefes
        self.golpes = golpes
        self.pontuacao = pontuacao
        self.hud = hud

    def verificar(self):
        self._jogador_come()
        self._golpe_acerta()
        self._junk_rebatida_acerta_chefe()
        self._inimigo_encosta()

    def _jogador_come(self):
        for comida in pygame.sprite.spritecollide(self.jogador, self.comidas, False):
            if comida.rebatida:
                continue
            comida.kill()
            if msg := comida.ao_comer(self.jogador, self.pontuacao):
                self.hud.mostrar(msg, comida.cor_mensagem)

    def _golpe_acerta(self):
        for golpe in self.golpes:
            direcao = golpe.direcao
            for comida in pygame.sprite.spritecollide(golpe, self.comidas, False):
                if comida.pode_ser_rebatida():
                    comida.rebater(direcao)
                    self.pontuacao.ganhar_pontos(config.PONTOS_REBATER)
            alvos = pygame.sprite.spritecollide(golpe, self.inimigos, False)
            alvos += pygame.sprite.spritecollide(golpe, self.chefes, False)
            for alvo in alvos:
                if alvo not in golpe.acertados:
                    golpe.acertados.add(alvo)
                    self._ferir(alvo, direcao)

    def _junk_rebatida_acerta_chefe(self):
        chefe = self.chefes.sprite
        if not chefe:
            return
        for comida in pygame.sprite.spritecollide(chefe, self.comidas, False):
            if comida.rebatida:
                comida.kill()
                self._ferir(chefe)

    def _inimigo_encosta(self):
        j = self.jogador
        for inimigo in pygame.sprite.spritecollide(j, self.inimigos, False):
            if j.levar_dano(inimigo.dano):
                self.pontuacao.quebrar_combo()
                inimigo.levar_golpe(0, 1 if inimigo.posicao.x > j.posicao.x else -1)

    def _ferir(self, alvo, direcao=0):
        alvo.levar_golpe(1, direcao)
        if not alvo.vivo:
            self.pontuacao.ganhar_pontos(alvo.pontos)
            alvo.ao_ser_derrotado(self.jogador, self.hud)
