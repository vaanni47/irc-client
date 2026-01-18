import socket
import json
import argparse
import threading
from colorama import Fore, Style, init

init(autoreset=True)

parser = argparse.ArgumentParser(description="Vaanni's IRC Client")
parser.add_argument("--server", default="irc.libera.chat")
parser.add_argument("--port", type=int, default=6667)
parser.add_argument("--nick", required=True)
parser.add_argument("--channel", required=True)
args = parser.parse_args()

server = args.server
port = args.port
nick = args.nick
channel = "#" + args.channel.lstrip("#")

sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
sock.connect((server, port))

def send(cmd):
    sock.sendall((cmd + "\r\n").encode())

def recv_loop():
    while True:
        data = sock.recv(4096).decode(errors="ignore")

        for line in data.split("\r\n"):
            if not line:
                continue

            if line.startswith("PING"):
                send("PONG " + line.split()[1])
                continue

            print(Fore.MAGENTA + line)

            if "PRIVMSG" in line:
                user = line.split("!")[0][1:]
                msg = line.split(" :",1)[1].lower()

                if "hi" in msg or "hello" in msg:
                    send(f"PRIVMSG {channel} :Hello {user}! I am Vaanni’s smart bot 🤖")

                if "who are you" in msg:
                    send(f"PRIVMSG {channel} :I am a Python IRC bot built from raw sockets by Vaanni!")


def input_loop():
    print(Fore.YELLOW + "Type /help for commands\n")

    while True:
        msg = input(Fore.GREEN + "> ").strip()

        if not msg:
            continue

        if msg.startswith("/"):
            parts = msg.split()

            if parts[0] == "/quit":
                print(Fore.RED + "Quitting IRC...")
                send("QUIT :Bye from Vaanni")
                sock.close()
                exit()

            elif parts[0] == "/nick" and len(parts) > 1:
                new_nick = parts[1]
                send(f"NICK {new_nick}")
                print(Fore.YELLOW + f"→ Nick changed to {new_nick}")

            elif parts[0] == "/join" and len(parts) > 1:
                new_channel = parts[1]
                send(f"JOIN {new_channel}")
                print(Fore.YELLOW + f"→ Joined {new_channel}")

            elif parts[0] == "/msg" and len(parts) > 2:
                user = parts[1]
                text = " ".join(parts[2:])
                send(f"PRIVMSG {user} :{text}")
                print(Fore.CYAN + f"[DM to {user}] {text}")

            elif parts[0] == "/help":
                print(Fore.BLUE + """
Commands:
 /quit               Exit IRC
 /nick <name>        Change nickname
 /join <#channel>    Join a channel
 /msg <user> <text>  Send DM
 /help               Show this help
""")

            else:
                print(Fore.RED + "Unknown command. Type /help")

        else:
            send(f"PRIVMSG {channel} :{msg}")

send(f"NICK {nick}")
send(f"USER {nick} 0 * :{nick}")
send(f"JOIN {channel}")

threading.Thread(target=recv_loop, daemon=True).start()
input_loop()


