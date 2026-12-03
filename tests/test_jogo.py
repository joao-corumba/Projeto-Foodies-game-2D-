import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
import pygame
import pytest

pygame.init()
pygame.display.set_mode((1, 1))

import config  # noqa: E402
from src.entidades.comida import ComidaJunk, ComidaJunkAgressiva, ComidaSaudavel  # noqa: E402
from src.entidades.inimigo import Chefe, Inimigo  # noqa: E402
from src.entidades.jogador import Jogador  # noqa: E402
from src.gerador_comida import GeradorComida  # noqa: E402
from src.hud import HUD  # noqa: E402
from src.pontuacao import Pontuacao, RepositorioRecorde  # noqa: E402


@pytest.fixture
def pont(tmp_path):
    return Pontuacao(RepositorioRecorde(tmp_path / "r.json"))


def junk():
    return ComidaJunk("Cookie", "bad_cookie", "msg", (0, 0), (0, 0))


def test_saudavel_da_pontos_e_nao_rebate(pont):
    j = Jogador()
    c = ComidaSaudavel("Maçã", "good_apple", "msg", (0, 0), (0, 0))
    assert not c.pode_ser_rebatida()
    c.ao_comer(j, pont)
    assert pont.pontuacao > 0 and j.vida == j.vida_maxima


def test_junk_tira_vida_com_invencibilidade(pont):
    j = Jogador()
    junk().ao_comer(j, pont)
    junk().ao_comer(j, pont)
    assert j.vida == j.vida_maxima - 1


def test_junk_rebatida_nao_machuca(pont):
    j = Jogador()
    c = junk()
    c.rebater(1)
    assert not c.pode_ser_rebatida()
    c.ao_comer(j, pont)
    assert j.vida == j.vida_maxima


def test_junk_engorda_ate_gordo_c(pont):
    j = Jogador()
    assert j.nome_estagio == "Normal"
    for esperado in ("Gordo A", "Gordo B", "Gordo C"):
        j.invencivel = 0
        junk().ao_comer(j, pont)
        assert j.nome_estagio == esperado
    j.invencivel = 0
    junk().ao_comer(j, pont)
    assert not j.vivo


def test_junk_agressiva_entra_pelo_lado_certo():
    esquerda = ComidaJunkAgressiva("Pizza", "pizza", "msg", 1, 300)
    direita = ComidaJunkAgressiva("Pizza", "pizza", "msg", -1, 300)
    assert esquerda.posicao.x < 0 < esquerda.vel.x
    assert direita.posicao.x > config.LARGURA > 0 > direita.vel.x


def test_so_chefe_emagrece_ao_ser_derrotado():
    j = Jogador()
    j.vida = 1
    Inimigo(j).ao_ser_derrotado(j, HUD())
    assert j.vida == 1
    Chefe(j, GeradorComida(), pygame.sprite.Group()).ao_ser_derrotado(j, HUD())
    assert j.vida == 3


def test_comidas_principais_saem_mais():
    import random
    from src.gerador_comida import PRINCIPAIS_JUNK, PRINCIPAIS_SAUDAVEIS
    random.seed(0)
    g = GeradorComida()
    nomes = [g.gerar_comida_saudavel().nome for _ in range(500)] + [g.gerar_comida_junk().nome for _ in range(500)]
    principais = {n for n, _, _ in PRINCIPAIS_SAUDAVEIS + PRINCIPAIS_JUNK}
    assert sum(n in principais for n in nomes) / len(nomes) > 0.6


def test_golpes_rebatem_para_o_lado_certo():
    from src.entidades.golpe_faca import GolpeFaca
    j = Jogador()
    for lado, sinal in (("esquerda", -1), ("direita", 1), ("cima", 0)):
        golpe = GolpeFaca(j, lado)
        c = ComidaJunk("Cookie", "bad_cookie", "msg", golpe.rect.center, (0, 200))
        assert golpe.rect.colliderect(c.rect)
        c.rebater(golpe.direcao)
        assert c.vel.y < 0 and (c.vel.x > 0) - (c.vel.x < 0) == sinal


def test_golpe_lateral_vira_o_boneco_e_respeita_recarga():
    j = Jogador()
    assert j.atacar("esquerda") is not None and j.direcao == -1
    assert j.atacar("direita") is None
