import socket
import sys
import re
import firebase_admin
from firebase_admin import credentials, db
import os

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

# Caminho para o arquivo JSON com as credenciais do Firebase
cred_path = r"D:\Projects\Understanding-TCPR-Protocol\credentials\kdatracker-d3c35-firebase-adminsdk-iu4w6-7deaa9be5e.json"

if os.path.exists(cred_path):
    print("O arquivo de credenciais foi encontrado.")
else:
    print("Erro: O arquivo de credenciais não foi encontrado. Verifique o caminho.")

def initialize_firebase():
    cred = credentials.Certificate(cred_path)
    firebase_admin.initialize_app(cred, {
        'databaseURL': 'https://kdatracker-d3c35-default-rtdb.firebaseio.com/'  # Substitua pela URL do seu Realtime Database
    })
    
def update_firebase(kills, deaths):
    ref = db.reference('players')

    # Atualizar as contagens de abates e mortes no Firebase
    for player in set(kills.keys()).union(deaths.keys()):
        ref.child(player).set({
            'kills': kills.get(player, 0),
            'deaths': deaths.get(player, 0)
        })

    # Ordenar os jogadores por abates em ordem decrescente
    sorted_players = sorted(kills.items(), key=lambda item: item[1], reverse=True)

    # Atualizar a lista ordenada no Firebase
    leaderboard_ref = db.reference('leaderboard')
    leaderboard_ref.set([{player: {'kills': kills[player], 'deaths': deaths.get(player, 0)}} for player, _ in sorted_players])

# Script principal
if len(sys.argv) <= 2:
    print("Usage: tcpr_kill_tracker.py [server] [port]")
    sys.exit()

server = sys.argv[1]
port = int(sys.argv[2])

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

# Inicializar Firebase
initialize_firebase()

try:
    while True:
        line, rest = read_until_newline(sock, rest)
        print("[DEBUG] Received line:", line)
        
        # Exemplo de mensagem: "Kill: killer killed victim"
        kill_result = re.search(r"Kill: (.*) killed (.*)", line)
        
        if kill_result is not None:
            killer = kill_result.group(1).strip()
            victim = kill_result.group(2).strip()

            # Atualizar contagem de kills e deaths
            kills[killer] = kills.get(killer, 0) + 1
            deaths[victim] = deaths.get(victim, 0) + 1

            print(f"{killer} has killed {victim}")
            print(f"Kills: {kills[killer]} Deaths: {deaths[victim]}")
        
        # Atualizar Firebase com as novas contagens
        update_firebase(kills, deaths)

        print("[Server]", line)

except EOFError:
    print("[TCPR] Connection lost.")
finally:
    sock.close()  # Fechar o socket ao final