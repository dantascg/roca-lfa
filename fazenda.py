"""
Roça - interface gráfica (fazenda 5x5 vista de cima).

Uso:
  python fazenda.py                          abre com o exemplo padrão
  python fazenda.py exemplos/02_tres_plantas.roca

À esquerda fica o código (dá para EDITAR ao vivo).
"Executar" analisa o código; se estiver certo, o drone executa na fazenda.
Se tiver erro, a linha com erro fica vermelha e a mensagem aparece embaixo.

Usa só o tkinter, que já vem com o Python.
"""
import os
import sys
import tkinter as tk
from tkinter import ttk

from analisador import analisar
from interpretador import executar, TAMANHO

CELULA = 72            # tamanho de cada quadradinho, em pixels
VELOCIDADE_MS = 250    # tempo entre um quadro e outro da animação

COR_TERRA = "#8bc34a"
COR_TERRA_BORDA = "#689f38"
CORES_PLANTA = {
    "milho": "#fbc02d",     # amarelo
    "abobora": "#f57c00",   # laranja
    "trigo": "#d7b46a",     # dourado claro
}
COR_DRONE = "#263238"

PASTA_EXEMPLOS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "exemplos")


class App:
    def __init__(self, janela, arquivo_inicial):
        self.janela = janela
        janela.title("Roça — fazenda do drone")
        self.animacao = None

        principal = ttk.Frame(janela, padding=10)
        principal.pack(fill="both", expand=True)

