#!/opt/homebrew/bin/python3
import socket
import re
import argparse

DEFAULT_PORT = 2222
parser = argparse.ArgumentParser()
def parse_connection(val):
    conn = re.search(r'^([^@]+)@([^:]+)(?::(\d+))?$', val)
    if not conn:
        raise argparse.ArgumentTypeError(f"Invalid connection string: {val}")
    return conn.group(1), conn.group(2), conn.group(3)

parser.add_argument('connection', type=parse_connection)
args = parser.parse_args().connection
user, host = args[0], args[1]
port = int(args[2]) if len(args) > 2 and args[2] and int(args[2]) > 1500 else 2222

print(user, host, port)
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.connect((host, port))
s.send(user.encode())
print("You are connected to nssh server. Type 'exit' to quit.")

while True:
    cmd = input("nssh> ").strip()
    if not cmd:
        continue
    s.send(cmd.encode())
    if cmd == "exit":
        break
    data = s.recv(4096)
    print("\n" + data.decode())
s.close()

        
