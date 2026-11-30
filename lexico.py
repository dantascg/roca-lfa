"""
Análise léxica: transforma o texto numa lista de tokens.

Conceitos usados:
  - alfabeto: caracteres permitidos
  - expressão regular: formato de cada token
  - AFD: lê o texto caractere por caractere

Expressões regulares dos tokens:
  IDENTIFICADOR = [A-Za-z_][A-Za-z0-9_]*
  NUMERO        = [0-9]+
  TEXTO         = "[^"\\n]*"
  COMENTARIO    = #[^\\n]*         (descartado)
  ESPACO        = [ \\t\\r\\n]+      (descartado)
"""
from erros import ErroRoca

# Palavras reservadas recebem tipos próprios.
PALAVRAS_RESERVADAS = {
    # comandos
    "var": "VAR", "se": "SE", "senao": "SENAO", "enquanto": "ENQUANTO",
    "relate": "RELATE",
    # valores e operadores lógicos
    "verdadeiro": "VERDADEIRO", "falso": "FALSO",
    "e": "E", "ou": "OU", "nao": "NAO",
    # comandos do drone
    "mova": "MOVA", "plante": "PLANTE", "colha": "COLHA", "espere": "ESPERE",
    # sensores do drone
    "pronto": "PRONTO", "vazio": "VAZIO",
}
DIRECOES = {"norte", "sul", "leste", "oeste"}
PLANTAS = {"milho", "abobora", "trigo"}

# Primeiro testa operadores de 2 caracteres, pela regra do maior casamento.
OPERADORES_DUPLOS = {"==": "IGUAL", "!=": "DIFERENTE", "<=": "MENOR_IGUAL", ">=": "MAIOR_IGUAL"}
OPERADORES_SIMPLES = {
    "+": "MAIS", "-": "MENOS", "*": "VEZES", "/": "DIVIDE",
    "=": "ATRIBUICAO", "<": "MENOR", ">": "MAIOR",
}
DELIMITADORES = {
    "(": "ABRE_PAR", ")": "FECHA_PAR",
    "{": "ABRE_CHAVE", "}": "FECHA_CHAVE",
    ";": "PONTO_VIRGULA",
}


class Token:
    def __init__(self, tipo, lexema, linha, coluna):
        self.tipo = tipo
        self.lexema = lexema
        self.linha = linha
        self.coluna = coluna

    def categoria(self):
        """Devolve o nome da categoria do token."""
        if self.lexema in PALAVRAS_RESERVADAS:
            return "palavra reservada"
        nomes = {
            "ID": "identificador", "NUMERO": "número", "TEXTO": "texto",
            "DIRECAO": "direção", "PLANTA": "planta", "FIM": "fim do arquivo",
        }
        if self.tipo in nomes:
            return nomes[self.tipo]
        if self.lexema in DELIMITADORES:
            return "delimitador"
        return "operador"

    def __repr__(self):
        return f"{self.tipo}({self.lexema!r}) @{self.linha}:{self.coluna}"


def eh_letra(c):
    # Aceita letras ASCII e sublinhado.
    return c.isascii() and (c.isalpha() or c == "_")


def eh_digito(c):
    return "0" <= c <= "9"


def analisar_lexico(fonte):
    """Lê o texto e devolve tokens e erros."""
    tokens = []
    erros = []
    i = 0
    linha, coluna = 1, 1

    def avanca():
        """Avança um caractere e atualiza linha e coluna."""
        nonlocal i, linha, coluna
        if fonte[i] == "\n":
            linha += 1
            coluna = 1
        else:
            coluna += 1
        i += 1

    while i < len(fonte):
        c = fonte[i]
        lin_ini, col_ini = linha, coluna

        # Espaços em branco são descartados.
        if c in " \t\r\n":
            avanca()

        # Comentários vão até o fim da linha.
        elif c == "#":
            while i < len(fonte) and fonte[i] != "\n":
                avanca()

        # AFD: q0 --letra--> q1; q1 --letra/dígito--> q1.
        elif eh_letra(c):
            inicio = i
            while i < len(fonte) and (eh_letra(fonte[i]) or eh_digito(fonte[i])):
                avanca()
            palavra = fonte[inicio:i]
            if palavra in PALAVRAS_RESERVADAS:
                tipo = PALAVRAS_RESERVADAS[palavra]
            elif palavra in DIRECOES:
                tipo = "DIRECAO"
            elif palavra in PLANTAS:
                tipo = "PLANTA"
            else:
                tipo = "ID"
            tokens.append(Token(tipo, palavra, lin_ini, col_ini))

        # Número: um ou mais dígitos.
        elif eh_digito(c):
            inicio = i
            while i < len(fonte) and eh_digito(fonte[i]):
                avanca()
            # Número seguido de letra é inválido.
            if i < len(fonte) and eh_letra(fonte[i]):
                while i < len(fonte) and (eh_letra(fonte[i]) or eh_digito(fonte[i])):
                    avanca()
                erros.append(ErroRoca("LÉXICO", f"número mal formado '{fonte[inicio:i]}'", lin_ini, col_ini))
            else:
                tokens.append(Token("NUMERO", fonte[inicio:i], lin_ini, col_ini))

        # Texto entre aspas.
        elif c == '"':
            inicio = i
            avanca()
            while i < len(fonte) and fonte[i] not in '"\n':
                avanca()
            if i < len(fonte) and fonte[i] == '"':
                avanca()
                tokens.append(Token("TEXTO", fonte[inicio:i], lin_ini, col_ini))
            else:
                erros.append(ErroRoca("LÉXICO", "texto sem aspas de fechamento", lin_ini, col_ini))

        # Operadores de 2 caracteres.
        elif fonte[i:i + 2] in OPERADORES_DUPLOS:
            op = fonte[i:i + 2]
            avanca()
            avanca()
            tokens.append(Token(OPERADORES_DUPLOS[op], op, lin_ini, col_ini))

        # Operadores de 1 caractere.
        elif c in OPERADORES_SIMPLES:
            avanca()
            tokens.append(Token(OPERADORES_SIMPLES[c], c, lin_ini, col_ini))

        # Delimitadores.
        elif c in DELIMITADORES:
            avanca()
            tokens.append(Token(DELIMITADORES[c], c, lin_ini, col_ini))

        # Outros caracteres não pertencem ao alfabeto.
        else:
            erros.append(ErroRoca("LÉXICO", f"símbolo desconhecido '{c}'", lin_ini, col_ini))
            avanca()

    tokens.append(Token("FIM", "$", linha, coluna))
    return tokens, erros
