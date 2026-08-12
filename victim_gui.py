import tkinter as tk
from datetime import datetime
from trojan import start_trojan
import threading


# ============================================================
# WINDOW
# ============================================================

root = tk.Tk()

root.title("Windows Desktop - Simulation")
root.geometry("1000x600")
root.resizable(False, False)


# ============================================================
# DESKTOP
# ============================================================

desktop = tk.Frame(
    root,
    bg="#1b4f72"
)

desktop.pack(
    fill="both",
    expand=True
)


# ============================================================
# ACTIVITY LOG
# ============================================================

activity_frame = tk.Frame(
    desktop,
    bg="#eeeeee",
    bd=2,
    relief="groove"
)

activity_frame.place(
    x=650,
    y=40,
    width=300,
    height=350
)


activity_title = tk.Label(
    activity_frame,
    text="System Activity",
    font=("Arial", 12, "bold"),
    bg="#eeeeee"
)

activity_title.pack(
    pady=10
)


activity_log = tk.Text(
    activity_frame,
    width=34,
    height=18,
    state="disabled"
)

activity_log.pack(
    padx=10
)


def add_log(message):

    timestamp = datetime.now().strftime("%H:%M:%S")

    activity_log.config(
        state="normal"
    )

    activity_log.insert(
        "end",
        f"[{timestamp}] {message}\n"
    )

    activity_log.config(
        state="disabled"
    )

    activity_log.see("end")


# ============================================================
# CREATED FILE
# ============================================================

file_created = False


def show_created_file():

    global file_created

    # Don't create multiple icons
    if file_created:
        add_log("test_file.txt already exists on desktop")
        return

    file_created = True

    file_button = tk.Button(
        desktop,
        text="📄\ntest_file.txt",
        font=("Arial", 11),
        width=12,
        height=4,
        command=lambda: add_log(
            "User opened test_file.txt"
        )
    )

    file_button.place(
        x=40,
        y=150
    )

    add_log(
        "New file appeared on desktop"
    )


# ============================================================
# TROJAN LOG HANDLER
# ============================================================

def trojan_log(message):

    # Display normal Trojan activity
    add_log(message)

    # Special event sent by trojan.py
    if message == "FILE_CREATED":

        # Tkinter GUI updates must happen
        # on the main GUI thread.
        root.after(
            0,
            show_created_file
        )


# ============================================================
# FAKE APPLICATION
# ============================================================

def open_fake_application():

    add_log(
        "User launched Photo Viewer"
    )

    add_log(
        "Starting Trojan simulation..."
    )

    threading.Thread(
        target=start_trojan,
        args=(trojan_log,),
        daemon=True
    ).start()


app_button = tk.Button(
    desktop,
    text="📷\nPhoto Viewer",
    font=("Arial", 11),
    width=12,
    height=4,
    command=open_fake_application
)

app_button.place(
    x=40,
    y=40
)


# ============================================================
# INITIAL ACTIVITY
# ============================================================

add_log(
    "Windows simulation started"
)

add_log(
    "Waiting for user activity..."
)


# ============================================================
# TASKBAR
# ============================================================

taskbar = tk.Frame(
    root,
    bg="#202020",
    height=45
)

taskbar.pack(
    side="bottom",
    fill="x"
)


start_button = tk.Button(
    taskbar,
    text="⊞ Start",
    bg="#202020",
    fg="white",
    bd=0,
    font=("Arial", 11)
)

start_button.pack(
    side="left",
    padx=10
)


# ============================================================
# CLOCK
# ============================================================

clock_label = tk.Label(
    taskbar,
    bg="#202020",
    fg="white",
    font=("Arial", 10)
)

clock_label.pack(
    side="right",
    padx=15
)


def update_clock():

    current_time = datetime.now().strftime(
        "%H:%M:%S"
    )

    clock_label.config(
        text=current_time
    )

    root.after(
        1000,
        update_clock
    )


update_clock()


# ============================================================
# START GUI
# ============================================================

root.mainloop()