# Roça

Linguagem de programação em português pra controlar um drone que planta e colhe numa fazenda 5x5. A ideia veio do jogo The Farmer Was Replaced

Trabalho de Linguagens Formais e Autômatos (2026.2), prof. Luis Fernando Pereira Santos, UNINASSAU Maceió

Leonardo Dantas Andrade de Alencar, João Victor Amorim e Alex Vinicius Silva Barbosa

## Exemplo

```
var passo = 0;
enquanto (passo < 5) {
    plante(milho);
    mova(leste);
    passo = passo + 1;
}
```

O drone planta uma fileira de milho andando pra leste

## Como rodar

Precisa apenas do Python 3

```
python fazenda.py       # abre a janela da fazenda
python testes.py        # roda os testes
python main.py exemplos/01_fileira_milho.roca --tudo
```

A opção `--tudo` mostra os tokens, a pilha, a árvore sintática e a execução no terminal. Também dá pra usar `--tokens`, `--pilha`, `--arvore` ou `--executar` separado.

Se `python` não funcionar no Windows, tenta `py`.

## A linguagem

- `var x = 0;` cria uma variável e `x = x + 1;` muda o valor
- `mova(norte)`, `mova(sul)`, `mova(leste)`, `mova(oeste)`
- `plante(milho)`, `plante(abobora)`, `plante(trigo)`
- `colha()` colhe se a planta já estiver pronta
- `espere(3)` deixa passar 3 turnos
- `pronto()` e `vazio()` dizem como está o canteiro atual
- `se (...) { } senao { }` e `enquanto (...) { }`
- `relate(x)` mostra um valor
- `#` comenta até o fim da linha

Cada ação do drone gasta 1 turno. O trigo fica pronto em 2 turnos, o milho em 3 e a abóbora em 5. Se o drone passar da borda, ele aparece do outro lado

## Como funciona

O programa passa por 4 etapas, e se uma acusar erro as outras nem rodam:

1. léxico (`lexico.py`): separa o texto em tokens
2. pilha (`pilha.py`): confere se todo `(` e `{` foi fechado
3. sintático (`sintatico.py`): confere a ordem com a gramática e monta a árvore
4. semântico (`semantico.py`): confere variáveis e tipos, tipo `mova(milho)` dar erro

Se passar em tudo, o `interpretador.py` executa o programa e o `fazenda.py` mostra o drone na janela (feita com tkinter)

Os erros aparecem com a etapa, a linha e a coluna:

```
[SINTÁTICO] Linha 2, coluna 1: esperado ';', encontrado 'mova'
```

## Exemplos e testes

Na pasta `exemplos/` tem 3 programas pra rodar na fazenda (`01` a `03`) e os casos de teste (`10` a `24`), com programas válidos e um de cada tipo de erro. O `testes.py` roda todos e compara o resultado esperado com o obtido.

O `23_laco_infinito.roca` passa em todas as etapas mas nunca termina, então a execução para depois de 5000 passos. Foi o exemplo que usamos pra falar do Problema da Parada.
