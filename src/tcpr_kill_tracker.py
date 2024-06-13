#!/usr/bin/python

import socket
import sys
import re  # Regular expression

# Read from the socket until the newline character.
# Unfortunately python sockets doesn't have a simple feature for that.
def readUntilNewline(sock, rest):
    if len(rest) >= 2:
        return (rest[0], rest[1:])

    chunkList = rest

    while True:
        data = sock.recv(1024).decode()
        if not data:
            raise EOFError("Socket closed")

        chunkList.append(data)
        tokenized = data.split("\n")

        if "\n" in data:
            return ("".join(chunkList[:-1]) + tokenized[0], tokenized[1:])

# Main script execution
if len(sys.argv) <= 2:
    print("Usage: tcpr_kill_tracker.py [server] [port]")
    sys.exit()

sock = socket.socket()

try:
    sock.connect((sys.argv[1], int(sys.argv[2])))
except ConnectionError:
    print("[TCPR] Connection error")
    sys.exit()

pwd = input("[TCPR] Enter password: ")
sock.send((pwd + "\n").encode())

rest = []
kills = {}
deaths = {}

try:
    while True:
        line, rest = readUntilNewline(sock, rest)

        chatResult = re.search("\[\d{2}:\d{2}:\d{2}\] \<(.*)\> (.*)", line)
        killResult = re.search("\[\d{2}:\d{2}:\d{2}\] (.*) killed (.*)", line)

        if chatResult is not None:
            chatSender = chatResult.group(1)
            chatMessage = chatResult.group(2)

            print("[App] Received chat message from '", chatSender, "': '", chatMessage, "'", sep="")

            if chatMessage == "!help":
                sock.send(("/msg Hi, " + chatSender + ", welcome to this server! Some useful info: ...\n").encode())

        if killResult is not None:
            killer = killResult.group(1)
            victim = killResult.group(2)

            kills[killer] = kills.get(killer, 0) + 1
            deaths[victim] = deaths.get(victim, 0) + 1

            print(f"{killer} has killed {victim}")
            print(f"Kills: {kills[killer]} Deaths: {deaths[victim]}")

        print("[Server]", line)
except EOFError:
    print("[TCPR] Connection lost.")
