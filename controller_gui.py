import tkinter as tk
from datetime import datetime
import socket
import threading


HOST = "127.0.0.1"
PORT = 5000

connection = None
beacon_count = 0


# -----------------------------
# Main Window
# -----------------------------

root = tk.Tk()

root.title("C2 Controller - Simulation")
root.geometry("900x650")
root.resizable(False, False)


background = tk.Frame(
    root,
    bg="#1e1e1e"
)

background.pack(
    fill="both",
    expand=True
)


# -----------------------------
# Header
# -----------------------------

header = tk.Label(
    background,
    text="C2 CONTROLLER — SIMULATION",
    font=("Arial", 20, "bold"),
    bg="#1e1e1e",
    fg="white"
)

header.pack(pady=15)


# -----------------------------
# Connection information
# -----------------------------

connection_frame = tk.Frame(
    background,
    bg="#2b2b2b"
)

connection_frame.pack(
    fill="x",
    padx=20,
    pady=5
)


status_label = tk.Label(
    connection_frame,
    text="Victim Status: ● OFFLINE",
    font=("Arial", 12, "bold"),
    bg="#2b2b2b",
    fg="white"
)

status_label.pack(
    side="left",
    padx=15,
    pady=10
)


target_label = tk.Label(
    connection_frame,
    text="Target: 127.0.0.1",
    font=("Arial", 11),
    bg="#2b2b2b",
    fg="white"
)

target_label.pack(
    side="left",
    padx=15
)


# -----------------------------
# Beacon information
# -----------------------------

beacon_frame = tk.Frame(
    background,
    bg="#2b2b2b"
)

beacon_frame.pack(
    fill="x",
    padx=20,
    pady=5
)


last_beacon_label = tk.Label(
    beacon_frame,
    text="Last Beacon: --",
    font=("Arial", 11),
    bg="#2b2b2b",
    fg="white"
)

last_beacon_label.pack(
    side="left",
    padx=15,
    pady=10
)


beacon_count_label = tk.Label(
    beacon_frame,
    text="Beacon Count: 0",
    font=("Arial", 11),
    bg="#2b2b2b",
    fg="white"
)

beacon_count_label.pack(
    side="left",
    padx=15
)


# -----------------------------
# Response section
# -----------------------------

response_title = tk.Label(
    background,
    text="RESPONSE",
    font=("Arial", 13, "bold"),
    bg="#1e1e1e",
    fg="white"
)

response_title.pack(
    pady=(15, 5)
)


response_box = tk.Text(
    background,
    height=7,
    width=90,
    state="disabled"
)

response_box.pack(
    padx=20
)


# -----------------------------
# Activity log
# -----------------------------

activity_title = tk.Label(
    background,
    text="ACTIVITY",
    font=("Arial", 13, "bold"),
    bg="#1e1e1e",
    fg="white"
)

activity_title.pack(
    pady=(10, 5)
)


activity_box = tk.Text(
    background,
    height=7,
    width=90,
    state="disabled"
)

activity_box.pack(
    padx=20
)


def add_activity(message):

    timestamp = datetime.now().strftime("%H:%M:%S")

    def update():

        activity_box.config(
            state="normal"
        )

        activity_box.insert(
            "end",
            f"[{timestamp}] {message}\n"
        )

        activity_box.config(
            state="disabled"
        )

        activity_box.see("end")

    root.after(0, update)


# -----------------------------
# Network functions
# -----------------------------

def send_message(message):

    global connection

    if connection is None:
        add_activity("No victim connected.")
        return

    try:

        connection.sendall(
            (message + "\n").encode()
        )

        add_activity(
            f"Sent: {message}"
        )

    except:

        add_activity(
            "Failed to send message."
        )


def receive_message(sock):

    data = b""

    while b"\n" not in data:

        chunk = sock.recv(4096)

        if not chunk:
            return None

        data += chunk

    line, _ = data.split(
        b"\n",
        1
    )

    return line.decode()


# -----------------------------
# Victim communication
# -----------------------------

def handle_victim(sock):

    global beacon_count

    while True:

        try:

            message = receive_message(sock)

            if message is None:
                break

            # Beacon

            if message.startswith("BEACON|"):

                beacon_count += 1

                current_time = datetime.now().strftime(
                    "%H:%M:%S"
                )

                def update_beacon():

                    last_beacon_label.config(
                        text=f"Last Beacon: {current_time}"
                    )

                    beacon_count_label.config(
                        text=f"Beacon Count: {beacon_count}"
                    )

                root.after(
                    0,
                    update_beacon
                )

                add_activity(
                    "Beacon received"
                )

            # Response

            elif message.startswith("RESPONSE|"):

                parts = message.split(
                    "|",
                    2
                )

                if len(parts) == 3:

                    command = parts[1]
                    response = parts[2]

                    def update_response():

                        response_box.config(
                            state="normal"
                        )

                        response_box.delete(
                            "1.0",
                            "end"
                        )

                        response_box.insert(
                            "end",
                            response
                        )

                        response_box.config(
                            state="disabled"
                        )

                    root.after(
                        0,
                        update_response
                    )

                    add_activity(
                        f"Response received: {command}"
                    )

        except:

            break

    add_activity(
        "Victim disconnected."
    )


# -----------------------------
# Start C2 server
# -----------------------------

def start_server():

    global connection

    server = socket.socket(
        socket.AF_INET,
        socket.SOCK_STREAM
    )

    server.bind(
        (HOST, PORT)
    )

    server.listen(1)

    add_activity(
        f"C2 listening on {HOST}:{PORT}"
    )

    while True:

        try:

            sock, address = server.accept()

            connection = sock

            status_label.config(
                text="Victim Status: ● ONLINE"
            )

            add_activity(
                f"Victim connected from {address}"
            )

            threading.Thread(
                target=handle_victim,
                args=(sock,),
                daemon=True
            ).start()

        except:

            break


# -----------------------------
# Commands
# -----------------------------

def command_clicked(command):

    send_message(
        f"COMMAND|{command}"
    )


command_title = tk.Label(
    background,
    text="COMMANDS",
    font=("Arial", 13, "bold"),
    bg="#1e1e1e",
    fg="white"
)

command_title.pack(
    pady=(15, 5)
)


command_frame = tk.Frame(
    background,
    bg="#1e1e1e"
)

command_frame.pack()


tk.Button(
    command_frame,
    text="PING",
    width=18,
    height=2,
    command=lambda: command_clicked("PING")
).grid(row=0, column=0, padx=8, pady=5)


tk.Button(
    command_frame,
    text="SYSTEM INFO",
    width=18,
    height=2,
    command=lambda: command_clicked("INFO")
).grid(row=0, column=1, padx=8, pady=5)


tk.Button(
    command_frame,
    text="LIST TEST",
    width=18,
    height=2,
    command=lambda: command_clicked("LIST_TEST")
).grid(row=1, column=0, padx=8, pady=5)


tk.Button(
    command_frame,
    text="CREATE TEST",
    width=18,
    height=2,
    command=lambda: command_clicked("CREATE_TEST")
).grid(row=1, column=1, padx=8, pady=5)


# -----------------------------
# Start server thread
# -----------------------------

threading.Thread(
    target=start_server,
    daemon=True
).start()


# -----------------------------
# Start GUI
# -----------------------------

root.mainloop()