#!/opt/homebrew/bin/python3
import socket
import re
import argparse
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.fernet import Fernet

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

pem_len = int.from_bytes(s.recv(4), 'big')
public_pem_data = s.recv(pem_len)
while len(public_pem_data) < pem_len:
    public_pem_data += s.recv(pem_len - len(public_pem_data))
server_public_key = serialization.load_pem_public_key(public_pem_data)

sym_key = Fernet.generate_key()
enc_sym_key = server_public_key.encrypt(sym_key,
                                        padding.OAEP(mgf=padding.MGF1(algorithm=hashes.SHA256()),
                                                    algorithm=hashes.SHA256(),
                                                    label=None))
s.send(enc_sym_key)
cipher = Fernet(sym_key)
print("You are connected to nssh server. Type 'exit' to quit.")

while True:
    cmd = input("nssh> ").strip()
    if not cmd:
        continue
    enc_cmd = cipher.encrypt(cmd.encode())
    s.send(enc_cmd)
    if cmd == "exit":
        break
    data = s.recv(4096)
    print("\n" + cipher.decrypt(data).decode())
s.close()

        
