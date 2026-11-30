"""
Bateria de testes obrigatórios (seção 8 do enunciado).
Compara o resultado ESPERADO com o OBTIDO para cada programa.

Uso:  python testes.py
"""
import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from analisador import analisar
from interpretador import executar

PASTA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "exemplos")

# arquivo, objetivo do teste, resultado esperado
CASOS = [
    ("10_minimo.roca",            "Programa válido mínimo (vazio)",           "ACEITO"),
    ("01_fileira_milho.roca",     "Exemplo simples: fileira de milho",        "ACEITO"),
    ("02_tres_plantas.roca",      "Todos os comandos e as 3 plantas",         "ACEITO"),
    ("03_xadrez.roca",            "Fazenda inteira com se/senao",             "ACEITO"),
    ("11_token_invalido.roca",    "Token inválido (@)",                       "LÉXICO"),
    ("12_erro_sintatico.roca",    "Erro sintático (falta ;)",                 "SINTÁTICO"),
    ("22_palavra_reservada.roca", "Palavra reservada como variável",          "SINTÁTICO"),
    ("13_bloco_nao_fechado.roca", "Bloco sem '}'",                            "PILHA"),
    ("14_parenteses.roca",        "Parêntese não fechado",                    "PILHA"),
    ("15_nao_declarada.roca",     "Variável não declarada",                   "SEMÂNTICO"),
    ("16_planta_invalida.roca",   "plante(pedra): planta que não existe",     "SEMÂNTICO"),
    ("17_direcao_errada.roca",    "mova(milho): direção errada",              "SEMÂNTICO"),
    ("18_tipo_incompativel.roca", "Tipo incompatível (inteiro recebe texto)", "SEMÂNTICO"),
    ("19_condicao_numero.roca",   "Condição que não é verdadeiro/falso",      "SEMÂNTICO"),
    ("20_escopo.roca",            "Variável usada fora do seu bloco",         "SEMÂNTICO"),
    ("21_aninhamento.roca",       "Aninhamento: laços, se e parênteses",      "ACEITO"),
    ("24_borda_longo.roca",       "Borda: número de 100 dígitos, 200 termos", "ACEITO"),
    ("23_laco_infinito.roca",     "Laço infinito: aceito, mas não termina",   "ACEITO + LIMITE"),
]


def rodar():
    passou = 0
    print(f"{'#':<3} {'OBJETIVO':<44} {'ESPERADO':<16} {'OBTIDO':<16} OK?")
    print("-" * 86)
    for n, (arquivo, objetivo, esperado) in enumerate(CASOS, 1):
        with open(os.path.join(PASTA, arquivo), encoding="utf-8") as f:
            r = analisar(f.read())
        if r.aceito:
            obtido = "ACEITO"
            _, erro_exec = executar(r.arvore)
            if erro_exec:
                obtido = "ACEITO + LIMITE"
        else:
            obtido = r.etapa_erro
        ok = obtido == esperado
        passou += ok
        print(f"{n:<3} {objetivo:<44} {esperado:<16} {obtido:<16} {'sim' if ok else 'NÃO'}")
        if not r.aceito:
            print(f"      -> {r.erros[0]}")
    print("-" * 86)
    print(f"{passou}/{len(CASOS)} testes passaram.")
    return passou == len(CASOS)


if __name__ == "__main__":
    rodar()
