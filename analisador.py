"""
Executa as quatro etapas em sequência:
  texto -> léxico -> pilha -> sintático -> semântico
Se uma etapa encontra erro, as seguintes não rodam.
"""
from lexico import analisar_lexico
from pilha import validar_delimitadores
from sintatico import analisar_sintatico
from semantico import analisar_semantico
from erros import ErroRoca


class Resultado:
    def __init__(self):
        self.aceito = False
        self.etapa_erro = None     # etapa que encontrou o erro
        self.erros = []
        self.tokens = []
        self.arvore = None
        self.tabela = []


def analisar(fonte, mostrar_pilha=False):
    r = Resultado()

    r.tokens, erros = analisar_lexico(fonte)
    if erros:
        r.etapa_erro, r.erros = "LÉXICO", erros
        return r

    erros = validar_delimitadores(r.tokens, mostrar_passos=mostrar_pilha)
    if erros:
        r.etapa_erro, r.erros = "PILHA", erros
        return r

    try:
        r.arvore = analisar_sintatico(r.tokens)
    except ErroRoca as e:
        r.etapa_erro, r.erros = "SINTÁTICO", [e]
        return r

    erros, r.tabela = analisar_semantico(r.arvore)
    if erros:
        r.etapa_erro, r.erros = "SEMÂNTICO", erros
        return r

    r.aceito = True
    return r
