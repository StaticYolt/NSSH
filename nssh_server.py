import socket
import subprocess
import argparse
import threading

s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

port = 9090

s.bind(('', port))
s.listen(5)

def handle_client(conn : socket.socket):
    client_user = conn.recv(1024).decode()
    print(f'{client_user} connected')

    while True:
        data = conn.recv(1024)
        if not data:
            break

        command = data.decode()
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
        conn.send(output.encode())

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
