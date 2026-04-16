import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import json
import os
import sys

# Garante que o arquivo seja salvo/lido sempre na mesma pasta onde o executável ou o script está.
if getattr(sys, 'frozen', False):
    application_path = os.path.dirname(sys.executable)
else:
    application_path = os.path.dirname(os.path.abspath(__file__))

ARQUIVO_BD = os.path.join(application_path, 'bolao_db.json')

# --- BANCO DE DADOS ---
def carregar_bd():
    if os.path.exists(ARQUIVO_BD):
        with open(ARQUIVO_BD, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {
        "usuarios": {},
        "jogos": {
            "1": {"time_a": "Brasil", "time_b": "Sérvia", "gols_a": None, "gols_b": None, "status": "pendente"},
            "2": {"time_a": "Brasil", "time_b": "Suíça", "gols_a": None, "gols_b": None, "status": "pendente"},
            "3": {"time_a": "Camarões", "time_b": "Brasil", "gols_a": None, "gols_b": None, "status": "pendente"},
            "4": {"time_a": "Argentina", "time_b": "Arábia Saudita", "gols_a": None, "gols_b": None, "status": "pendente"}
        },
        "palpites": []
    }

def salvar_bd(bd):
    with open(ARQUIVO_BD, 'w', encoding='utf-8') as f:
        json.dump(bd, f, indent=4, ensure_ascii=False)

def recalcular_pontuacoes(bd):
    # Zera todos os pontos
    for u in bd["usuarios"]:
        bd["usuarios"][u] = 0
        
    for j_id, jogo in bd["jogos"].items():
        if jogo["status"] == "finalizado":
            res_a = jogo["gols_a"]
            res_b = jogo["gols_b"]
            
            for palpite in bd["palpites"]:
                if palpite["id_jogo"] == j_id and palpite["usuario"] in bd["usuarios"]:
                    pal_a = palpite["gols_a"]
                    pal_b = palpite["gols_b"]
                    
                    pontos = 0
                    if pal_a == res_a and pal_b == res_b:
                        pontos = 10
                    else:
                        v_real = "A" if res_a > res_b else "B" if res_b > res_a else "E"
                        v_palp = "A" if pal_a > pal_b else "B" if pal_b > pal_a else "E"
                        if v_real == v_palp:
                            pontos = 3
                            
                    bd["usuarios"][palpite["usuario"]] += pontos

# --- INTERFACE GRÁFICA ---
class BolaoApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Bolão da Copa")
        self.root.geometry("600x450")
        
        self.bd = carregar_bd()
        
        # Criação das abas
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Frames das abas
        self.tab_ranking = ttk.Frame(self.notebook)
        self.tab_jogos = ttk.Frame(self.notebook)
        self.tab_palpites = ttk.Frame(self.notebook)
        self.tab_admin = ttk.Frame(self.notebook)
        
        self.notebook.add(self.tab_ranking, text='Ranking / Usuários')
        self.notebook.add(self.tab_jogos, text='Jogos')
        self.notebook.add(self.tab_palpites, text='Fazer Palpite')
        self.notebook.add(self.tab_admin, text='Admin (Resultados)')
        
        self.setup_ranking()
        self.setup_jogos()
        self.setup_palpites()
        self.setup_admin()
        
        # Atualiza os dados das comboboxes após criar todas as abas
        self.atualizar_combos()

    # --- ABA 1: RANKING E USUÁRIOS ---
    def setup_ranking(self):
        frame_top = ttk.Frame(self.tab_ranking)
        frame_top.pack(fill='x', pady=10)
        
        ttk.Label(frame_top, text="Novo Usuário:").pack(side='left', padx=5)
        self.entry_usuario = ttk.Entry(frame_top)
        self.entry_usuario.pack(side='left', padx=5)
        ttk.Button(frame_top, text="Cadastrar", command=self.cadastrar_usuario).pack(side='left', padx=5)
        
        columns = ("posicao", "nome", "pontos")
        self.tree_ranking = ttk.Treeview(self.tab_ranking, columns=columns, show="headings")
        self.tree_ranking.heading("posicao", text="Posição")
        self.tree_ranking.heading("nome", text="Participante")
        self.tree_ranking.heading("pontos", text="Pontos")
        self.tree_ranking.column("posicao", width=80, anchor='center')
        self.tree_ranking.column("pontos", width=100, anchor='center')
        self.tree_ranking.pack(fill='both', expand=True, pady=10)
        
        frame_bottom = ttk.Frame(self.tab_ranking)
        frame_bottom.pack(fill='x', pady=5)
        ttk.Button(frame_bottom, text="Renomear Selecionado", command=self.renomear_usuario).pack(side='left', padx=5)
        ttk.Button(frame_bottom, text="Excluir Selecionado", command=self.excluir_usuario).pack(side='left', padx=5)
        
        self.atualizar_ranking()

    def renomear_usuario(self):
        selecionado = self.tree_ranking.selection()
        if not selecionado:
            messagebox.showwarning("Aviso", "Selecione um usuário na lista primeiro!")
            return
            
        item = self.tree_ranking.item(selecionado[0])
        nome_antigo = item['values'][1]
        
        novo_nome = simpledialog.askstring("Renomear", f"Novo nome para {nome_antigo}:", parent=self.root)
        if novo_nome:
            novo_nome = novo_nome.strip()
            if not novo_nome or novo_nome == nome_antigo: return
            if novo_nome in self.bd["usuarios"]:
                messagebox.showerror("Erro", "Já existe um usuário com esse nome!")
                return
            
            # Atualiza usuários
            pontos = self.bd["usuarios"].pop(nome_antigo)
            self.bd["usuarios"][novo_nome] = pontos
            
            # Atualiza todos os palpites
            for p in self.bd["palpites"]:
                if p["usuario"] == nome_antigo:
                    p["usuario"] = novo_nome
                    
            salvar_bd(self.bd)
            messagebox.showinfo("Sucesso", f"Usuário renomeado para {novo_nome}!")
            self.atualizar_ranking()
            self.atualizar_combos()

    def excluir_usuario(self):
        selecionado = self.tree_ranking.selection()
        if not selecionado:
            messagebox.showwarning("Aviso", "Selecione um usuário na lista primeiro!")
            return
            
        item = self.tree_ranking.item(selecionado[0])
        nome_antigo = item['values'][1]
        
        resposta = messagebox.askyesno("Confirmar", f"Tem certeza que deseja apagar {nome_antigo} e todos os seus palpites?")
        if resposta:
            del self.bd["usuarios"][nome_antigo]
            self.bd["palpites"] = [p for p in self.bd["palpites"] if p["usuario"] != nome_antigo]
            
            salvar_bd(self.bd)
            messagebox.showinfo("Sucesso", "Usuário removido!")
            self.atualizar_ranking()
            self.atualizar_combos()

    def cadastrar_usuario(self):
        nome = self.entry_usuario.get().strip()
        if not nome:
            messagebox.showerror("Erro", "Nome não pode ser vazio!")
            return
        if nome in self.bd["usuarios"]:
            messagebox.showwarning("Aviso", "Usuário já cadastrado!")
        else:
            self.bd["usuarios"][nome] = 0
            salvar_bd(self.bd)
            messagebox.showinfo("Sucesso", f"Usuário {nome} cadastrado com sucesso!")
            self.entry_usuario.delete(0, tk.END)
            self.atualizar_ranking()
            self.atualizar_combos()

    def atualizar_ranking(self):
        for item in self.tree_ranking.get_children():
            self.tree_ranking.delete(item)
        
        usuarios_ordenados = sorted(self.bd["usuarios"].items(), key=lambda x: x[1], reverse=True)
        for i, (nome, pontos) in enumerate(usuarios_ordenados, 1):
            self.tree_ranking.insert("", "end", values=(f"{i}º", nome, pontos))

    # --- ABA 2: JOGOS ---
    def setup_jogos(self):
        columns = ("id", "confronto", "resultado", "status")
        self.tree_jogos = ttk.Treeview(self.tab_jogos, columns=columns, show="headings")
        self.tree_jogos.heading("id", text="ID")
        self.tree_jogos.heading("confronto", text="Confronto")
        self.tree_jogos.heading("resultado", text="Placar")
        self.tree_jogos.heading("status", text="Status")
        
        self.tree_jogos.column("id", width=50, anchor='center')
        self.tree_jogos.column("resultado", width=80, anchor='center')
        self.tree_jogos.column("status", width=100, anchor='center')
        self.tree_jogos.pack(fill='both', expand=True, pady=10)
        
        frame_gerenciar_jogo = ttk.Frame(self.tab_jogos)
        frame_gerenciar_jogo.pack(fill='x', pady=5)
        
        ttk.Button(frame_gerenciar_jogo, text="Editar Jogo", command=self.editar_jogo).pack(side='left', padx=5)
        ttk.Button(frame_gerenciar_jogo, text="Excluir Jogo", command=self.excluir_jogo).pack(side='left', padx=5)
        ttk.Button(frame_gerenciar_jogo, text="Atualizar Lista", command=self.atualizar_jogos).pack(side='right', padx=5)
        
        self.atualizar_jogos()

    def editar_jogo(self):
        selecionado = self.tree_jogos.selection()
        if not selecionado:
            messagebox.showwarning("Aviso", "Selecione um jogo na lista primeiro!")
            return
            
        item = self.tree_jogos.item(selecionado[0])
        id_jogo = str(item['values'][0])
        jogo = self.bd["jogos"][id_jogo]
        
        novo_time_a = simpledialog.askstring("Editar Jogo", "Novo nome para o Time A:", initialvalue=jogo["time_a"], parent=self.root)
        if novo_time_a is None: return
        
        novo_time_b = simpledialog.askstring("Editar Jogo", "Novo nome para o Time B:", initialvalue=jogo["time_b"], parent=self.root)
        if novo_time_b is None: return
        
        novo_time_a = novo_time_a.strip()
        novo_time_b = novo_time_b.strip()
        
        if not novo_time_a or not novo_time_b:
            messagebox.showerror("Erro", "Nomes dos times não podem estar vazios.")
            return
            
        self.bd["jogos"][id_jogo]["time_a"] = novo_time_a
        self.bd["jogos"][id_jogo]["time_b"] = novo_time_b
        
        salvar_bd(self.bd)
        messagebox.showinfo("Sucesso", "Jogo atualizado!")
        self.atualizar_jogos()
        self.atualizar_combos()

    def excluir_jogo(self):
        selecionado = self.tree_jogos.selection()
        if not selecionado:
            messagebox.showwarning("Aviso", "Selecione um jogo na lista primeiro!")
            return
            
        item = self.tree_jogos.item(selecionado[0])
        id_jogo = str(item['values'][0])
        
        resposta = messagebox.askyesno("Confirmar", "Tem certeza que deseja apagar esse jogo e TODOS os palpites dele?")
        if resposta:
            del self.bd["jogos"][id_jogo]
            self.bd["palpites"] = [p for p in self.bd["palpites"] if str(p["id_jogo"]) != id_jogo]
            
            recalcular_pontuacoes(self.bd)
            salvar_bd(self.bd)
            
            messagebox.showinfo("Sucesso", "Jogo apagado com sucesso!")
            self.atualizar_jogos()
            self.atualizar_combos()
            self.atualizar_ranking()

    def atualizar_jogos(self):
        for item in self.tree_jogos.get_children():
            self.tree_jogos.delete(item)
            
        for id_jogo, j in self.bd["jogos"].items():
            confronto = f"{j['time_a']} x {j['time_b']}"
            if j['status'] == 'pendente':
                placar = "- x -"
            else:
                placar = f"{j['gols_a']} x {j['gols_b']}"
            
            self.tree_jogos.insert("", "end", values=(id_jogo, confronto, placar, j['status'].capitalize()))

    # --- ABA 3: PALPITES ---
    def setup_palpites(self):
        frame_form = ttk.Frame(self.tab_palpites)
        frame_form.pack(pady=20)
        
        ttk.Label(frame_form, text="Usuário:").grid(row=0, column=0, pady=5, sticky='e')
        self.cb_usuario = ttk.Combobox(frame_form, state="readonly")
        self.cb_usuario.grid(row=0, column=1, columnspan=3, pady=5, sticky='we')
        
        ttk.Label(frame_form, text="Jogo (ID):").grid(row=1, column=0, pady=5, sticky='e')
        self.cb_jogo = ttk.Combobox(frame_form, state="readonly")
        self.cb_jogo.grid(row=1, column=1, columnspan=3, pady=5, sticky='we')
        
        ttk.Label(frame_form, text="Gols Time A:").grid(row=2, column=0, pady=5, sticky='e')
        self.spin_gols_a_palpite = ttk.Spinbox(frame_form, from_=0, to=20, width=5)
        self.spin_gols_a_palpite.grid(row=2, column=1, pady=5, sticky='w')
        
        ttk.Label(frame_form, text="Gols Time B:").grid(row=2, column=2, pady=5, sticky='e')
        self.spin_gols_b_palpite = ttk.Spinbox(frame_form, from_=0, to=20, width=5)
        self.spin_gols_b_palpite.grid(row=2, column=3, pady=5, sticky='w')
        
        ttk.Button(frame_form, text="Registrar Palpite", command=self.registrar_palpite).grid(row=3, column=0, columnspan=4, pady=20)

    def registrar_palpite(self):
        usuario = self.cb_usuario.get()
        jogo_str = self.cb_jogo.get()
        
        if not usuario or not jogo_str:
            messagebox.showerror("Erro", "Selecione o usuário e o jogo!")
            return
            
        id_jogo = jogo_str.split(" ")[0] # Pegando apenas o ID que vem na string "1 - Brasil x Servia"
        
        # Verificar se já palpitou
        for p in self.bd["palpites"]:
            if p["usuario"] == usuario and p["id_jogo"] == id_jogo:
                messagebox.showerror("Erro", "Este usuário já palpitou neste jogo!")
                return
                
        try:
            gols_a = int(self.spin_gols_a_palpite.get())
            gols_b = int(self.spin_gols_b_palpite.get())
        except ValueError:
            messagebox.showerror("Erro", "Valores de gols inválidos!")
            return
            
        self.bd["palpites"].append({
            "usuario": usuario, "id_jogo": id_jogo, "gols_a": gols_a, "gols_b": gols_b
        })
        salvar_bd(self.bd)
        messagebox.showinfo("Sucesso", "Palpite registrado!")

    # --- ABA 4: ADMIN ---
    def setup_admin(self):
        # Frame para encerrar jogo
        frame_encerrar = ttk.LabelFrame(self.tab_admin, text="Encerrar Jogo (Salvar Resultado Real)")
        frame_encerrar.pack(pady=10, padx=10, fill='x')
        
        ttk.Label(frame_encerrar, text="Jogo Pendente:").grid(row=0, column=0, pady=5, sticky='e')
        self.cb_jogo_admin = ttk.Combobox(frame_encerrar, state="readonly", width=30)
        self.cb_jogo_admin.grid(row=0, column=1, columnspan=3, pady=5, sticky='we')
        
        ttk.Label(frame_encerrar, text="Gols Reais Time A:").grid(row=1, column=0, pady=5, sticky='e')
        self.spin_gols_a_admin = ttk.Spinbox(frame_encerrar, from_=0, to=20, width=5)
        self.spin_gols_a_admin.grid(row=1, column=1, pady=5, sticky='w')
        
        ttk.Label(frame_encerrar, text="Gols Reais Time B:").grid(row=1, column=2, pady=5, sticky='e')
        self.spin_gols_b_admin = ttk.Spinbox(frame_encerrar, from_=0, to=20, width=5)
        self.spin_gols_b_admin.grid(row=1, column=3, pady=5, sticky='w')
        
        ttk.Button(frame_encerrar, text="Salvar Resultado Final", command=self.encerrar_jogo).grid(row=2, column=0, columnspan=4, pady=10)

        # Frame para adicionar novos jogos
        frame_add_jogo = ttk.LabelFrame(self.tab_admin, text="Adicionar Novo Jogo")
        frame_add_jogo.pack(pady=10, padx=10, fill='x')

        ttk.Label(frame_add_jogo, text="Time A:").grid(row=0, column=0, pady=5, sticky='e')
        self.entry_time_a = ttk.Entry(frame_add_jogo)
        self.entry_time_a.grid(row=0, column=1, pady=5, padx=5, sticky='we')

        ttk.Label(frame_add_jogo, text="Time B:").grid(row=0, column=2, pady=5, sticky='e')
        self.entry_time_b = ttk.Entry(frame_add_jogo)
        self.entry_time_b.grid(row=0, column=3, pady=5, padx=5, sticky='we')

        ttk.Button(frame_add_jogo, text="Adicionar Jogo", command=self.adicionar_jogo).grid(row=1, column=0, columnspan=4, pady=10)

    def adicionar_jogo(self):
        time_a = self.entry_time_a.get().strip()
        time_b = self.entry_time_b.get().strip()
        
        if not time_a or not time_b:
            messagebox.showerror("Erro", "O nome dos times não pode ser vazio!")
            return
            
        # Pega todos os IDs inteiros, pega o maior e soma 1
        ids_existentes = [int(i) for i in self.bd["jogos"].keys()]
        novo_id = str(max(ids_existentes) + 1) if ids_existentes else "1"
            
        self.bd["jogos"][novo_id] = {
            "time_a": time_a,
            "time_b": time_b,
            "gols_a": None,
            "gols_b": None,
            "status": "pendente"
        }
        
        salvar_bd(self.bd)
        messagebox.showinfo("Sucesso", f"Novo jogo adicionado: [{novo_id}] {time_a} x {time_b}")
        
        self.entry_time_a.delete(0, tk.END)
        self.entry_time_b.delete(0, tk.END)
        
        self.atualizar_jogos()
        self.atualizar_combos()

    def encerrar_jogo(self):
        jogo_str = self.cb_jogo_admin.get()
        if not jogo_str:
            messagebox.showerror("Erro", "Selecione um jogo!")
            return
            
        id_jogo = jogo_str.split(" ")[0]
        jogo = self.bd["jogos"][id_jogo]
        
        try:
            gols_a = int(self.spin_gols_a_admin.get())
            gols_b = int(self.spin_gols_b_admin.get())
        except ValueError:
            messagebox.showerror("Erro", "Valores de gols inválidos!")
            return
            
        jogo["gols_a"] = gols_a
        jogo["gols_b"] = gols_b
        jogo["status"] = "finalizado"
        
        recalcular_pontuacoes(self.bd)
        salvar_bd(self.bd)
        
        messagebox.showinfo("Sucesso", f"Jogo {id_jogo} finalizado!\nPontuações distribuídas com sucesso.")
        self.atualizar_ranking()
        self.atualizar_jogos()
        self.atualizar_combos()

    # --- FUNÇÕES AUXILIARES ---
    def atualizar_combos(self):
        usuarios = list(self.bd["usuarios"].keys())
        self.cb_usuario['values'] = usuarios
        
        jogos_pendentes = []
        for id_jogo, j in self.bd["jogos"].items():
            if j['status'] == 'pendente':
                jogos_pendentes.append(f"{id_jogo} - {j['time_a']} x {j['time_b']}")
                
        self.cb_jogo['values'] = jogos_pendentes
        self.cb_jogo_admin['values'] = jogos_pendentes

if __name__ == "__main__":
    root = tk.Tk()
    app = BolaoApp(root)
    root.mainloop()