"""
Validação de delimitadores com uma pilha.

Conceito: autômato com pilha. Um AFD não controla uma quantidade sem limite
de delimitadores abertos.

Regras:
  - leu ( ou {   -> PUSH (empilha)
  - leu ) ou }   -> se o topo for o par certo, POP (desempilha); senão, erro
  - no fim       -> aceita só se a pilha estiver vazia
"""
from erros import ErroRoca

PAR_DE = {")": "(", "}": "{"}


def validar_delimitadores(tokens, mostrar_passos=False):
    """Devolve os erros encontrados."""
    pilha = []
    erros = []
    passos = []   # registro dos PUSH/POP

    for tok in tokens:
        if tok.tipo in ("ABRE_PAR", "ABRE_CHAVE"):
            pilha.append(tok)
            passos.append(f"PUSH '{tok.lexema}' (linha {tok.linha})  pilha = {[t.lexema for t in pilha]}")

        elif tok.tipo in ("FECHA_PAR", "FECHA_CHAVE"):
            if not pilha:
                erros.append(ErroRoca("PILHA", f"'{tok.lexema}' sem abertura correspondente", tok.linha, tok.coluna))
                passos.append(f"ERRO: veio '{tok.lexema}' mas a pilha está vazia")
            elif pilha[-1].lexema != PAR_DE[tok.lexema]:
                topo = pilha.pop()
                erros.append(ErroRoca("PILHA", f"'{tok.lexema}' tentou fechar '{topo.lexema}' aberto na linha {topo.linha}", tok.linha, tok.coluna))
                passos.append(f"ERRO: topo é '{topo.lexema}', mas veio '{tok.lexema}'")
            else:
                pilha.pop()
                passos.append(f"POP  '{tok.lexema}' (linha {tok.linha})  pilha = {[t.lexema for t in pilha]}")

    # o que sobrou na pilha não foi fechado.
    for tok in pilha:
        erros.append(ErroRoca("PILHA", f"'{tok.lexema}' aberto e nunca fechado", tok.linha, tok.coluna))

    passos.append("Pilha vazia no fim: ACEITA" if not erros else "Pilha com problema: REJEITA")
    if mostrar_passos:
        print("\n--- Simulação da pilha ---")
        for p in passos:
            print("  " + p)
    return erros
