import ttkbootstrap as tb
from tkinter import messagebox
import database as db


class AppToDo:
    def __init__(self, root):
        self.root = root
        self.root.title("Minhas Tarefas")
        self.root.geometry("600x450")

        db.criar_tabela()

        frame = tb.Frame(root, padding=20)
        frame.pack(fill="both", expand=True)

        frame.columnconfigure(1, weight=1)
        frame.rowconfigure(2, weight=1)

        tb.Label(frame, text="Nova Tarefa:").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.ent_tarefa = tb.Entry(frame)
        self.ent_tarefa.grid(row=0, column=1, padx=5, pady=5, sticky="ew")

        btn_frame = tb.Frame(frame)
        btn_frame.grid(row=1, column=0, columnspan=2, pady=10, sticky="w")

        tb.Button(btn_frame, text="Adicionar", command=self.adicionar, bootstyle="success").pack(side="left", padx=5)
        tb.Button(btn_frame, text="Concluir Selecionada", command=self.concluir, bootstyle="info").pack(side="left",
                                                                                                        padx=5)
        tb.Button(btn_frame, text="Excluir", command=self.excluir, bootstyle="danger").pack(side="left", padx=5)

        self.tree = tb.Treeview(frame, columns=("ID", "Tarefa", "Status"), show="headings", bootstyle="info")
        self.tree.heading("ID", text="ID", anchor="center")
        self.tree.column("ID", width=50, anchor="center")

        self.tree.heading("Tarefa", text="Tarefa", anchor="w")
        self.tree.column("Tarefa", width=350, anchor="w")

        self.tree.heading("Status", text="Status", anchor="center")
        self.tree.column("Status", width=100, anchor="center")

        self.tree.grid(row=2, column=0, columnspan=2, pady=15, sticky="nsew")

        self.atualizar_tabela()

    def adicionar(self):
        tarefa = self.ent_tarefa.get().strip()
        if not tarefa:
            messagebox.showerror("Erro", "A tarefa não pode ser vazia!")
            return

        db.inserir_registro(tarefa)
        self.ent_tarefa.delete(0, 'end')
        self.atualizar_tabela()

    def concluir(self):
        selecionado = self.tree.selection()
        if selecionado:
            id_ = self.tree.item(selecionado)["values"][0]
            db.concluir_tarefa(id_)
            self.atualizar_tabela()
        else:
            messagebox.showwarning("Aviso", "Selecione uma tarefa para concluir!")

    def excluir(self):
        selecionado = self.tree.selection()
        if selecionado:
            if messagebox.askyesno("Confirmar", "Tem certeza que deseja excluir esta tarefa?"):
                id_ = self.tree.item(selecionado)["values"][0]
                db.excluir_registro(id_)
                self.atualizar_tabela()
        else:
            messagebox.showwarning("Aviso", "Selecione uma tarefa para excluir!")

    def atualizar_tabela(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        for linha in db.buscar_todos():
            self.tree.insert("", "end", values=linha)


if __name__ == "__main__":
    root = tb.Window(themename="darkly")
    app = AppToDo(root)
    root.mainloop()