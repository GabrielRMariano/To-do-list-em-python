import sqlite3

NOME_BANCO = "todo.db"

def conectar():
    con = sqlite3.connect(NOME_BANCO)
    con.execute("PRAGMA foreign_keys = ON")
    return con

def criar_tabela():
    with conectar() as con:
        con.execute("""
        CREATE TABLE IF NOT EXISTS tarefas (
            id INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT,
            descricao TEXT NOT NULL,
            status TEXT NOT NULL
        )
        """)

def inserir_registro(descricao, status="Pendente"):
    with conectar() as con:
        con.execute("INSERT INTO tarefas (descricao, status) VALUES (?, ?)", (descricao, status))

def buscar_todos():
    with conectar() as con:
        return con.execute("SELECT * FROM tarefas").fetchall()

def concluir_tarefa(id_):
    with conectar() as con:
        con.execute("UPDATE tarefas SET status = 'Concluída' WHERE id = ?", (id_,))

def excluir_registro(id_):
    with conectar() as con:
        con.execute("DELETE FROM tarefas WHERE id = ?", (id_,))