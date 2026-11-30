# Roça 🌽 — uma linguagem para programar um drone fazendeiro

Projeto da disciplina **Linguagens Formais e Autômatos** (2026.2), Prof. Luis Fernando Pereira Santos.

**Equipe:** Leonardo Dantas, João Victor e Alex Vinícius

Roça é uma linguagem de programação em português, inspirada no jogo *The Farmer Was Replaced*.
O programa controla um drone que planta e colhe **milho, abóbora e trigo** numa fazenda 5×5.

```
var passo = 0;
enquanto (passo < 5) {
    plante(milho);
    mova(leste);
    passo = passo + 1;
}
```

## Como rodar

Precisa só do **Python 3** (no Windows, marque "Add Python to PATH" na instalação). Não usa nenhuma biblioteca externa.

```bash
python fazenda.py                                   # janela com a fazenda (dá pra editar o código ao vivo)
python main.py exemplos/01_fileira_milho.roca       # analisa pelo terminal
python main.py exemplos/01_fileira_milho.roca --tudo   # tokens + pilha + árvore + execução
python testes.py                                    # roda todos os testes
```

Se `python` não funcionar, tente `python3` (Linux/Mac) ou `py` (Windows).

## A linguagem

| Comando | Exemplo | O que faz |
|---|---|---|
| declaração | `var x = 0;` | cria uma variável |
| atribuição | `x = x + 1;` | muda o valor |
| mover | `mova(leste);` | norte, sul, leste ou oeste (1 turno) |
| plantar | `plante(milho);` | milho, abobora ou trigo (1 turno) |
| colher | `colha();` | colhe se estiver pronto (1 turno) |
| esperar | `espere(3);` | passa turnos |
| saída | `relate(x);` | mostra um valor |
| sensores | `pronto()` `vazio()` | verdadeiro/falso sobre o canteiro atual |
| decisão | `se (...) { } senao { }` | |
| repetição | `enquanto (...) { }` | |
| comentário | `# texto` | ignorado |

Tempo para ficar pronto: trigo 2 turnos, milho 3, abóbora 5.

## Organização do código (quem estuda o quê)

| Arquivo | Etapa | Responsável |
|---|---|---|
| `lexico.py` | Análise léxica: tokens, expressões regulares, AFD | Leonardo |
| `pilha.py` | Validação de ( ) e { } com pilha | João Victor |
| `sintatico.py` | Gramática livre de contexto e árvore sintática | João Victor |
| `semantico.py` | Tabela de símbolos e verificação de tipos | Alex Vinícius |
| `testes.py` | Testes esperado × obtido | Alex Vinícius |
| `interpretador.py` | Extra: executa o programa na fazenda | todos |
| `fazenda.py` | Extra: janela gráfica (tkinter) | todos |
| `analisador.py`, `main.py`, `erros.py` | Juntam as etapas | todos |

Fluxo: `texto → léxico → pilha → sintático → semântico → (execução na fazenda)`
