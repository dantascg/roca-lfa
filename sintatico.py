"""
Análise sintática por descida recursiva.

Confere a ordem dos tokens segundo a gramática e monta a árvore sintática.
Cada não-terminal da gramática corresponde a uma função.

Gramática (resumo; a versão completa está no relatório):
  Programa  → ListaCmd
  ListaCmd  → Cmd ListaCmd | ε
  Cmd       → var id = Expr ;
            | id = Expr ;
            | relate ( Expr ) ;
            | mova ( Expr ) ;
            | plante ( Expr ) ;
            | colha ( ) ;
            | espere ( Expr ) ;
            | se ( Expr ) Bloco Senao
            | enquanto ( Expr ) Bloco
  Senao     → senao Bloco | ε
  Bloco     → { ListaCmd }
  Expr      → ExprE ( ou ExprE )*
  ExprE     → Rel ( e Rel )*
  Rel       → Soma ( OpRel Soma )?
  Soma      → Termo ( (+|-) Termo )*
  Termo     → Fator ( (*|/) Fator )*
  Fator     → numero | texto | verdadeiro | falso | direcao | planta
            | pronto ( ) | vazio ( ) | id | ( Expr ) | - Fator | nao Fator
"""
from erros import ErroRoca


class No:
    """Um nó da árvore sintática."""

    def __init__(self, tipo, valor=None, filhos=None, token=None):
        self.tipo = tipo            # ex.: "enquanto", "binario", "numero"
        self.valor = valor          # ex.: "+", "milho", 5
        self.filhos = filhos or []
        self.token = token          # token de origem (para saber a linha)

    def rotulo(self):
        return self.tipo if self.valor is None else f"{self.tipo} {self.valor}"

    def imprimir(self, prefixo="", ultimo=True):
        print(prefixo + ("└── " if ultimo else "├── ") + self.rotulo())
        prefixo += "    " if ultimo else "│   "
        for k, filho in enumerate(self.filhos):
            filho.imprimir(prefixo, k == len(self.filhos) - 1)


OPERADORES_RELACIONAIS = ("IGUAL", "DIFERENTE", "MENOR", "MAIOR", "MENOR_IGUAL", "MAIOR_IGUAL")

# comandos do tipo  palavra ( Expr ) ;
COMANDOS_COM_ARGUMENTO = {"RELATE": "relate", "MOVA": "mova", "PLANTE": "plante", "ESPERE": "espere"}


