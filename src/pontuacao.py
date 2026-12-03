import json
from dataclasses import dataclass
from pathlib import Path

ARQUIVO_RECORDE = Path(__file__).resolve().parent.parent / "highscore.json"


class RepositorioRecorde:
    def __init__(self, arquivo=ARQUIVO_RECORDE):
        self.arquivo = Path(arquivo)

    def carregar(self):
        try:
            return int(json.loads(self.arquivo.read_text())["recorde"])
        except (OSError, ValueError, KeyError, TypeError):
            return 0

    def salvar(self, recorde):
        try:
            self.arquivo.write_text(json.dumps({"recorde": recorde}))
        except OSError:
            pass


@dataclass
class ResultadoPartida:
    pontuacao: int = 0
    recorde: int = 0
    novo_recorde: bool = False


class Pontuacao:
    def __init__(self, repositorio):
        self.repositorio = repositorio
        self.recorde = repositorio.carregar()
        self.reiniciar()

    @property
    def multiplicador(self):
        return 1 + min(self.combo // 5, 3)

    def ganhar_pontos(self, pontos, combo=False):
        if combo:
            self.combo += 1
            pontos *= self.multiplicador
        self.pontuacao += pontos

    def quebrar_combo(self):
        self.combo = 0

    def reiniciar(self):
        self.pontuacao = 0
        self.combo = 0

    def salvar_recorde(self):
        if self.pontuacao <= self.recorde:
            return False
        self.recorde = self.pontuacao
        self.repositorio.salvar(self.recorde)
        return True

    def resultado(self, novo_recorde):
        return ResultadoPartida(self.pontuacao, self.recorde, novo_recorde)
