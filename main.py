import ttkbootstrap as tb
from ttkbootstrap.constants import *
from tkinter import messagebox
import csv
import database as db


class AppToDo:
    def __init__(self, root):
        self.root = root
        self.root.title("Minhas Tarefas")

        try:
            self.root.state('zoomed')
        except:
            self.root.attributes('-zoomed', True)

        self.root.minsize(1000, 600)

        db.criar_tabela()

        self.setup_ui()
        self.carregar_tarefas()

    def setup_ui(self):
        main_frame = tb.Frame(self.root, padding=20)
        main_frame.pack(fill=BOTH, expand=True)

        left_frame = tb.Frame(main_frame, width=300)
        left_frame.pack(side=LEFT, fill=Y, padx=(0, 20))
        left_frame.pack_propagate(False)

        tb.Label(left_frame, text="Nova Tarefa", font=("Helvetica", 18, "bold")).pack(pady=(0, 20), anchor=W)

        tb.Label(left_frame, text="Descrição:").pack(anchor=W)
        self.ent_desc = tb.Entry(left_frame)
        self.ent_desc.pack(fill=X, pady=(5, 15))

        tb.Label(left_frame, text="Categoria:").pack(anchor=W)
        self.cb_cat = tb.Combobox(left_frame, values=["Trabalho", "Casa", "Estudos", "Outros"], state="readonly")
        self.cb_cat.pack(fill=X, pady=(5, 15))
        self.cb_cat.set("Trabalho")

        tb.Label(left_frame, text="Data Vencimento:").pack(anchor=W)
        self.date_venc = tb.DateEntry(left_frame, bootstyle="primary")
        self.date_venc.pack(fill=X, pady=(5, 15))

        tb.Label(left_frame, text="Prioridade:").pack(anchor=W)
        self.cb_prio = tb.Combobox(left_frame, values=["Baixa", "Média", "Alta"], state="readonly")
        self.cb_prio.pack(fill=X, pady=(5, 15))
        self.cb_prio.set("Média")

        tb.Button(left_frame, text="Adicionar Tarefa", bootstyle="success", command=self.adicionar).pack(fill=X,
                                                                                                         pady=10)

        self.lbl_stats = tb.Label(left_frame, text="Estatísticas:\nCarregando...", bootstyle="info", justify=LEFT)
        self.lbl_stats.pack(pady=20, anchor=W, fill=X)

        right_frame = tb.Frame(main_frame)
        right_frame.pack(side=RIGHT, fill=BOTH, expand=True)

        top_right = tb.Frame(right_frame)
        top_right.pack(fill=X, pady=(0, 10))

        tb.Label(top_right, text="Pesquisar:").pack(side=LEFT, padx=(0, 5))
        self.ent_busca = tb.Entry(top_right)
        self.ent_busca.pack(side=LEFT, fill=X, expand=True, padx=(0, 20))
        self.ent_busca.bind("<KeyRelease>", lambda e: self.carregar_tarefas())

        self.filtro_var = tb.StringVar(value="Todas")
        for f in ["Todas", "Pendente", "Concluída", "Lixeira"]:
            tb.Radiobutton(top_right, text=f, variable=self.filtro_var, value=f,
                           command=self.carregar_tarefas).pack(side=LEFT, padx=5)

        table_frame = tb.Frame(right_frame)
        table_frame.pack(fill=BOTH, expand=True, pady=10)

        cols = ("ID", "Descrição", "Categoria", "Vencimento", "Prioridade", "Status")
        self.tree = tb.Treeview(table_frame, columns=cols, show="headings", bootstyle="primary")

        scrollbar = tb.Scrollbar(table_frame, orient=VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side=RIGHT, fill=Y)
        self.tree.pack(side=LEFT, fill=BOTH, expand=True)

        self.tree.heading("ID", text="ID")
        self.tree.column("ID", width=50, stretch=False, anchor=CENTER)

        self.tree.heading("Descrição", text="Descrição", anchor=W)
        self.tree.column("Descrição", width=300, stretch=True, anchor=W)

        self.tree.heading("Categoria", text="Categoria")
        self.tree.column("Categoria", width=120, stretch=False, anchor=CENTER)

        self.tree.heading("Vencimento", text="Vencimento")
        self.tree.column("Vencimento", width=100, stretch=False, anchor=CENTER)

        self.tree.heading("Prioridade", text="Prioridade")
        self.tree.column("Prioridade", width=100, stretch=False, anchor=CENTER)

        self.tree.heading("Status", text="Status")
        self.tree.column("Status", width=100, stretch=False, anchor=CENTER)

        self.tree.tag_configure("alta", background="#c0392b", foreground="white")
        self.tree.tag_configure("concluida", background="#27ae60", foreground="white")
        self.tree.tag_configure("lixeira", background="#7f8c8d", foreground="white")

        actions_frame = tb.Frame(right_frame)
        actions_frame.pack(fill=X)

        tb.Button(actions_frame, text="✓ Marcar Concluída", bootstyle="success-outline", command=self.concluir).pack(
            side=LEFT, padx=(0, 5))
        tb.Button(actions_frame, text="🗑 Mover p/ Lixeira", bootstyle="danger-outline", command=self.excluir).pack(
            side=LEFT, padx=5)
        tb.Button(actions_frame, text="📄 Exportar CSV", bootstyle="info-outline", command=self.exportar_csv).pack(
            side=RIGHT)

    def carregar_tarefas(self):
        for row in self.tree.get_children():
            self.tree.delete(row)

        busca = self.ent_busca.get()
        filtro = self.filtro_var.get()

        tarefas = db.buscar_todos(filtro, busca)

        total_ativas = len([t for t in tarefas if t[6] != 'Lixeira'])
        concluidas = len([t for t in tarefas if t[6] == 'Concluída'])

        for t in tarefas:
            id_, desc, cat, criacao, venc, prio, status = t
            tag = ""

            if status == "Lixeira":
                tag = "lixeira"
            elif status == "Concluída":
                tag = "concluida"
            elif prio == "Alta" and status == "Pendente":
                tag = "alta"

            self.tree.insert("", END, values=(id_, desc, cat, venc, prio, status), tags=(tag,))

        progresso = (concluidas / total_ativas * 100) if total_ativas > 0 else 0
        self.lbl_stats.config(
            text=f"📊 Estatísticas:\n\nTarefas Ativas: {total_ativas}\nConcluídas: {concluidas}\nProgresso: {progresso:.1f}%")

    def adicionar(self):
        desc = self.ent_desc.get()
        cat = self.cb_cat.get()
        venc = self.date_venc.entry.get()
        prio = self.cb_prio.get()

        if not desc.strip():
            messagebox.showwarning("Aviso", "A descrição da tarefa é obrigatória!")
            return

        db.inserir_registro(desc, cat, venc, prio)
        self.ent_desc.delete(0, END)
        self.carregar_tarefas()

    def concluir(self):
        selecionado = self.tree.selection()
        if not selecionado:
            messagebox.showinfo("Aviso", "Selecione uma tarefa primeiro.")
            return

        id_ = self.tree.item(selecionado[0], "values")[0]
        db.concluir_tarefa(id_)
        self.carregar_tarefas()

    def excluir(self):
        selecionado = self.tree.selection()
        if not selecionado:
            messagebox.showinfo("Aviso", "Selecione uma tarefa primeiro.")
            return

        id_ = self.tree.item(selecionado[0], "values")[0]
        db.excluir_registro(id_)
        self.carregar_tarefas()

    def exportar_csv(self):
        tarefas = db.buscar_todos("Todas", "")
        if not tarefas:
            messagebox.showinfo("Aviso", "Não há tarefas para exportar.")
            return

        with open("minhas_tarefas.csv", "w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(["ID", "Descrição", "Categoria", "Data Criação", "Data Vencimento", "Prioridade", "Status"])
            writer.writerows(tarefas)

        messagebox.showinfo("Sucesso", "Backup concluído! Arquivo 'minhas_tarefas.csv' criado na pasta atual.")


if __name__ == "__main__":
    root = tb.Window(themename="darkly")
    app = AppToDo(root)
    root.mainloop()