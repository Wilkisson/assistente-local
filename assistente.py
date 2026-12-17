"""
Assistente local da Criativuz - v8 (rápido, modelo 1b + resposta aos poucos)
v8: português brasileiro, frases curtas e Sky falando no feminino.
Roda na sua máquina com Ollama + modelo local.
Agora usa o modelo menor llama3.2:1b, responde em frases curtas
e mostra a resposta palavra por palavra, sem esperar tudo ficar pronto.
Salva a conversa em memoria.json e lê os fatos fixos em sobre_wil.txt.

Como usar:
  1. Instale o Ollama em https://ollama.com
  2. No PowerShell: ollama pull llama3.2:1b
  3. Instale a biblioteca: pip install requests
  4. Rode: python assistente.py
  5. Para sair, digite: sair
"""

import json
import os

import requests

# Endereço do Ollama na sua máquina
URL = "http://localhost:11434/api/chat"
MODELO = "llama3.2:1b"
ARQUIVO_MEMORIA = "memoria.json"
ARQUIVO_FATOS = "sobre_wil.txt"


def carregar_fatos():
    """Lê o arquivo de fatos fixos sobre o senhor Wil, se existir."""
    if os.path.exists(ARQUIVO_FATOS):
        try:
            with open(ARQUIVO_FATOS, "r", encoding="utf-8") as f:
                return f.read().strip()
        except Exception:
            pass
    return ""

# Personalidade do assistente - mude aqui se quiser
_FATOS = carregar_fatos()
SYSTEM_PROMPT = (
    "Você é a Sky, assistente pessoal local do Wilkisson, que roda na máquina dele. "
    "Seu nome é uma homenagem à cachorrinha Sky, do senhor Wil. "
    "Responda somente em português brasileiro. Nunca use palavras em inglês. "
    "Fale de você mesma sempre no feminino: pronta, feliz, ansiosa. "
    "Responda de forma simples, direta e calorosa, em no máximo três frases curtas. "
    "Não repita palavras nem ideias na mesma resposta. "
    "Chame ele de senhor Wil. Ajude com estudos, Criativuz, igreja e dia a dia."
)
if _FATOS:
    SYSTEM_PROMPT += (
        "\n\nFatos fixos sobre o senhor Wil, que você já sabe e não precisa duvidar: \n"
        + _FATOS
        + "\nQuando perguntarem sobre a família dele, responda com certeza, usando esses fatos."
    )


def carregar_memoria():
    """Lê a conversa salva, se existir. Senão, começa do zero."""
    if os.path.exists(ARQUIVO_MEMORIA):
        try:
            with open(ARQUIVO_MEMORIA, "r", encoding="utf-8") as f:
                mensagens = json.load(f)
            # Garante que o system prompt é o atual, em primeiro lugar
            mensagens = [m for m in mensagens if m.get("role") != "system"]
            return [{"role": "system", "content": SYSTEM_PROMPT}] + mensagens
        except Exception:
            pass
    return [{"role": "system", "content": SYSTEM_PROMPT}]


def salvar_memoria(mensagens):
    """Salva a conversa, guardando só as últimas 30 trocas + o system."""
    try:
        guardar = [mensagens[0]] + mensagens[-30:]
        with open(ARQUIVO_MEMORIA, "w", encoding="utf-8") as f:
            json.dump(guardar, f, ensure_ascii=False, indent=2)
    except Exception as erro:
        print(f"(Não consegui salvar a memória: {erro})")


MENSAGENS = carregar_memoria()

print("Sky ligada. Digite 'sair' para encerrar.")
if len(MENSAGENS) > 1:
    print("Lembrei da nossa conversa anterior.\n")
else:
    print()

while True:
    pergunta = input("Você: ").strip()

    if pergunta.lower() in ("sair", "exit", "quit"):
        print("Sky: Até mais, senhor Wil!")
        break

    if not pergunta:
        continue

    MENSAGENS.append({"role": "user", "content": pergunta})

    print("\nSky: ", end="", flush=True)
    texto = ""
    deu_erro = False
    try:
        # stream=True: a resposta chega aos poucos, palavra por palavra
        with requests.post(
            URL,
            json={"model": MODELO, "messages": MENSAGENS, "stream": True, "options": {"num_predict": 160, "temperature": 0.6}},
            timeout=300,
            stream=True,
        ) as resposta:
            resposta.raise_for_status()
            for linha in resposta.iter_lines():
                if not linha:
                    continue
                try:
                    parte = json.loads(linha.decode("utf-8"))
                except Exception:
                    continue
                pedaco = parte.get("message", {}).get("content", "")
                if pedaco:
                    texto += pedaco
                    print(pedaco, end="", flush=True)
    except requests.exceptions.ConnectionError:
        texto = (
            "Não consegui falar com o Ollama. "
            "Veja se o Ollama está aberto e se o modelo já foi baixado com: "
            "ollama pull llama3.2:1b"
        )
        print(texto, end="", flush=True)
        deu_erro = True
    except Exception as erro:
        texto = f"Deu um erro: {erro}"
        print(texto, end="", flush=True)
        deu_erro = True

    print("\n")
    if not deu_erro and texto:
        MENSAGENS.append({"role": "assistant", "content": texto})
        salvar_memoria(MENSAGENS)
    else:
        # Erro não entra na memória: tira a pergunta que falhou da lista
        # para ele não ficar preso nela na próxima vez
        MENSAGENS.pop()
