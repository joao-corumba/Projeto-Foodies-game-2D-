from src.pontuacao import Pontuacao, RepositorioRecorde


def nova(tmp_path):
    return Pontuacao(RepositorioRecorde(tmp_path / "r.json"))


def test_ganhar_pontos(tmp_path):
    p = nova(tmp_path)
    p.ganhar_pontos(10)
    assert p.pontuacao == 10


def test_combo_multiplica_e_quebra(tmp_path):
    p = nova(tmp_path)
    for _ in range(5):
        p.ganhar_pontos(10, combo=True)
    assert p.multiplicador == 2
    p.quebrar_combo()
    assert p.multiplicador == 1


def test_recorde_salvo_e_carregado(tmp_path):
    p = nova(tmp_path)
    p.ganhar_pontos(50)
    assert p.salvar_recorde() is True
    assert nova(tmp_path).recorde == 50
    p.reiniciar()
    p.ganhar_pontos(10)
    assert p.salvar_recorde() is False
    assert p.resultado(False).recorde == 50
