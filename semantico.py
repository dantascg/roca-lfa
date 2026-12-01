"""
Análise semântica: verifica regras que dependem do contexto.

Exemplos de erros que só aparecem aqui:
  - usar uma variável que não foi declarada
  - declarar a mesma variável duas vezes no mesmo bloco
  - plante(norte);     -> norte é uma direção, não uma planta
  - mova(milho);       -> milho é uma planta, não uma direção
  - "oi" + 3           -> não dá pra somar texto com número
  - se (5) { ... }     -> a condição precisa ser verdadeiro/falso

Essas regras dependem do que foi declarado antes. Por isso, usamos uma
tabela de símbolos; uma GLC sozinha não consegue verificá-las.

Tipos da linguagem: inteiro, texto, logico, direcao, planta
"""
from erros import ErroRoca


class AnalisadorSemantico:
    def __init__(self):
        # cada bloco abre um escopo novo.
        self.escopos = [{}]
        self.erros = []
        self.tabela = []    # registro das variáveis

    # ---------------- tabela de símbolos ----------------
    def procura(self, nome):
        """Procura do escopo mais interno ao mais externo."""
        for escopo in reversed(self.escopos):
            if nome in escopo:
                return escopo[nome]
        return None

    def erro(self, mensagem, tok):
        self.erros.append(ErroRoca("SEMÂNTICO", mensagem, tok.linha, tok.coluna))

    # ---------------- comandos ----------------
    def visita(self, no):
        t = no.tipo

        if t == "programa":
            for filho in no.filhos:
                self.visita(filho)

        elif t == "bloco":
            self.escopos.append({})
            for filho in no.filhos:
                self.visita(filho)
            self.escopos.pop()

        elif t == "declaracao":
            tipo = self.tipo_de(no.filhos[0])
            if no.valor in self.escopos[-1]:
                self.erro(f"variável '{no.valor}' já foi declarada neste bloco", no.token)
            else:
                self.escopos[-1][no.valor] = tipo
                self.tabela.append((no.valor, tipo, len(self.escopos) - 1, no.token.linha))

        elif t == "atribuicao":
            tipo_atual = self.procura(no.valor)
            tipo_novo = self.tipo_de(no.filhos[0])
            if tipo_atual is None:
                self.erro(f"variável '{no.valor}' não foi declarada (use 'var {no.valor} = ...;')", no.token)
            elif "erro" not in (tipo_atual, tipo_novo) and tipo_atual != tipo_novo:
                self.erro(f"'{no.valor}' é do tipo {tipo_atual} e não pode receber {tipo_novo}", no.token)

        elif t == "relate":
            self.tipo_de(no.filhos[0])       # qualquer tipo pode ser mostrado

        elif t == "mova":
            self.exige(no, "direcao", "uma direção (norte, sul, leste ou oeste)")

        elif t == "plante":
            self.exige(no, "planta", "uma planta (milho, abobora ou trigo)")

        elif t == "espere":
            self.exige(no, "inteiro", "um número de turnos")

        elif t == "colha":
            pass

        elif t in ("se", "enquanto"):
            tipo = self.tipo_de(no.filhos[0])
            if tipo not in ("logico", "erro"):
                self.erro(f"a condição do '{t}' precisa ser verdadeiro/falso, mas é {tipo}", no.token)
            for filho in no.filhos[1:]:
                self.visita(filho)

    def exige(self, no, tipo_esperado, descricao):
        """Confere o tipo do argumento."""
        arg = no.filhos[0]
        if arg.tipo == "id" and self.procura(arg.valor) is None:
            # identificador não declarado usado como argumento.
            self.erro(f"'{arg.valor}' não é válido em '{no.tipo}': esperado {descricao}", arg.token)
            return
        tipo = self.tipo_de(arg)
        if tipo not in (tipo_esperado, "erro"):
            self.erro(f"'{no.tipo}' espera {descricao}, mas recebeu {tipo}", no.token)

    # expressões: calcula o tipo.
    def tipo_de(self, no):
        t = no.tipo
        if t == "numero":
            return "inteiro"
        if t == "texto":
            return "texto"
        if t in ("logico", "sensor"):
            return "logico"
        if t == "direcao":
            return "direcao"
        if t == "planta":
            return "planta"
        if t == "id":
            tipo = self.procura(no.valor)
            if tipo is None:
                self.erro(f"variável '{no.valor}' não foi declarada", no.token)
                return "erro"
            return tipo

        if t == "unario":
            tipo = self.tipo_de(no.filhos[0])
            esperado = "inteiro" if no.valor == "-" else "logico"
            if tipo not in (esperado, "erro"):
                self.erro(f"o operador '{no.valor}' precisa de {esperado}, mas recebeu {tipo}", no.token)
                return "erro"
            return esperado

        # operador binário.
        a = self.tipo_de(no.filhos[0])
        b = self.tipo_de(no.filhos[1])
        if "erro" in (a, b):
            return "erro"
        op = no.valor

        if op == "/" and no.filhos[1].tipo == "numero" and no.filhos[1].valor == 0:
            self.erro("divisão por zero", no.token)
            return "erro"
        if op == "+" and a == b == "texto":
            return "texto"                                  # concatenação
        if op in ("+", "-", "*", "/"):
            if a == b == "inteiro":
                return "inteiro"
            self.erro(f"não dá para fazer '{op}' entre {a} e {b}", no.token)
            return "erro"
        if op in ("==", "!="):
            if a != b:
                self.erro(f"comparação '{op}' entre tipos diferentes ({a} e {b})", no.token)
                return "erro"
            return "logico"
        if op in ("<", ">", "<=", ">="):
            if a == b == "inteiro":
                return "logico"
            self.erro(f"'{op}' só compara números, mas recebeu {a} e {b}", no.token)
            return "erro"
        if op in ("e", "ou"):
            if a == b == "logico":
                return "logico"
            self.erro(f"'{op}' precisa de verdadeiro/falso dos dois lados, mas recebeu {a} e {b}", no.token)
            return "erro"
        return "erro"


def analisar_semantico(arvore):
    """Devolve os erros e a tabela de símbolos."""
    sem = AnalisadorSemantico()
    sem.visita(arvore)
    return sem.erros, sem.tabela