class AnalisadorSintatico:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    @property
    def atual(self):
        return self.tokens[self.pos]

    def descreve(self, tok):
        return "fim do arquivo" if tok.tipo == "FIM" else f"'{tok.lexema}'"

    def consome(self, tipo, esperado):
        """Consome o token esperado ou lança erro sintático."""
        tok = self.atual
        if tok.tipo != tipo:
            raise ErroRoca("SINTÁTICO", f"esperado {esperado}, encontrado {self.descreve(tok)}", tok.linha, tok.coluna)
        self.pos += 1
        return tok

    # Programa → ListaCmd
    def programa(self):
        comandos = self.lista_comandos()
        self.consome("FIM", "fim do arquivo")
        return No("programa", filhos=comandos)

    # ListaCmd → Cmd ListaCmd | ε
    def lista_comandos(self):
        comandos = []
        while self.atual.tipo not in ("FIM", "FECHA_CHAVE"):
            comandos.append(self.comando())
        return comandos

    def comando(self):
        tok = self.atual

        if tok.tipo == "VAR":                                  # var id = Expr ;
            self.consome("VAR", "'var'")
            nome = self.consome("ID", "um nome de variável depois de 'var'")
            self.consome("ATRIBUICAO", "'='")
            valor = self.expressao()
            self.consome("PONTO_VIRGULA", "';'")
            return No("declaracao", nome.lexema, [valor], nome)

        if tok.tipo == "ID":                                   # id = Expr ;
            nome = self.consome("ID", "um identificador")
            self.consome("ATRIBUICAO", "'='")
            valor = self.expressao()
            self.consome("PONTO_VIRGULA", "';'")
            return No("atribuicao", nome.lexema, [valor], nome)

        if tok.tipo in COMANDOS_COM_ARGUMENTO:                 # mova/plante/espere/relate ( Expr ) ;
            self.pos += 1
            self.consome("ABRE_PAR", "'('")
            arg = self.expressao()
            self.consome("FECHA_PAR", "')'")
            self.consome("PONTO_VIRGULA", "';'")
            return No(COMANDOS_COM_ARGUMENTO[tok.tipo], filhos=[arg], token=tok)

        if tok.tipo == "COLHA":                                # colha ( ) ;
            self.consome("COLHA", "'colha'")
            self.consome("ABRE_PAR", "'('")
            self.consome("FECHA_PAR", "')'")
            self.consome("PONTO_VIRGULA", "';'")
            return No("colha", token=tok)

        if tok.tipo == "SE":                                   # se ( Expr ) Bloco Senao
            self.consome("SE", "'se'")
            self.consome("ABRE_PAR", "'('")
            condicao = self.expressao()
            self.consome("FECHA_PAR", "')'")
            filhos = [condicao, self.bloco()]
            if self.atual.tipo == "SENAO":                     # Senao → senao Bloco | ε
                self.consome("SENAO", "'senao'")
                filhos.append(self.bloco())
            return No("se", filhos=filhos, token=tok)

        if tok.tipo == "ENQUANTO":                             # enquanto ( Expr ) Bloco
            self.consome("ENQUANTO", "'enquanto'")
            self.consome("ABRE_PAR", "'('")
            condicao = self.expressao()
            self.consome("FECHA_PAR", "')'")
            return No("enquanto", filhos=[condicao, self.bloco()], token=tok)

        raise ErroRoca("SINTÁTICO", f"comando inválido começando com {self.descreve(tok)}", tok.linha, tok.coluna)

    # Bloco → { ListaCmd }
    def bloco(self):
        abre = self.consome("ABRE_CHAVE", "'{'")
        comandos = self.lista_comandos()
        self.consome("FECHA_CHAVE", "'}'")
        return No("bloco", filhos=comandos, token=abre)

    # Cada função representa um nível de precedência.

    def expressao(self):                       # ou
        esq = self.expressao_e()
        while self.atual.tipo == "OU":
            op = self.consome("OU", "'ou'")
            esq = No("binario", "ou", [esq, self.expressao_e()], op)
        return esq

    def expressao_e(self):                     # e
        esq = self.relacional()
        while self.atual.tipo == "E":
            op = self.consome("E", "'e'")
            esq = No("binario", "e", [esq, self.relacional()], op)
        return esq

    def relacional(self):                      # == != < > <= >=
        esq = self.soma()
        if self.atual.tipo in OPERADORES_RELACIONAIS:
            op = self.atual
            self.pos += 1
            esq = No("binario", op.lexema, [esq, self.soma()], op)
        return esq

    def soma(self):                            # + -   (associativo à esquerda)
        esq = self.termo()
        while self.atual.tipo in ("MAIS", "MENOS"):
            op = self.atual
            self.pos += 1
            esq = No("binario", op.lexema, [esq, self.termo()], op)
        return esq

    def termo(self):                           # * /
        esq = self.fator()
        while self.atual.tipo in ("VEZES", "DIVIDE"):
            op = self.atual
            self.pos += 1
            esq = No("binario", op.lexema, [esq, self.fator()], op)
        return esq

    def fator(self):
        tok = self.atual
        if tok.tipo == "NUMERO":
            self.pos += 1
            return No("numero", int(tok.lexema), token=tok)
        if tok.tipo == "TEXTO":
            self.pos += 1
            return No("texto", tok.lexema[1:-1], token=tok)   # tira as aspas
        if tok.tipo in ("VERDADEIRO", "FALSO"):
            self.pos += 1
            return No("logico", tok.tipo == "VERDADEIRO", token=tok)
        if tok.tipo == "DIRECAO":
            self.pos += 1
            return No("direcao", tok.lexema, token=tok)
        if tok.tipo == "PLANTA":
            self.pos += 1
            return No("planta", tok.lexema, token=tok)
        if tok.tipo in ("PRONTO", "VAZIO"):                    # sensores: pronto() vazio()
            self.pos += 1
            self.consome("ABRE_PAR", "'('")
            self.consome("FECHA_PAR", "')'")
            return No("sensor", tok.lexema, token=tok)
        if tok.tipo == "ID":
            self.pos += 1
            return No("id", tok.lexema, token=tok)
        if tok.tipo == "ABRE_PAR":                             # ( Expr )
            self.consome("ABRE_PAR", "'('")
            dentro = self.expressao()
            self.consome("FECHA_PAR", "')'")
            return dentro
        if tok.tipo in ("MENOS", "NAO"):                       # - Fator   |   nao Fator
            self.pos += 1
            return No("unario", tok.lexema, [self.fator()], tok)
        raise ErroRoca("SINTÁTICO", f"esperado um valor ou expressão, encontrado {self.descreve(tok)}", tok.linha, tok.coluna)


def analisar_sintatico(tokens):
    """Devolve a árvore ou lança ErroRoca."""
    return AnalisadorSintatico(tokens).programa()
