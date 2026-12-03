import pygame

import config
from src.animacao_morte import AnimacaoMorte
from src.cenas.cena import Cena
from src.entidades.jogador import Jogador
from src.gerador_comida import GeradorComida
from src.gerador_inimigos import GeradorInimigos
from src.hud import HUD
from src.pontuacao import Pontuacao, RepositorioRecorde
from src.regras_colisao import RegrasColisao
from src.texto import escrever

TECLAS_PULO = (pygame.K_SPACE, pygame.K_w, pygame.K_UP)
TECLAS_GOLPE = {pygame.K_z: "esquerda", pygame.K_x: "cima", pygame.K_c: "direita"}
TECLAS_PAUSA = (pygame.K_ESCAPE, pygame.K_p)


class JogoCena(Cena):
    def __init__(self, gerenciador, pontuacao=None):
        super().__init__(gerenciador)
        self.pontuacao = pontuacao or Pontuacao(RepositorioRecorde())
        self.hud = HUD()
        self.fonte_pausa = pygame.font.Font(None, 80)
        self.fonte = pygame.font.Font(None, 36)
        self.fundo = self._criar_fundo()
        self.veu = pygame.Surface(config.RESOLUCAO, pygame.SRCALPHA)
        self.veu.fill((0, 0, 0, 150))

    @staticmethod
    def _criar_fundo():
        try:
            img = pygame.image.load(config.SPRITES / "fundo" / "cyberpunk_road.png").convert()
            return pygame.transform.scale(img, config.RESOLUCAO)
        except (pygame.error, FileNotFoundError):
            fundo = pygame.Surface(config.RESOLUCAO)
            fundo.fill(config.FUNDO_JOGO)
            return fundo

    def ao_entrar(self):
        self.jogador = Jogador()
        self.comidas = pygame.sprite.Group()
        self.inimigos = pygame.sprite.Group()
        self.chefes = pygame.sprite.GroupSingle()
        self.golpes = pygame.sprite.Group()
        self.gerador = GeradorComida()
        self.gerador_inimigos = GeradorInimigos(self.jogador, self.gerador, self.comidas, self.inimigos, self.chefes)
        self.regras = RegrasColisao(self.jogador, self.comidas, self.inimigos, self.chefes, self.golpes,
                                    self.pontuacao, self.hud)
        self.pontuacao.reiniciar()
        self.tempo = 0.0
        self.pausado = False
        self.morte = None

    def tratar_evento(self, evento):
        if evento.type != pygame.KEYDOWN or self.morte:
            return
        if evento.key in TECLAS_PAUSA:
            self.pausado = not self.pausado
        elif self.pausado:
            if evento.key == pygame.K_m:
                self.trocar_para("menu")
        elif evento.key in TECLAS_PULO:
            self.jogador.pular()
        elif evento.key in TECLAS_GOLPE:
            if golpe := self.jogador.atacar(TECLAS_GOLPE[evento.key]):
                self.golpes.add(golpe)

    def atualizar(self, dt):
        if self.pausado:
            return
        dt = min(dt, config.DT_MAXIMO)
        if self.morte:
            self.morte.atualizar(dt)
            if self.morte.terminou:
                self._fim_de_jogo()
            return
        self.tempo += dt
        self.gerador.dificuldade = 1.0 + self.tempo / 90

        self.jogador.update(dt, pygame.key.get_pressed())
        for grupo in (self.golpes, self.comidas, self.inimigos, self.chefes):
            grupo.update(dt)
        self.gerador.atualizar(dt, self.comidas, com_chefe=bool(self.chefes))
        if aviso := self.gerador_inimigos.atualizar(dt, self.tempo, self.pontuacao.pontuacao):
            self.hud.mostrar(aviso, (255, 90, 220))
        self.hud.atualizar(dt)

        self.regras.verificar()
        if not self.jogador.vivo:
            self.morte = AnimacaoMorte(self.jogador)

    def _fim_de_jogo(self):
        self.gerenciador.resultado = self.pontuacao.resultado(self.pontuacao.salvar_recorde())
        self.trocar_para("game_over")

    def desenhar(self, tela):
        tela.blit(self.fundo, (0, 0))
        for grupo in (self.comidas, self.inimigos, self.chefes):
            grupo.draw(tela)
        self.golpes.draw(tela)
        self.hud.desenhar(tela, self.jogador, self.pontuacao, self.chefes.sprite)
        if self.morte:
            self.morte.desenhar(tela)
            return
        self.jogador.desenhar(tela)

        if self.pausado:
            tela.blit(self.veu, (0, 0))
            cx, cy = config.LARGURA // 2, config.ALTURA // 2
            escrever(tela, self.fonte_pausa, "PAUSADO", (cx, cy - 40), centro=True)
            escrever(tela, self.fonte, "ESC continuar  |  M menu", (cx, cy + 30), centro=True)
