Implementing a Death/Kills Tracker on a KAG Server using TCPR
Understanding TCPR Protocol
TCPR (TCP Remote Console) allows remote management and monitoring of your KAG server via a TCP connection. Here’s how it works:

Enabling TCPR
Set up the server configuration:
Enable TCPR by setting sv_tcpr to 1.
Define a secure RCON password with sv_rconpassword. This password will be used for TCPR authentication.
Ensure TCP port 50301 is forwarded. KAG uses UDP on the same port, but TCP is required for TCPR.
Establishing a Connection
Connect to the server:
Use a TCP client to connect to your server’s IP address and port 50301.
Authenticate by sending the RCON password followed by a newline character (\n or \r\n).
Sending Commands
Send commands:
After authentication, send commands just as you would in the in-game console, prefixed by /.
To broadcast a message, use /msg Your message here\n.
Reading Server Messages
Read incoming messages:
Messages from the server are prefixed with a timestamp ([HH:MM:SS]).
Handle each message appropriately, checking for chat logs, player actions, or other events.
Handling Messages
Process the incoming data:
Continuously read data until a newline character is encountered.
Identify the type of message (chat, kill, etc.) and take action based on its content.
Python TCPR Script Explained
The provided Python script connects to the KAG server, reads messages, and responds to specific chat commands. Let’s break down its functionality:

Imports and Socket Initialization
python

import socket
import sys
import re  # Regular expression
These imports provide necessary libraries for networking, system operations, and pattern matching.
Reading Data Until Newline
python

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
This function reads data from the socket until a newline character is encountered, handling cases where messages might be split across multiple packets.
Main Script Execution
python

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
Checks for correct command-line arguments, establishes a TCP connection to the server, and sends the RCON password for authentication.
Sending a Test Message
python

sock.send("/msg Hello from Python!\n".encode())
Sends a test message to verify the connection.
Reading and Processing Server Messages
python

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
This loop continuously reads messages from the server, identifies chat messages using regular expressions, and responds to the !help command.
Modifying the Script for Kill/Death Tracking
To track kills and deaths, follow these steps:

Identify Kill/Death Messages
Modify the regular expression to detect kill/death messages. Typically, these messages follow a specific format in server logs.
Update the Regular Expression
python

killResult = re.search("\[\d{2}:\d{2}:\d{2}\] (.*) killed (.*)", line)
This regex matches messages indicating one player killed another.
Track Kills and Deaths
Use dictionaries to store kills and deaths for each player:
python

kills = {}
deaths = {}

if killResult is not None:
    killer = killResult.group(1)
    victim = killResult.group(2)

    kills[killer] = kills.get(killer, 0) + 1
    deaths[victim] = deaths.get(victim, 0) + 1

    print(f"{killer} has killed {victim}")
    print(f"Kills: {kills[killer]} Deaths: {deaths[victim]}")
Integrate Into the Main Loop
Add the kill tracking logic to the main loop where messages are processed:
python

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
Server Configuration: Ensure your server is correctly configured and the TCPR port is accessible.
Regular Expressions: Tailor the regex patterns to match your server’s specific log formats.
Data Persistence: Extend the script to save statistics to a file or database, or to create more complex responses based on player actions.
This setup provides a solid foundation for adding a kills/deaths tracker to your KAG server using TCPR.
