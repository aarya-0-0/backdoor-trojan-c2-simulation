import socket
import threading
import time
import platform
import os


CONTROLLER_IP = "127.0.0.1"
CONTROLLER_PORT = 5000


# ============================================================
# MESSAGE FUNCTIONS
# ============================================================

def send_message(client, message):

    client.sendall(
        (message + "\n").encode()
    )


def receive_message(client):

    data = b""

    while b"\n" not in data:

        chunk = client.recv(4096)

        if not chunk:
            return None

        data += chunk

    line, _, remaining = data.partition(
        b"\n"
    )

    return line.decode()


# ============================================================
# TROJAN SIMULATION
# ============================================================

def start_trojan(log_callback):

    def log(message):

        log_callback(message)


    # ========================================================
    # CONNECT TO C2
    # ========================================================

    client = socket.socket(
        socket.AF_INET,
        socket.SOCK_STREAM
    )

    try:

        log(
            "Trojan simulation started"
        )

        log(
            "Connecting to C2..."
        )

        client.connect(
            (
                CONTROLLER_IP,
                CONTROLLER_PORT
            )
        )

        log(
            "Connected to C2"
        )

    except ConnectionRefusedError:

        log(
            "C2 server is not running"
        )

        return


    # ========================================================
    # BEACON THREAD
    # ========================================================

    def beacon():

        while True:

            try:

                send_message(
                    client,
                    "BEACON|alive"
                )

                log(
                    "Beacon sent"
                )

                time.sleep(10)

            except:

                log(
                    "Beacon connection lost"
                )

                break


    threading.Thread(
        target=beacon,
        daemon=True
    ).start()


    # ========================================================
    # COMMAND LOOP
    # ========================================================

    while True:

        try:

            message = receive_message(
                client
            )

            if message is None:

                log(
                    "Connection lost"
                )

                break

        except:

            log(
                "Connection error"
            )

            break


        # ====================================================
        # IGNORE NON-COMMAND MESSAGES
        # ====================================================

        if not message.startswith(
            "COMMAND|"
        ):

            log(
                f"Ignored message: {message}"
            )

            continue


        # ====================================================
        # EXTRACT COMMAND
        # ====================================================

        command = message.split(
            "|",
            1
        )[1]

        log(
            f"Received command: {command}"
        )


        # ====================================================
        # PING
        # ====================================================

        if command == "PING":

            response = "PONG"


        # ====================================================
        # SYSTEM INFORMATION
        # ====================================================

        elif command == "INFO":

            response = (
                f"System: {platform.system()}\n"
                f"Hostname: {platform.node()}\n"
                f"Architecture: {platform.machine()}"
            )


        # ====================================================
        # LIST TEST FILES
        # ====================================================

        elif command == "LIST_TEST":

            os.makedirs(
                "simulation_data",
                exist_ok=True
            )

            files = os.listdir(
                "simulation_data"
            )

            if files:

                response = "\n".join(
                    files
                )

            else:

                response = (
                    "No simulation files."
                )


        # ====================================================
        # CREATE TEST FILE
        # ====================================================

        elif command == "CREATE_TEST":

            os.makedirs(
                "simulation_data",
                exist_ok=True
            )

            with open(
                "simulation_data/test_file.txt",
                "w"
            ) as file:

                file.write(
                    "This is a harmless simulation file."
                )

            response = (
                "Test file created."
            )

            # Tell the victim GUI that
            # the file was created.

            log(
                "FILE_CREATED"
            )


        # ====================================================
        # EXIT
        # ====================================================

        elif command == "EXIT":

            response = (
                "Trojan simulation shutting down."
            )

            send_message(
                client,
                f"RESPONSE|{command}|{response}"
            )

            log(
                "Simulation stopped"
            )

            break


        # ====================================================
        # UNKNOWN COMMAND
        # ====================================================

        else:

            response = (
                "Unknown command."
            )


        # ====================================================
        # SEND RESPONSE TO C2
        # ====================================================

        send_message(
            client,
            f"RESPONSE|{command}|{response}"
        )

        log(
            f"Response sent: {command}"
        )


    # ========================================================
    # CLOSE CONNECTION
    # ========================================================

    client.close()