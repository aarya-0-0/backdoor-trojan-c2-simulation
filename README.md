BACKDOOR TROJAN & C2 SIMULATION
================================

Purpose:
This project is a controlled cybersecurity simulation demonstrating
reverse connections, C2 communication, beaconing, and basic defensive
network analysis.

Requirements:
- Python 3
- Windows
- Wireshark (optional, for traffic analysis)

Files:
- victim_gui.py = Simulated Windows victim environment
- trojan.py = Controlled Trojan simulation
- controller_gui.py = C2 controller GUI
- controller.py  = Original command-line controller / backup

How to run:

1. Open Terminal 1:
   python controller_gui.py

2. Open Terminal 2:
   python victim_gui.py

3. Click "Photo Viewer" in the victim GUI.

4. Wait for the C2 controller to show:
   Victim Status: ONLINE

5. Wait for beacon messages.

6. Test:
   PING
   SYSTEM INFO
   LIST TEST
   CREATE TEST

7. CREATE TEST should create a harmless test file and display
   test_file.txt on the simulated victim desktop.

Wireshark:
Use the loopback capture interface and filter:

tcp.port == 5000

The project is intended for controlled educational use only.