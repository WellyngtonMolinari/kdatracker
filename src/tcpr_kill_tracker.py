import socket
import sys
import re

def read_until_newline(sock, rest):
    # Se rest já contiver uma linha completa, retorne-a
    if len(rest) >= 1:
        newline_pos = rest.find("\n")
        if newline_pos != -1:
            return rest[:newline_pos], rest[newline_pos + 1:]

    # Continuar a ler do socket até encontrar uma nova linha
    chunk_list = [rest]

    while True:
        data = sock.recv(1024).decode()  # Receber dados do socket
        if not data:
            raise EOFError("Socket closed")  # Conexão fechada

        chunk_list.append(data)
        joined_data = "".join(chunk_list)
        newline_pos = joined_data.find("\n")

        if newline_pos != -1:
            return joined_data[:newline_pos], joined_data[newline_pos + 1:]

# Função principal de execução do script
if len(sys.argv) <= 2:
    print("Usage: tcpr_kill_tracker.py [server] [port]")
    sys.exit()

server = sys.argv[1]
port = int(sys.argv[2])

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
        
        print("[Server]", line)

except EOFError:
    print("[TCPR] Connection lost.")
finally:
    sock.close()  # Fechar o socket ao final
