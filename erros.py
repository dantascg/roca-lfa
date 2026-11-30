"""Define a exceção usada pelas etapas do analisador."""


class ErroRoca(Exception):
    """Erro com etapa e posição (linha, coluna)."""

    def __init__(self, etapa, mensagem, linha, coluna):
        super().__init__(f"[{etapa}] Linha {linha}, coluna {coluna}: {mensagem}")
        self.etapa = etapa
        self.mensagem = mensagem
        self.linha = linha
        self.coluna = coluna
