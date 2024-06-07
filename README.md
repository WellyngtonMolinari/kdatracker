# Understanding-TCPR-Protocol

Understanding TCPR Protocol
TCPR (TCP Remote Console) allows you to remotely manage and monitor your KAG server through a TCP connection. Here’s a step-by-step understanding of how it works based on the provided documentation:

Enabling TCPR:

Ensure TCPR is enabled in your server configuration by setting sv_tcpr to 1.
Set sv_rconpassword to a secure password. This password will be used to authenticate your TCPR connection.
Make sure port 50301 is forwarded for TCP connections.
Establishing a Connection:

Use a TCP client to connect to the server’s IP and port (50301 by default).
Authenticate by sending the RCON password followed by a newline character (\n or \r\n).
Sending Commands:

After authentication, you can send commands similar to how you would in the in-game console, prefixed by /.
To send a message to all players, use /msg Your message here\n.
Reading Server Messages:

The server sends messages prefixed with the current time ([HH:MM:SS] format). These messages could include chat logs, console outputs, or other events.
Handling Messages:

Read incoming data until you reach a newline character.
Process each message to determine if it contains relevant information (e.g., chat messages, player kills).
Python TCPR Script Explained
The provided Python script connects to the KAG server, reads messages, and can respond to specific chat commands. Here’s a detailed explanation of each part:

Imports and Socket Initialization:

python
Copiar código
import socket
import sys
import re # Regular expression
These imports provide the necessary libraries for networking, system operations, and pattern matching.

Reading Data Until Newline:

python
Copiar código
def readUntilNewline(sock, rest):
    # Get the rest data from the last read, splitted over '\n'.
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
This function reads data from the socket until a newline character is encountered, handling cases where messages might be split across multiple packets.

Main Script Execution:

python
Copiar código
if len(sys.argv) <= 2:
    print("Usage: tcpr.py [server] [port]")
    sys.exit()

sock = socket.socket()

try:
    sock.connect((sys.argv[1], int(sys.argv[2])))
except ConnectionError:
    print("[TCPR] Connection error")
    sys.exit()

pwd = input("[TCPR] Enter password: ")
sock.send((pwd + "\n").encode())
This part checks for the correct command-line arguments, establishes a TCP connection to the server, and sends the RCON password for authentication.

Sending a Test Message:

python
Copiar código
sock.send("/msg Hello from Python!\n".encode())
A test message is sent to the server to verify the connection.

Reading and Processing Server Messages:

python
Copiar código
rest = []
try:
    while True:
        line, rest = readUntilNewline(sock, rest)

        chatResult = re.search("\[\d{2}:\d{2}:\d{2}\] \<(.*)\> (.*)", line)
        if chatResult is not None:
            chatSender = chatResult.group(1)
            chatMessage = chatResult.group(2)

            print("[App] Received chat message from '", chatSender, "': '", chatMessage, "'", sep="")

            if chatMessage == "!help":
                sock.send(("/msg Hi, " + chatSender + ", welcome to this server! Some useful info: ...\n").encode())

        print("[Server]", line)
except EOFError:
    print("[TCPR] Connection lost.")
This loop continuously reads messages from the server, checks for chat messages using regular expressions, and responds to the !help command.

Modifying the Script for Kill/Death Tracking
To extend this script to track kills and deaths, follow these steps:

Identify Kill/Death Messages:
Modify the regular expression to detect kill/death messages. These messages usually follow a specific format in the server logs. For example, if the log message looks like [15:28:10] PlayerA killed PlayerB, you can adjust the regex accordingly.

Update the Regular Expression:

python
Copiar código
killResult = re.search("\[\d{2}:\d{2}:\d{2}\] (.*) killed (.*)", line)
This regex looks for messages indicating that one player killed another.

Track Kills and Deaths:
Create dictionaries to keep track of each player’s kills and deaths:

python
Copiar código
kills = {}
deaths = {}

if killResult is not None:
    killer = killResult.group(1)
    victim = killResult.group(2)

    kills[killer] = kills.get(killer, 0) + 1
    deaths[victim] = deaths.get(victim, 0) + 1

    print(f"{killer} has killed {victim}")
    print(f"Kills: {kills[killer]} Deaths: {deaths[victim]}")
Integrate Into the Main Loop:
Add the kill tracking logic into the main loop where messages are processed:

python
Copiar código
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
Final Notes
Ensure your server is configured correctly and that the TCPR port is accessible.
Regular expressions need to be tailored to the exact format of your server’s messages.
You can extend this further by saving statistics to a file or database, or by creating more complex responses based on player actions.
This setup should provide a good starting point for adding a kills/deaths tracker to your KAG server.
