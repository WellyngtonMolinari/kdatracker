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
   ```
   
Replace [server_ip] with your server's IP address and [port] with the port (default is 50301).

Enter the RCON Password:

The script will prompt you to enter the RCON password defined in your server configuration.

**Implementation Details**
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
