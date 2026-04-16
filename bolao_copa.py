import json
import os

ARQUIVO_BD = 'bolao_db.json'

# --- BANCO DE DADOS (JSON) ---
def carregar_bd():
    if os.path.exists(ARQUIVO_BD):
        with open(ARQUIVO_BD, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {
        "usuarios": {},        # nome -> pontos
        "jogos": {             # id_jogo -> detalhes
            "1": {"time_a": "Brasil", "time_b": "Sérvia", "gols_a": None, "gols_b": None, "status": "pendente"},
            "2": {"time_a": "Brasil", "time_b": "Suíça", "gols_a": None, "gols_b": None, "status": "pendente"},
            "3": {"time_a": "Camarões", "time_b": "Brasil", "gols_a": None, "gols_b": None, "status": "pendente"},
            "4": {"time_a": "Argentina", "time_b": "Arábia Saudita", "gols_a": None, "gols_b": None, "status": "pendente"}
        },
        "palpites": []         # lista de dicionários com palpites
    }

def salvar_bd(bd):
    with open(ARQUIVO_BD, 'w', encoding='utf-8') as f:
        json.dump(bd, f, indent=4, ensure_ascii=False)

# --- CRUD USUÁRIOS ---
def cadastrar_usuario(bd):
    nome = input("Digite o nome do participante: ").strip()
    if nome in bd["usuarios"]:
        print("Usuário já cadastrado!")
    else:
        bd["usuarios"][nome] = 0
        salvar_bd(bd)
        print(f"Usuário {nome} cadastrado com sucesso!")

# --- CRUD JOGOS ---
def listar_jogos(bd):
    print("\n--- JOGOS DA COPA ---")
    for id_jogo, jogo in bd["jogos"].items():
        if jogo['status'] == 'pendente':
            print(f"[{id_jogo}] {jogo['time_a']} x {jogo['time_b']} (Pendente)")
        else:
            print(f"[{id_jogo}] {jogo['time_a']} {jogo['gols_a']} x {jogo['gols_b']} {jogo['time_b']} (Finalizado)")

def registrar_resultado_jogo(bd):
    listar_jogos(bd)
    id_jogo = input("\nDigite o ID do jogo para registrar o resultado final: ")
    
    if id_jogo in bd["jogos"] and bd["jogos"][id_jogo]['status'] == 'pendente':
        jogo = bd["jogos"][id_jogo]
        gols_a = int(input(f"Gols do {jogo['time_a']}: "))
        gols_b = int(input(f"Gols do {jogo['time_b']}: "))
        
        jogo['gols_a'] = gols_a
        jogo['gols_b'] = gols_b
        jogo['status'] = 'finalizado'
        
        calcular_pontuacoes(bd, id_jogo, gols_a, gols_b)
        salvar_bd(bd)
        print("Resultado registrado e pontos calculados!")
    else:
        print("Jogo não encontrado ou já finalizado!")

# --- CRUD PALPITES ---
def fazer_palpite(bd):
    nome = input("Qual o seu nome (usuário): ").strip()
    if nome not in bd["usuarios"]:
        print("Usuário não encontrado! Cadastre-se primeiro.")
        return
        
    listar_jogos(bd)
    id_jogo = input("\nDigite o ID do jogo que deseja palpitar: ")
    
    if id_jogo in bd["jogos"] and bd["jogos"][id_jogo]['status'] == 'pendente':
        jogo = bd["jogos"][id_jogo]
        
        # Verificar se já palpitou
        for p in bd["palpites"]:
            if p["usuario"] == nome and p["id_jogo"] == id_jogo:
                print("Você já palpitou neste jogo!")
                return
                
        gols_a = int(input(f"Seu palpite de gols para {jogo['time_a']}: "))
        gols_b = int(input(f"Seu palpite de gols para {jogo['time_b']}: "))
        
        bd["palpites"].append({
            "usuario": nome,
            "id_jogo": id_jogo,
            "gols_a": gols_a,
            "gols_b": gols_b
        })
        salvar_bd(bd)
        print("Palpite registrado com sucesso!")
    else:
        print("Jogo indisponível para palpites!")

# --- LÓGICA DE PONTUAÇÃO ---
def calcular_pontuacoes(bd, id_jogo, resultado_gols_a, resultado_gols_b):
    for palpite in bd["palpites"]:
        if palpite["id_jogo"] == id_jogo:
            usuario = palpite["usuario"]
            palpite_a = palpite["gols_a"]
            palpite_b = palpite["gols_b"]
            
            pontos_ganhos = 0
            
            # 1. Acertou na mosca (Placar exato)
            if palpite_a == resultado_gols_a and palpite_b == resultado_gols_b:
                pontos_ganhos = 10
            else:
                # 2. Acertou apenas o vencedor ou empate (3 pontos)
                vencedor_real = "A" if resultado_gols_a > resultado_gols_b else "B" if resultado_gols_b > resultado_gols_a else "Empate"
                vencedor_palpite = "A" if palpite_a > palpite_b else "B" if palpite_b > palpite_a else "Empate"
                
                if vencedor_real == vencedor_palpite:
                    pontos_ganhos = 3
                    
            bd["usuarios"][usuario] += pontos_ganhos

# --- RANKING E EXIBIÇÃO ---
def exibir_ranking(bd):
    print("\n--- RANKING DO BOLÃO ---")
    usuarios_ordenados = sorted(bd["usuarios"].items(), key=lambda x: x[1], reverse=True)
    for i, (nome, pontos) in enumerate(usuarios_ordenados, 1):
        print(f"{i}º Lugar: {nome} - {pontos} pontos")

def menu():
    bd = carregar_bd()
    while True:
        print("\n=== MENU BOLÃO DA COPA ===")
        print("1. Cadastrar Participante")
        print("2. Listar Jogos")
        print("3. Fazer Palpite")
        print("4. Registrar Resultado do Jogo (Admin)")
        print("5. Ver Ranking Atual")
        print("0. Sair")
        
        opcao = input("Escolha uma opção: ")
        
        if opcao == '1': cadastrar_usuario(bd)
        elif opcao == '2': listar_jogos(bd)
        elif opcao == '3': fazer_palpite(bd)
        elif opcao == '4': registrar_resultado_jogo(bd)
        elif opcao == '5': exibir_ranking(bd)
        elif opcao == '0':
            print("Saindo do bolão...")
            break
        else:
            print("Opção inválida.")

if __name__ == "__main__":
    menu()
