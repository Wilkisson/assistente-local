"""
Assistente local - v3 com janela (Tkinter) e memória
A mesma IA do assistente.py, mas numa janelinha de chat,
sem precisar ficar no PowerShell. Agora salva a conversa
em memoria.json e lembra dela quando abrir de novo.

Como usar:
  1. Coloque este arquivo na mesma pasta do assistente.py
     (no seu caso: E:\\projetos\\assistente-local)
  2. Deixe o Ollama aberto (ele já está instalado)
  3. No PowerShell, dentro da pasta, rode:
       python assistente_janela.py
  4. Digite na caixinha embaixo e clique em Enviar
     (ou aperte Enter). Para fechar, clique no X da janela.

O Tkinter já vem com o Python, não precisa instalar nada.
"""

import json
import os
import threading
import tkinter as tk
from tkinter import scrolledtext

import requests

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
    if os.path.exists(ARQUIVO_MEMORIA):
        try:
            with open(ARQUIVO_MEMORIA, "r", encoding="utf-8") as f:
                mensagens = json.load(f)
            mensagens = [m for m in mensagens if m.get("role") != "system"]
            return [{"role": "system", "content": SYSTEM_PROMPT}] + mensagens
        except Exception:
            pass
    return [{"role": "system", "content": SYSTEM_PROMPT}]


def salvar_memoria(mensagens):
    try:
        guardar = [mensagens[0]] + mensagens[-30:]
        with open(ARQUIVO_MEMORIA, "w", encoding="utf-8") as f:
            json.dump(guardar, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


MENSAGENS = carregar_memoria()


def perguntar_ao_ollama(pergunta):
    """Manda a pergunta para o Ollama e devolve a resposta em texto."""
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
            "Não consegui falar com o Ollama, senhor Wil. "
            "Veja se o Ollama está aberto e se o modelo já foi baixado com: "
            "ollama pull llama3.2:3b"
        )
    except Exception as erro:
        texto = f"Deu um erro: {erro}"
        # Erro não entra na memória: tira a pergunta que falhou da lista
        MENSAGENS.pop()
        return texto
    MENSAGENS.append({"role": "assistant", "content": texto})
    salvar_memoria(MENSAGENS)
    return texto


# --- Janela ---
janela = tk.Tk()
janela.title("Assistente local - senhor Wil")
janela.geometry("420x560")

caixa_texto = scrolledtext.ScrolledText(
    janela, wrap=tk.WORD, font=("Arial", 11), state=tk.DISABLED,
)
caixa_texto.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)

status = tk.Label(janela, text="", font=("Arial", 9), fg="#555555")
status.pack()

quadro = tk.Frame(janela)
quadro.pack(fill=tk.X, padx=8, pady=8)

campo_pergunta = tk.Entry(quadro, font=("Arial", 11))
campo_pergunta.pack(side=tk.LEFT, fill=tk.X, expand=True)
campo_pergunta.focus()

botao_enviar = tk.Button(
    quadro, text="Enviar", font=("Arial", 11, "bold"),
    bg="#1e3a5f", fg="white",
)
botao_enviar.pack(side=tk.RIGHT, padx=(6, 0))


def mostrar(texto):
    caixa_texto.config(state=tk.NORMAL)
    caixa_texto.insert(tk.END, texto)
    caixa_texto.see(tk.END)
    caixa_texto.config(state=tk.DISABLED)


def receber_resposta(texto):
    mostrar(f"Assistente: {texto}\n\n")
    status.config(text="")
    botao_enviar.config(state=tk.NORMAL)
    campo_pergunta.focus()


def enviar():
    pergunta = campo_pergunta.get().strip()
    if not pergunta:
        return
    campo_pergunta.delete(0, tk.END)
    mostrar(f"Você: {pergunta}\n\n")
    status.config(text="Pensando...")
    botao_enviar.config(state=tk.DISABLED)

    # Pergunta em outra thread para a janela não travar
    def trabalhar():
        texto = perguntar_ao_ollama(pergunta)
        janela.after(0, lambda: receber_resposta(texto))

    threading.Thread(target=trabalhar, daemon=True).start()


botao_enviar.config(command=enviar)
campo_pergunta.bind("<Return>", lambda _evento: enviar())

if len(MENSAGENS) > 1:
    mostrar("Assistente: Oi, senhor Wil! Lembrei da nossa conversa anterior. O que precisa hoje?\n\n")
else:
    mostrar("Assistente: Oi, senhor Wil! Sou seu assistente local. O que precisa hoje?\n\n")

janela.mainloop()
