import sqlite3
from datetime import datetime

NOME_BANCO = r"C:\Users\User\Documents\todo_v2.db"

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
                categoria TEXT,
                data_criacao TEXT NOT NULL,
                data_vencimento TEXT NOT NULL,
                prioridade TEXT NOT NULL,
                status TEXT NOT NULL
            )
        """)

def inserir_registro(descricao, categoria, data_vencimento, prioridade, status="Pendente"):
    data_criacao = datetime.now().strftime("%d/%m/%Y %H:%M")
    with conectar() as con:
        con.execute("INSERT INTO tarefas (descricao, categoria, data_criacao, data_vencimento, prioridade, status) VALUES (?, ?, ?, ?, ?, ?)",
                    (descricao, categoria, data_criacao, data_vencimento, prioridade, status))

def buscar_todos(filtro_status="Todas", busca_texto=""):
    with conectar() as con:
        query = "SELECT * FROM tarefas WHERE descricao LIKE ?"
        params = [f"%{busca_texto}%"]

        if filtro_status and filtro_status != "Todas":
            query += " AND status = ?"
            params.append(filtro_status)

        return con.execute(query, params).fetchall()

def concluir_tarefa(id_):
    with conectar() as con:
        con.execute("UPDATE tarefas SET status = 'Concluída' WHERE id = ?", (id_,))

def atualizar_tarefa(id_, descricao, categoria, data_vencimento, prioridade):
    with conectar() as con:
        con.execute("""
            UPDATE tarefas 
            SET descricao = ?, categoria = ?, data_vencimento = ?, prioridade = ?
            WHERE id = ?
        """, (descricao, categoria, data_vencimento, prioridade, id_))

def excluir_registro(id_):
    with conectar() as con:
        con.execute("UPDATE tarefas SET status = 'Lixeira' WHERE id = ?", (id_,))