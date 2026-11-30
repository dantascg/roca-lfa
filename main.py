"""
Roça - analisador pelo terminal.

Uso:
  python main.py exemplos/01_fileira.roca               analisa
  python main.py exemplos/01_fileira.roca --tokens      + tabela de tokens
  python main.py exemplos/01_fileira.roca --pilha       + simulação PUSH/POP
  python main.py exemplos/01_fileira.roca --arvore      + árvore sintática
  python main.py exemplos/01_fileira.roca --executar    + roda e desenha a fazenda
  python main.py exemplos/01_fileira.roca --tudo        tudo acima
"""
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from analisador import analisar
from interpretador import executar


def main():
    arquivos = [a for a in sys.argv[1:] if not a.startswith("--")]
    opcoes = {a for a in sys.argv[1:] if a.startswith("--")}
    if "--tudo" in opcoes:
        opcoes |= {"--tokens", "--pilha", "--arvore", "--executar"}

    if arquivos:
        with open(arquivos[0], encoding="utf-8") as f:
            fonte = f.read()
    else:
        print("Digite o programa (Ctrl+D no Linux/Mac ou Ctrl+Z e Enter no Windows para terminar):")
        fonte = sys.stdin.read()

    r = analisar(fonte, mostrar_pilha="--pilha" in opcoes)

    if "--tokens" in opcoes:
        print(f"\n{'LINHA:COL':<10} {'TIPO':<14} {'CATEGORIA':<18} LEXEMA")
        for t in r.tokens:
            print(f"{str(t.linha) + ':' + str(t.coluna):<10} {t.tipo:<14} {t.categoria():<18} {t.lexema}")

    if not r.aceito:
        print()
        for e in r.erros:
            print(e)
        print(f"RESULTADO: PROGRAMA REJEITADO (erro {r.etapa_erro.lower()})")
        sys.exit(1)

    if "--arvore" in opcoes:
        print("\n--- Árvore sintática ---")
        r.arvore.imprimir()

    print("\n--- Tabela de símbolos ---")
    for nome, tipo, nivel, linha in r.tabela:
        print(f"  {nome:<12} {tipo:<8} escopo {nivel}  (declarada na linha {linha})")
    print("RESULTADO: PROGRAMA ACEITO")

    if "--executar" in opcoes:
        interp, erro = executar(r.arvore)
        print("\n--- Execução na fazenda ---")
        for s in interp.saidas:
            print("relate:", s)
        print(interp.fazenda.desenhar_texto())
        print("(. vazio | m a t broto | M A T pronto | [ ] drone)")
        print("Colhidos:", interp.fazenda.colhidos, "| Turnos:", interp.fazenda.turno)
        if erro:
            print("ERRO DE EXECUÇÃO:", erro)


if __name__ == "__main__":
    main()