# Lado esquerdo: código.
        esquerda = ttk.Frame(principal)
        esquerda.pack(side="left", fill="both", expand=True)

        topo = ttk.Frame(esquerda)
        topo.pack(fill="x")
        ttk.Label(topo, text="Exemplo:").pack(side="left")
        self.exemplos = sorted(f for f in os.listdir(PASTA_EXEMPLOS) if f.endswith(".roca"))
        self.combo = ttk.Combobox(topo, values=self.exemplos, state="readonly", width=32)
        self.combo.pack(side="left", padx=6)
        self.combo.bind("<<ComboboxSelected>>", lambda e: self.carregar(os.path.join(PASTA_EXEMPLOS, self.combo.get())))

        self.texto = tk.Text(esquerda, width=52, height=26, font=("Consolas", 12), undo=True)
        self.texto.pack(fill="both", expand=True, pady=6)
        self.texto.tag_configure("atual", background="#bbdefb")
        self.texto.tag_configure("erro", background="#ffcdd2")

        botoes = ttk.Frame(esquerda)
        botoes.pack(fill="x")
        ttk.Button(botoes, text="▶ Executar", command=self.executar).pack(side="left")
        ttk.Button(botoes, text="■ Parar", command=self.parar).pack(side="left", padx=6)

        # Lado direito: fazenda.
        direita = ttk.Frame(principal, padding=(14, 0, 0, 0))
        direita.pack(side="left", fill="y")

        lado = CELULA * TAMANHO
        self.canvas = tk.Canvas(direita, width=lado, height=lado, bg=COR_TERRA_BORDA, highlightthickness=0)
        self.canvas.pack()

        legenda = "Terra verde | ponto = broto | forma grande = pronto\nAmarelo = milho | Laranja = abóbora | Dourado = trigo"
        ttk.Label(direita, text=legenda, justify="left").pack(anchor="w", pady=(8, 0))

        self.info = ttk.Label(direita, text="", justify="left", font=("Segoe UI", 11))
        self.info.pack(anchor="w", pady=8)

        # Mensagens.
        self.mensagem = tk.Label(janela, text="", anchor="w", justify="left", font=("Segoe UI", 11), padx=10, pady=6)
        self.mensagem.pack(fill="x")

        if arquivo_inicial:
            self.carregar(arquivo_inicial)
        self.desenhar(None)

    # Arquivos.
    def carregar(self, caminho):
        self.parar()
        with open(caminho, encoding="utf-8") as f:
            self.texto.delete("1.0", "end")
            self.texto.insert("1.0", f.read())
        nome = os.path.basename(caminho)
        if nome in self.exemplos:
            self.combo.set(nome)
        self.mostrar("Pronto. Aperte Executar.", "black")

    def mostrar(self, msg, cor):
        self.mensagem.config(text=msg, fg=cor)

    # Desenho.
    def desenhar(self, foto):
        c = self.canvas
        c.delete("all")
        for i in range(TAMANHO):
            for j in range(TAMANHO):
                x, y = j * CELULA, i * CELULA
                c.create_rectangle(x + 2, y + 2, x + CELULA - 2, y + CELULA - 2, fill=COR_TERRA, outline="")
                if foto:
                    canteiro = foto["grade"][i][j]
                    if canteiro:
                        self.desenhar_planta(x, y, canteiro[0], canteiro[1])
        if foto:
            dl, dc = foto["drone"]
            col = foto["colhidos"]
            self.info.config(text=f"Turno: {foto['turno']}\n"
                                  f"Colhidos:\n  milho: {col['milho']}\n  abóbora: {col['abobora']}\n  trigo: {col['trigo']}")
        else:
            dl, dc = 0, 0
            self.info.config(text="Turno: 0")
        x, y = dc * CELULA, dl * CELULA
        c.create_rectangle(x + 8, y + 8, x + CELULA - 8, y + CELULA - 8, outline=COR_DRONE, width=4)
        c.create_rectangle(x + 30, y + 30, x + CELULA - 30, y + CELULA - 30, fill=COR_DRONE, outline="")

    def desenhar_planta(self, x, y, planta, estado):
        c = self.canvas
        cor = CORES_PLANTA[planta]
        meio = CELULA / 2
        if estado == "broto":
            c.create_oval(x + meio - 7, y + meio - 7, x + meio + 7, y + meio + 7, fill=cor, outline="")
        elif planta == "milho":       # espiga: oval alto
            c.create_oval(x + meio - 11, y + 14, x + meio + 11, y + CELULA - 14, fill=cor, outline="#c49000", width=2)
        elif planta == "abobora":     # abóbora: círculo grande
            c.create_oval(x + 14, y + 16, x + CELULA - 14, y + CELULA - 12, fill=cor, outline="#bf5f00", width=2)
            c.create_rectangle(x + meio - 3, y + 10, x + meio + 3, y + 18, fill="#5d4037", outline="")
        else:                         # trigo: três hastes
            for k in (-14, 0, 14):
                c.create_rectangle(x + meio + k - 4, y + 14, x + meio + k + 4, y + CELULA - 14, fill=cor, outline="#a8873c")

    # Execução.
    def executar(self):
        self.parar()
        self.texto.tag_remove("erro", "1.0", "end")
        fonte = self.texto.get("1.0", "end-1c")

        r = analisar(fonte)
        if not r.aceito:
            e = r.erros[0]
            self.texto.tag_add("erro", f"{e.linha}.0", f"{e.linha}.end")
            extras = f"  (+{len(r.erros) - 1} outro(s) erro(s))" if len(r.erros) > 1 else ""
            self.mostrar(f"✗ PROGRAMA REJEITADO — {e}{extras}", "#c62828")
            return

        interp, erro = executar(r.arvore)
        saidas = ("   relate: " + " ".join(interp.saidas)) if interp.saidas else ""
        if erro:
            self.mostrar("⚠ " + erro, "#e65100")
            self.final = ("⚠ " + erro, "#e65100")
        else:
            self.mostrar("✓ PROGRAMA ACEITO — executando...", "#2e7d32")
            self.final = (f"✓ PROGRAMA ACEITO — terminou.{saidas}", "#2e7d32")
        self.quadros = interp.quadros
        self.indice = 0
        self.passo()

    def passo(self):
        if self.indice >= len(self.quadros):
            self.texto.tag_remove("atual", "1.0", "end")
            self.animacao = None
            self.mostrar(*self.final)
            return
        linha, foto = self.quadros[self.indice]
        self.desenhar(foto)
        self.texto.tag_remove("atual", "1.0", "end")
        if linha:
            self.texto.tag_add("atual", f"{linha}.0", f"{linha}.end")
            self.texto.see(f"{linha}.0")
        self.indice += 1
        self.animacao = self.janela.after(VELOCIDADE_MS, self.passo)

    def parar(self):
        if self.animacao:
            self.janela.after_cancel(self.animacao)
            self.animacao = None
        self.texto.tag_remove("atual", "1.0", "end")


def main():
    if len(sys.argv) > 1:
        arquivo = sys.argv[1]
    else:
        arquivo = os.path.join(PASTA_EXEMPLOS, "02_tres_plantas.roca")
    janela = tk.Tk()
    App(janela, arquivo)
    janela.mainloop()


if __name__ == "__main__":
    main()
