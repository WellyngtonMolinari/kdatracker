import socket
import sys
import re
import firebase_admin
from firebase_admin import credentials, db
import os

# Função para ler dados do socket até encontrar uma nova linha
def read_until_newline(sock, rest):
    if len(rest) >= 1:
        newline_pos = rest.find("\n")
        if newline_pos != -1:
            return rest[:newline_pos], rest[newline_pos + 1:]

    chunk_list = [rest]

    while True:
        data = sock.recv(1024).decode()
        if not data:
            raise EOFError("Socket closed")

        chunk_list.append(data)
        joined_data = "".join(chunk_list)
        newline_pos = joined_data.find("\n")

        if newline_pos != -1:
            return joined_data[:newline_pos], joined_data[newline_pos + 1:]

# Função para sanitizar os nomes dos jogadores
def sanitize_name(name):
    # Substituir caracteres ilegais por underscore e remover espaços extras
    sanitized_name = re.sub(r'[^a-zA-Z0-9_]', '_', name)
    return sanitized_name.strip('_')

# Inicializa a conexão com o Firebase
def initialize_firebase(cred_path):
    cred = credentials.Certificate(cred_path)
    firebase_admin.initialize_app(cred, {
        'databaseURL': 'https://kdatracker-d3c35-default-rtdb.firebaseio.com/'
    })

# Atualiza as contagens de abates e mortes no Firebase
def update_firebase(kills, deaths):
    ref = db.reference('players')

    # Atualizar as contagens de abates e mortes no Firebase
    for player in set(kills.keys()).union(deaths.keys()):
        sanitized_player = sanitize_name(player)
        ref.child(sanitized_player).update({
            'kills': kills.get(player, 0),
            'deaths': deaths.get(player, 0)
        })

    # Ordenar os jogadores por abates em ordem decrescente
    sorted_players = sorted(kills.items(), key=lambda item: item[1], reverse=True)

    # Manter apenas o top 10 jogadores
    top_10_players = sorted_players[:10]

    # Atualizar o placar no Firebase
    leaderboard_ref = db.reference('leaderboard')
    leaderboard_ref.set([
        {
            'player': sanitize_name(player),
            'kills': kills[player],
            'deaths': deaths.get(player, 0)
        } for player, _ in top_10_players
    ])

def main():
    # Verificar argumentos
    if len(sys.argv) <= 2:
        print("Usage: tcpr_kill_tracker.py [server] [port]")
        sys.exit()

    server = sys.argv[1]
    port = int(sys.argv[2])

    # Caminho para o diretório onde o script está localizado
    script_dir = os.path.dirname(os.path.abspath(__file__))

    # Caminho para o arquivo JSON relativo ao script
    cred_path = os.path.join(script_dir, "../credentials/kdatracker-d3c35-firebase-adminsdk-iu4w6-7deaa9be5e.json")

    if not os.path.exists(cred_path):
        print("Erro: O arquivo de credenciais não foi encontrado. Verifique o caminho.")
        sys.exit()

    # Inicializar Firebase
    initialize_firebase(cred_path)

    # Inicializar conexão com o servidor
    sock = socket.socket()
    try:
        sock.connect((server, port))
    except ConnectionError:
        print("[TCPR] Connection error")
        sys.exit()

    pwd = input("[TCPR] Enter password: ")
    sock.send((pwd + "\n").encode())

    rest = ""
    kills = {}
    deaths = {}

    try:
        while True:
            line, rest = read_until_newline(sock, rest)
            
            # Exemplo de mensagem: "Kill: killer killed victim"
            kill_result = re.search(r"Kill: (.*) killed (.*)", line)
            
            if kill_result is not None:
                killer = kill_result.group(1).strip()
                victim = kill_result.group(2).strip()

                # Atualizar contagem de kills e deaths
                kills[killer] = kills.get(killer, 0) + 1
                deaths[victim] = deaths.get(victim, 0) + 1

                # Atualizar Firebase com as novas contagens
                update_firebase(kills, deaths)
    
    except EOFError:
        print("[TCPR] Connection lost.")
    finally:
        sock.close()  # Fechar o socket ao final

if __name__ == "__main__":
    main()
