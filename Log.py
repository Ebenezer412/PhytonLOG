import os
import shutil
import tkinter as tk
from tkinter import filedialog, messagebox
import json
import csv
from datetime import datetime


# ========== Funções auxiliares ==========
def registrar_erro(mensagem):
    with open("erros.log", "a", encoding="utf-8") as log:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log.write(f"[{timestamp}] {mensagem}\n")


def criar_backup(caminho_arquivo):
    try:
        nome_backup = caminho_arquivo + ".bak"
        shutil.copy2(caminho_arquivo, nome_backup)
        return nome_backup
    except Exception as e:
        registrar_erro(f"Erro ao criar backup de '{caminho_arquivo}': {e}")
        return None


def ler_arquivo(caminho_arquivo):
    try:
        with open(caminho_arquivo, 'r', encoding='utf-8') as arquivo:
            if caminho_arquivo.endswith(".json"):
                return json.dumps(json.load(arquivo), indent=4)
            elif caminho_arquivo.endswith(".csv"):
                leitor = csv.reader(arquivo)
                return "\n".join([", ".join(linha) for linha in leitor])
            else:
                return arquivo.read()
    except Exception as e:
        registrar_erro(f"Erro ao ler o arquivo '{caminho_arquivo}': {e}")
        return None


def gravar_arquivo(caminho_arquivo, conteudo):
    try:
        with open(caminho_arquivo, 'w', encoding='utf-8') as arquivo:
            arquivo.write(conteudo)
        return True
    except Exception as e:
        registrar_erro(f"Erro ao gravar o arquivo '{caminho_arquivo}': {e}")
        return False


def modificar_conteudo(conteudo):
    # Remover espaços extras
    linhas = [linha.strip() for linha in conteudo.strip().splitlines() if linha.strip()]

    # Adicionar numeração e transformar em maiúsculas
    linhas_modificadas = [f"{i+1}: {linha.upper()}" for i, linha in enumerate(linhas)]

    return "\n".join(linhas_modificadas)


# ========== Interface gráfica ==========
def selecionar_arquivo():
    caminho = filedialog.askopenfilename(
        title="Selecione um arquivo",
        filetypes=[
            ("Arquivos de Texto", "*.txt"),
            ("Arquivos JSON", "*.json"),
            ("Arquivos CSV", "*.csv"),
            ("Todos os arquivos", "*.*")
        ]
    )
    if caminho:
        entrada_arquivo.delete(0, tk.END)
        entrada_arquivo.insert(0, caminho)


def processar():
    caminho = entrada_arquivo.get().strip()
    if not caminho or not os.path.isfile(caminho):
        messagebox.showerror("Erro", "Arquivo inválido.")
        return

    backup = criar_backup(caminho)
    if backup:
        print(f"Backup criado: {backup}")

    conteudo = ler_arquivo(caminho)
    if conteudo is None:
        messagebox.showerror("Erro", "Não foi possível ler o arquivo.")
        return

    conteudo_modificado = modificar_conteudo(conteudo)

    salvar_como = filedialog.asksaveasfilename(
        defaultextension=".txt",
        filetypes=[("Arquivo de Texto", "*.txt")],
        title="Salvar como"
    )

    if not salvar_como:
        messagebox.showinfo("Cancelado", "Operação cancelada pelo usuário.")
        return

    sucesso = gravar_arquivo(salvar_como, conteudo_modificado)
    if sucesso:
        messagebox.showinfo("Sucesso", f"Arquivo salvo com sucesso em:\n{salvar_como}")
    else:
        messagebox.showerror("Erro", "Erro ao salvar o novo arquivo.")


# ========== Janela principal ==========
janela = tk.Tk()
janela.title("Modificador de Arquivos")
janela.geometry("500x200")
janela.resizable(False, False)

rotulo = tk.Label(janela, text="Selecione o arquivo para modificar:")
rotulo.pack(pady=10)

entrada_arquivo = tk.Entry(janela, width=60)
entrada_arquivo.pack()

botao_selecionar = tk.Button(janela, text="Procurar...", command=selecionar_arquivo)
botao_selecionar.pack(pady=5)

botao_processar = tk.Button(janela, text="Processar e Salvar", command=processar)
botao_processar.pack(pady=10)

janela.mainloop()
