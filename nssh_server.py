
import socket
import subprocess
import argparse
import threading
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.fernet import Fernet


s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

port = 9090

s.bind(('', port))
s.listen(5)

# Creating private and public keys
private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
public_key = private_key.public_key()
public_pem = public_key.public_bytes(encoding=serialization.Encoding.PEM,
                                     format=serialization.PublicFormat.SubjectPublicKeyInfo)


def handle_client(conn : socket.socket):
    client_user = conn.recv(1024).decode()
    
    # Setting up secure conenction
    conn.send(len(public_pem).to_bytes(4, 'big'))
    conn.send(public_pem)
    enc_sym_key : rsa.RSAPublicKey= conn.recv(4096)
    sym_key = private_key.decrypt(enc_sym_key,
                            padding.OAEP(mgf=padding.MGF1(algorithm=hashes.SHA256()),
                                            algorithm=hashes.SHA256(),
                                            label=None))
    cipher = Fernet(sym_key)
    print(f'{client_user} connected')

    while True:
        data = conn.recv(1024)
        if not data:
            break

        command = cipher.decrypt(data).decode()
        if command == 'exit':
            break

        # Run the command in a subprocess
        process = subprocess.Popen(
            ['/bin/bash', '-c', command],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )

        try:
            stdout, stderr = process.communicate(timeout=10)
        except subprocess.TimeoutExpired:
            process.kill()
            stdout, stderr = '', 'Command timed out.\n'
        # subprocess.run('echo', f'stdout: {stdout}')
        output = stdout + stderr
        output_enc = cipher.encrypt(output.encode())
        conn.send(output_enc)

    conn.close()


while True:
    client_conn, addr = s.accept()
    threading.Thread(target=handle_client, args=(client_conn,)).start()
    
    # data = c.recv(1024)
    # if not data:
    #     break
    # command = data.decode()
    # if command == 'exit':
    #     break
    # shell = subprocess.Popen(
    #     ['/bin/bash'],
    #     stdin=subprocess.PIPE,
    #     stdout=subprocess.PIPE,
    #     stderr=subprocess.PIPE,
    #     text=True
    # )

    # shell.stdin.write(command)
    # shell.stdin.flush()

    # output = shell.stdout.readline()

    # c.send(output.encode())

# c.close()
