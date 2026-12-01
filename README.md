# Roça

Roça é uma linguagem em português para programar um drone que planta e colhe milho, abóbora e trigo numa fazenda 5x5. O projeto foi feito para a disciplina de Linguagens Formais e Autômatos (2026.2), do Prof. Luis Fernando Pereira Santos.

## Equipe

Leonardo Dantas Andrade de Alencar, João Victor Amorim e Alex Vinicius Silva Barbosa - UNINASSAU Maceió.

## Exemplo

```roca
var passo = 0;
enquanto (passo < 5) {
    plante(milho);
    mova(leste);
    passo = passo + 1;
}
```

## Como rodar

É necessário ter o Python 3 instalado. O projeto não usa bibliotecas externas.

```bash
python fazenda.py
python main.py exemplos/01_fileira_milho.roca
python main.py exemplos/01_fileira_milho.roca --tudo
python testes.py
```

`fazenda.py` abre a janela da fazenda. `main.py` analisa um arquivo pelo terminal. A opção `--tudo` mostra os tokens, a pilha, a árvore e a execução. `testes.py` executa os testes do projeto.

No Windows, se o comando `python` não funcionar, tente `py`. Em alguns sistemas, o comando pode ser `python3`.

## Comandos

| Comando | Exemplo | Função |
| --- | --- | --- |
| Declaração | `var x = 0;` | Cria uma variável. |
| Atribuição | `x = x + 1;` | Altera o valor de uma variável. |
| Mover | `mova(leste);` | Move o drone para norte, sul, leste ou oeste. |
| Plantar | `plante(milho);` | Planta milho, abóbora ou trigo. |
| Colher | `colha();` | Colhe a planta quando ela está pronta. |
| Esperar | `espere(3);` | Faz o tempo passar por uma quantidade de turnos. |
| Saída | `relate(x);` | Mostra um valor no terminal. |
| Sensores | `pronto()` e `vazio()` | Verificam o canteiro atual. |
| Decisão | `se (...) { } senao { }` | Executa um bloco conforme uma condição. |
| Repetição | `enquanto (...) { }` | Repete um bloco enquanto a condição for verdadeira. |
| Comentário | `# texto` | Ignorado pelo analisador. |

### Crescimento

| Planta | Tempo para ficar pronta |
| --- | --- |
| Trigo | 2 turnos |
| Milho | 3 turnos |
| Abóbora | 5 turnos |

## Arquivos

| Arquivo | Função |
| --- | --- |
| `lexico.py` | Separa o texto em tokens e faz a análise léxica. |
| `pilha.py` | Verifica os delimitadores usando uma pilha. |
| `sintatico.py` | Analisa a gramática e monta a árvore sintática. |
| `semantico.py` | Verifica nomes, escopos e tipos. |
| `interpretador.py` | Executa o programa na fazenda. |
| `fazenda.py` | Mostra a janela gráfica da fazenda. |
| `analisador.py` | Junta as etapas de análise. |
| `main.py` | Interface de terminal para analisar arquivos. |
| `erros.py` | Define os erros do projeto. |
| `testes.py` | Executa os testes. |
| `exemplos/` | Contém programas de exemplo e casos de erro. |

Fluxo do projeto:

```text
texto -> léxico -> pilha -> sintático -> semântico -> execução
```
