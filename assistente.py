"""
Assistente local da Criativuz - v3 (conversa por texto, com memória)
Roda na sua máquina com Ollama + modelo local.
Agora ele salva a conversa em memoria.json, na mesma pasta,
e lembra do que vocês conversaram quando abrir de novo.

Como usar:
  1. Instale o Ollama em https://ollama.com
  2. No terminal: ollama pull llama3.2:3b
  3. Instale a biblioteca: pip install requests
  4. Rode: python assistente.py
  5. Para sair, digite: sair
"""

import json
import os

import requests

# Endereço do Ollama na sua máquina
URL = "http://localhost:11434/api/chat"
MODELO = "llama3.2:3b"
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
    "Você é um assistente pessoal local, que roda na máquina do Wilkisson. "
    "Responda em português, de forma simples, direta e calorosa. "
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

print("Assistente local ligado. Digite 'sair' para encerrar.")
if len(MENSAGENS) > 1:
    print("Lembrei da nossa conversa anterior.\n")
else:
    print()

while True:
    pergunta = input("Você: ").strip()

    if pergunta.lower() in ("sair", "exit", "quit"):
        print("Assistente: Até mais, senhor Wil!")
        break

    if not pergunta:
        continue

    MENSAGENS.append({"role": "user", "content": pergunta})

    try:
        resposta = requests.post(
            URL,
            json={"model": MODELO, "messages": MENSAGENS, "stream": False, "options": {"num_predict": 400}},
            timeout=300,
        )
        resposta.raise_for_status()
        texto = resposta.json()["message"]["content"]
    except requests.exceptions.ConnectionError:
        texto = (
            "Não consegui falar com o Ollama. "
            "Veja se o Ollama está aberto e se o modelo já foi baixado com: "
            "ollama pull llama3.2:3b"
        )
    except Exception as erro:
        texto = f"Deu um erro: {erro}"

    print(f"\nAssistente: {texto}\n")
    if not texto.startswith("Deu um erro"):
        MENSAGENS.append({"role": "assistant", "content": texto})
        salvar_memoria(MENSAGENS)
    else:
        # Erro não entra na memória: tira a pergunta que falhou da lista
        # para ele não ficar preso nela na próxima vez
        MENSAGENS.pop()
