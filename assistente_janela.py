"""
Assistente local - v8 com janela (Tkinter), memória e resposta rápida
v8: português brasileiro, frases curtas e Sky falando no feminino.
A mesma IA do assistente.py, mas numa janelinha de chat,
sem precisar ficar no PowerShell. Agora usa o modelo menor
llama3.2:1b, respostas curtas e mostra a resposta palavra por
palavra, sem esperar tudo ficar pronto. Salva a conversa
em memoria.json e lembra dela quando abrir de novo.

Como usar:
  1. Coloque este arquivo na mesma pasta do assistente.py
     (no seu caso: E:\\projetos\\assistente-local)
  2. Baixe o modelo menor no PowerShell: ollama pull llama3.2:1b
  3. Deixe o Ollama aberto (ele já está instalado)
  4. No PowerShell, dentro da pasta, rode:
       python assistente_janela.py
  5. Digite na caixinha embaixo e clique em Enviar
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


# --- Janela ---
janela = tk.Tk()
janela.title("Sky v8 - Assistente local do senhor Wil")
janela.geometry("480x560")
janela.minsize(380, 480)
janela.configure(bg="#f4f6f8")

cabecalho = tk.Frame(janela, bg="#1e3a5f")
cabecalho.pack(fill=tk.X)
tk.Label(cabecalho, text="Sky", font=("Segoe UI", 18, "bold"), bg="#1e3a5f", fg="white").pack(anchor="w", padx=14, pady=(10, 0))
tk.Label(cabecalho, text="Assistente local do senhor Wil  •  Criativuz", font=("Segoe UI", 9), bg="#1e3a5f", fg="#cfe0f1").pack(anchor="w", padx=14, pady=(0, 10))

# Caixa de escrever embaixo, empacotada primeiro para nunca sumir da janela
quadro = tk.Frame(janela, bg="#f4f6f8")
quadro.pack(side=tk.BOTTOM, fill=tk.X, padx=8, pady=8)

status = tk.Label(janela, text="", font=("Segoe UI", 9), fg="#555555", bg="#f4f6f8")
status.pack(side=tk.BOTTOM)

caixa_texto = scrolledtext.ScrolledText(
    janela, wrap=tk.WORD, font=("Segoe UI", 11), state=tk.DISABLED, bg="white", fg="#222222", padx=10, pady=10,
)
caixa_texto.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)

campo_pergunta = tk.Entry(quadro, font=("Segoe UI", 11))
campo_pergunta.pack(side=tk.LEFT, fill=tk.X, expand=True)
campo_pergunta.focus()

botao_enviar = tk.Button(
    quadro, text="Enviar", font=("Segoe UI", 11, "bold"),
    bg="#c0392b", fg="white", activebackground="#a93226", activeforeground="white", relief=tk.FLAT, padx=14, pady=4,
)
botao_enviar.pack(side=tk.RIGHT, padx=(6, 0))


def mostrar(texto):
    caixa_texto.config(state=tk.NORMAL)
    caixa_texto.insert(tk.END, texto)
    caixa_texto.see(tk.END)
    caixa_texto.config(state=tk.DISABLED)


def perguntar_ao_ollama(pergunta):
    """Manda a pergunta para o Ollama e mostra a resposta aos poucos."""
    MENSAGENS.append({"role": "user", "content": pergunta})
    janela.after(0, lambda: mostrar("Sky: "))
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
                    # Mostra o pedaço na janela, sem travar ela
                    janela.after(0, lambda p=pedaco: mostrar(p))
    except requests.exceptions.ConnectionError:
        texto = (
            "Não consegui falar com o Ollama, senhor Wil. "
            "Veja se o Ollama está aberto e se o modelo já foi baixado com: "
            "ollama pull llama3.2:1b"
        )
        deu_erro = True
        janela.after(0, lambda: mostrar(texto))
    except Exception as erro:
        texto = f"Deu um erro: {erro}"
        deu_erro = True
        janela.after(0, lambda: mostrar(texto))

    janela.after(0, lambda: mostrar("\n\n"))
    janela.after(0, lambda: status.config(text=""))
    janela.after(0, lambda: botao_enviar.config(state=tk.NORMAL))
    janela.after(0, lambda: campo_pergunta.focus())
    if not deu_erro and texto:
        MENSAGENS.append({"role": "assistant", "content": texto})
        salvar_memoria(MENSAGENS)
    else:
        # Erro não entra na memória: tira a pergunta que falhou da lista
        MENSAGENS.pop()


def enviar():
    pergunta = campo_pergunta.get().strip()
    if not pergunta:
        return
    campo_pergunta.delete(0, tk.END)
    mostrar(f"Você: {pergunta}\n\n")
    status.config(text="Respondendo...")
    botao_enviar.config(state=tk.DISABLED)

    # Pergunta em outra thread para a janela não travar
    threading.Thread(target=lambda: perguntar_ao_ollama(pergunta), daemon=True).start()


botao_enviar.config(command=enviar)
campo_pergunta.bind("<Return>", lambda _evento: enviar())

if len(MENSAGENS) > 1:
    mostrar("Sky: Oi, senhor Wil! Sou a Sky. Lembrei da nossa conversa anterior. O que precisa hoje?\n\n")
else:
    mostrar("Sky: Oi, senhor Wil! Sou a Sky, sua assistente local. O que precisa hoje?\n\n")

janela.mainloop()
