# KAG TCPR Death/Kill Tracker

This repository provides a Python script to track deaths and kills on a King Arthur's Gold (KAG) server using the TCPR protocol. 

## Table of Contents
- [Introduction](#introduction)
- [Setup Instructions](#setup-instructions)
- [Usage](#usage)
- [Implementation Details](#implementation-details)
- [License](#license)

## Introduction

TCPR (TCP Remote Console) allows for remote management and monitoring of a KAG server. This script leverages TCPR to track and log player deaths and kills in real-time.

## Setup Instructions

### Prerequisites

- Ensure your KAG server is running and accessible.
- Python 3.x must be installed on the machine running the script.

### Enabling TCPR on the KAG Server

1. **Edit your server configuration:**
   - Set `sv_tcpr` to `1` to enable TCPR.
   - Define a secure password for `sv_rconpassword`. This password will be used for authentication.
   - Forward TCP port `50301` to your server (this is separate from the UDP port used by the game itself).

2. **Verify TCPR Configuration:**
   - Confirm that your server is reachable on port `50301` for TCP connections.

## Usage

1. **Clone the Repository:**

   ```bash
   git clone https://github.com/your-username/KAG-TCPR-DeathKill-Tracker.git
   cd KAG-TCPR-DeathKill-Tracker

2. **Navigate to the Source Directory:**

      ```bash
      cd src
      
Run the Script:

                     ```bash
                     
                     python tcpr_kill_tracker.py [server_ip] [port]
   
Replace [server_ip] with your server's IP address and [port] with the port (default is 50301).

Enter the RCON Password:

The script will prompt you to enter the RCON password defined in your server configuration.

** Implementation Details **
Understanding TCPR Protocol
TCPR is a simple TCP protocol for remote administration of KAG servers. Here’s how it operates:

Enabling TCPR:

Set sv_tcpr to 1 and define a password with sv_rconpassword.
Ensure TCP port 50301 is open and forwarded for remote access.
Establishing a Connection:

Use a TCP client to connect to the server’s IP and port 50301.
Authenticate by sending the RCON password followed by a newline character.
Sending Commands:

After authentication, send commands as you would in the in-game console, prefixed by /.
To send a message to all players, use /msg Your message here\n.
Reading Server Messages:

Messages from the server include a timestamp in [HH:MM:SS] format.
Script Explanation
The script connects to the KAG server, reads messages, and tracks player deaths and kills. Here’s a breakdown of its functionality:

Imports and Initialization:

python

                           ```bash
                           import socket
                           import sys
                           import re
                           These imports handle networking, system operations, and pattern matching.

Reading Data Until Newline:

python

          ```bash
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
            This function reads data from the socket until a newline character is encountered.

Connecting to the Server:

python

      ```bash
      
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
      This section checks command-line arguments, establishes a TCP connection, and authenticates with the server.

Processing Messages:

python

               ```bash
               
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
               This loop reads messages, identifies chat and kill logs, and updates the kill/death counters.

