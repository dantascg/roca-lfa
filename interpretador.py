"""
Interpretador da fazenda.

Executa um programa analisado numa fazenda 5x5.
Cada comando gasta um turno e as plantas crescem a cada turno.

Regras da fazenda:
  - posição inicial: linha 0, coluna 0
  - norte = cima, sul = baixo, leste = direita, oeste = esquerda
  - ao sair por uma borda, o drone aparece do outro lado
  - turnos para ficar pronto: trigo 2, milho 3, abobora 5
  - colha() só colhe plantas prontas

Ligação com a matéria:
  - cada canteiro é um AUTÔMATO FINITO: vazio -> broto -> pronto -> vazio
  - o drone e a grade lembram o cabeçote da MÁQUINA DE TURING
  - um 'enquanto' pode não terminar (PROBLEMA DA PARADA), então há limite de passos
"""

TAMANHO = 5
TEMPO_CRESCER = {"trigo": 2, "milho": 3, "abobora": 5}
MOVIMENTOS = {"norte": (-1, 0), "sul": (1, 0), "leste": (0, 1), "oeste": (0, -1)}
LIMITE_PASSOS = 5000


class ErroExecucao(Exception):
    pass


class Fazenda:
    def __init__(self):
        # None representa vazio; [planta, idade] representa um canteiro ocupado.
        self.canteiros = [[None] * TAMANHO for _ in range(TAMANHO)]
        self.linha = 0
        self.coluna = 0
        self.colhidos = {"milho": 0, "abobora": 0, "trigo": 0}
        self.turno = 0

    def canteiro_atual(self):
        return self.canteiros[self.linha][self.coluna]

    def passa_turno(self):
        self.turno += 1
        for lin in self.canteiros:
            for c in lin:
                if c is not None:
                    c[1] += 1

    def esta_pronto(self, canteiro):
        return canteiro is not None and canteiro[1] >= TEMPO_CRESCER[canteiro[0]]

    def foto(self):
        """Devolve uma cópia do estado atual."""
        grade = []
        for lin in self.canteiros:
            linha = []
            for c in lin:
                if c is None:
                    linha.append(None)
                else:
                    linha.append((c[0], "pronto" if self.esta_pronto(c) else "broto"))
            grade.append(linha)
        return {"grade": grade, "drone": (self.linha, self.coluna),
                "colhidos": dict(self.colhidos), "turno": self.turno}

    def desenhar_texto(self):
        """Desenha a fazenda no terminal."""
        simbolos = {"milho": "m", "abobora": "a", "trigo": "t"}
        linhas = []
        for i, lin in enumerate(self.canteiros):
            partes = []
            for j, c in enumerate(lin):
                if c is None:
                    s = "."
                else:
                    s = simbolos[c[0]]
                    if self.esta_pronto(c):
                        s = s.upper()
                if (i, j) == (self.linha, self.coluna):
                    s = "[" + s + "]"
                else:
                    s = " " + s + " "
                partes.append(s)
            linhas.append("".join(partes))
        return "\n".join(linhas)


class Interpretador:
    def __init__(self):
        self.fazenda = Fazenda()
        self.escopos = [{}]
        self.saidas = []          # valores mostrados por relate()
        self.quadros = []         # fotos da fazenda
        self.passos = 0

    def registra(self, no):
        self.quadros.append((no.token.linha if no.token else 0, self.fazenda.foto()))

    def conta_passo(self, no):
        self.passos += 1
        if self.passos > LIMITE_PASSOS:
            raise ErroExecucao(
                f"execução interrompida na linha {no.token.linha}: mais de {LIMITE_PASSOS} passos. "
                "Possível laço infinito (lembra do Problema da Parada?)")

    # Variáveis.
    def procura_escopo(self, nome):
        for escopo in reversed(self.escopos):
            if nome in escopo:
                return escopo
        return None

    # Comandos.
    def executa(self, no):
        t = no.tipo
        f = self.fazenda

        if t in ("programa", "bloco"):
            if t == "bloco":
                self.escopos.append({})
            for filho in no.filhos:
                self.executa(filho)
            if t == "bloco":
                self.escopos.pop()

        elif t == "declaracao":
            self.escopos[-1][no.valor] = self.avalia(no.filhos[0])

        elif t == "atribuicao":
            self.procura_escopo(no.valor)[no.valor] = self.avalia(no.filhos[0])

        elif t == "relate":
            valor = self.avalia(no.filhos[0])
            if isinstance(valor, bool):
                valor = "verdadeiro" if valor else "falso"
            self.saidas.append(str(valor))

        elif t == "mova":
            dl, dc = MOVIMENTOS[self.avalia(no.filhos[0])]
            f.linha = (f.linha + dl) % TAMANHO
            f.coluna = (f.coluna + dc) % TAMANHO
            f.passa_turno()
            self.registra(no)

        elif t == "plante":
            if f.canteiro_atual() is None:
                f.canteiros[f.linha][f.coluna] = [self.avalia(no.filhos[0]), 0]
            f.passa_turno()
            self.registra(no)

        elif t == "colha":
            c = f.canteiro_atual()
            if f.esta_pronto(c):
                f.colhidos[c[0]] += 1
                f.canteiros[f.linha][f.coluna] = None
            f.passa_turno()
            self.registra(no)

        elif t == "espere":
            for _ in range(max(0, self.avalia(no.filhos[0]))):
                f.passa_turno()
                self.registra(no)

        elif t == "se":
            if self.avalia(no.filhos[0]):
                self.executa(no.filhos[1])
            elif len(no.filhos) == 3:
                self.executa(no.filhos[2])

        elif t == "enquanto":
            while self.avalia(no.filhos[0]):
                self.conta_passo(no)
                self.executa(no.filhos[1])

    # Expressões.
    def avalia(self, no):
        t = no.tipo
        if t in ("numero", "texto", "logico", "direcao", "planta"):
            return no.valor
        if t == "id":
            return self.procura_escopo(no.valor)[no.valor]
        if t == "sensor":
            c = self.fazenda.canteiro_atual()
            return self.fazenda.esta_pronto(c) if no.valor == "pronto" else c is None
        if t == "unario":
            v = self.avalia(no.filhos[0])
            return -v if no.valor == "-" else not v

        op = no.valor
        if op == "e":       # avaliação em curto-circuito
            return self.avalia(no.filhos[0]) and self.avalia(no.filhos[1])
        if op == "ou":
            return self.avalia(no.filhos[0]) or self.avalia(no.filhos[1])
        a = self.avalia(no.filhos[0])
        b = self.avalia(no.filhos[1])
        if op == "+":
            return a + b
        if op == "-":
            return a - b
        if op == "*":
            return a * b
        if op == "/":
            if b == 0:
                raise ErroExecucao(f"divisão por zero na linha {no.token.linha}")
            return a // b       # divisão inteira
        return {"==": a == b, "!=": a != b, "<": a < b,
                ">": a > b, "<=": a <= b, ">=": a >= b}[op]


def executar(arvore):
    """Executa o programa e devolve o interpretador e o erro, se houver."""
    interp = Interpretador()
    interp.quadros.append((0, interp.fazenda.foto()))     # quadro inicial
    try:
        interp.executa(arvore)
        return interp, None
    except ErroExecucao as e:
        return interp, str(e)
