# Sky - Assistente local do senhor Wil

### Assistente local - Criativuz

Assistente de IA que roda na sua própria máquina, sem depender de site externo.
Conversa por texto no terminal ou numa janela de chat, em português.

Este projeto nasceu de um problema real: ter um assistente pessoal que
funciona só no meu computador, lembra de mim e ajuda nos estudos,
na Criativuz, na igreja e no dia a dia.

## O que ele faz

- Conversa em português, de forma simples, direta e calorosa
- Roda 100% local, com Ollama + modelo `llama3.2:3b`
- Tem janela de chat (Tkinter, já vem com o Python)
- **Memória da conversa:** salva tudo em `memoria.json` e lembra quando abrir de novo
- **Memória fixa:** lê o arquivo `sobre_wil.txt` com os fatos importantes sobre mim, e responde com certeza

## O que precisa

- Windows com Python instalado
- Ollama instalado em https://ollama.com
- Cerca de 2 GB livres para o modelo `llama3.2:3b`, ou 1,3 GB para o modelo rápido `llama3.2:1b`

## Passo 1 - Instalar o Ollama

1. Baixe em https://ollama.com e instale.
2. Abra o terminal (PowerShell) e baixe o modelo rápido:

```bash
ollama pull llama3.2:1b
```

O modelo `1b` é menor e mais rápido que o `3b`, com respostas mais simples.
Para o modelo maior, use `ollama pull llama3.2:3b`.

3. Teste o modelo direto no Ollama:

```bash
ollama run llama3.2:3b
```

Digite uma pergunta, veja a resposta e saia com `/bye`.

## Passo 2 - Rodar o assistente em Python

1. Instale a biblioteca que o código usa:

```bash
pip install requests
```

2. Para rodar no terminal:

```bash
python assistente.py
```

Converse normalmente. Para sair, digite `sair`.

3. Para rodar na janela de chat:

```bash
python assistente_janela.py
```

Digite na caixinha embaixo e clique em Enviar (ou aperte Enter).

## Arquivos

- `assistente.py` - o assistente no terminal, com memória
- `assistente_janela.py` - o mesmo assistente numa janela de chat (Tkinter)
- `sobre_wil.txt` - fatos fixos sobre o usuário (não vai para o GitHub, veja abaixo)
- `sobre_wil_exemplo.txt` - modelo de como preencher o `sobre_wil.txt`
- `buddy.py` - ideia futura, bichinho flutuante na tela (guardado para depois)
- `requirements.txt` - bibliotecas necessárias
- `.gitignore` - arquivos que não vão para o GitHub

## Memória

### Conversa - `memoria.json`

Cada pergunta e resposta é guardada na hora, e quando você abrir
o assistente de novo, ele carrega as últimas 30 trocas e continua
de onde parou. Para começar do zero, é só apagar o `memoria.json`.
Esse arquivo **não vai para o GitHub**, porque tem as suas conversas.

### Fatos fixos - `sobre_wil.txt`

O assistente lê esse arquivo toda vez que abre. Ele tem os fatos
importantes — nome, família, trabalho, estudos e igreja — e por isso
responde com certeza, sem duvidar.

Para mudar um fato, é só editar o `sobre_wil.txt` num editor de texto.
Copie o `sobre_wil_exemplo.txt` para `sobre_wil.txt` e preencha com
os seus dados. O `sobre_wil.txt` **não vai para o GitHub**, porque
tem dados pessoais.

## Conceitos praticados

- Python: variáveis, funções, listas, `if`, `while`, `try/except`
- `requests`: conversar com uma API local (Ollama)
- `json`: salvar e carregar dados em arquivo
- Tkinter: janela de chat com botões e caixa de texto
- Git e GitHub: versionamento do projeto

## Novidade da v5 - resposta rápida

A v5 usa o modelo menor `llama3.2:1b`, respostas curtas (no máximo 250 tokens)
e mostra a resposta palavra por palavra, enquanto ela é gerada, em vez de
esperar tudo ficar pronto. A memória da conversa e os fatos fixos continuam
iguais. Para voltar ao modelo maior `3b`, troque o `MODELO` no código.

## Próximos passos

- Dar um nome e uma personalidade própria ao assistente
- Adicionar voz (falar e ouvir)
- Adicionar comandos úteis, como abrir programas e anotar tarefas
- Versão de mesa com ESP32, com olhos animados na tela OLED

## Autor

Wilkisson, designer gráfico em transição para o desenvolvimento de software.


## Novidade da v6 - Sky

A assistente ganhou nome: **Sky**, em homenagem à cachorrinha do senhor Wil.
A janela ficou mais bonita, com cabeçalho azul, nome Sky em destaque,
botão Enviar vermelho nas cores da Criativuz e fonte Segoe UI.
O modelo continua o rápido `llama3.2:1b`, com resposta palavra por palavra,
memória da conversa e memória fixa.

## Novidade da v7 - abrir clicando

Agora a Sky abre com dois cliques no arquivo `Sky.bat`, sem precisar
abrir o PowerShell toda vez. O `Sky.bat` entra na pasta do projeto e
abre a janela de chat direto. Para deixar ainda mais fácil, crie um
atalho dele na área de trabalho.

## Novidade da v8 - português e feminino

A Sky agora responde somente em português brasileiro, sem misturar
palavras em inglês, em frases curtas (no máximo três) e falando de
si mesma sempre no feminino: pronta, feliz, ansiosa. A resposta
ficou um pouco mais curta e focada, e o título da janela mostra
"Sky v8" para identificar a versão.
