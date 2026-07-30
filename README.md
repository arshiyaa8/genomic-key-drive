# Genomic KeyDrive 🧬🔐

**Authentication reimagined — using a DNA sequence file as your password.**

Genomic KeyDrive is a proof-of-concept project that blends **bioinformatics** and **cybersecurity**, exploring what it looks like to authenticate a device using a DNA sequence file stored on a USB pendrive instead of a traditional password. Insert the pendrive containing the correct genomic key file, and the system unlocks — remove it, and it locks again.

Built and presented by the **Airtronics Club**.

---

## ✨ How It Works

1. A DNA sequence file (the "genomic key") is stored on a USB pendrive.
2. When the pendrive is connected, `dna_reader.py` reads and validates the sequence against the expected key.
3. `ipc_server.py` handles communication between the reader, the lock screen, and the UI in real time.
4. If the sequence matches, `lock_screen.py` unlocks the system; if the drive is removed or the sequence doesn't match, the screen locks.
5. `ui.py` provides the front-end interface for setup and status feedback.
6. `create_shortcut.ps1` and `run.bat` set up a convenient shortcut so the app launches automatically.

---

## 📂 Project Structure

| File | Purpose |
|---|---|
| `dna_reader.py` | Reads and validates the DNA sequence file from the connected pendrive |
| `ipc_server.py` | Handles inter-process communication between components |
| `lock_screen.py` | Manages the lock/unlock behavior of the screen |
| `ui.py` | User interface for the application |
| `create_shortcut.ps1` | PowerShell script to create a desktop/startup shortcut |
| `run.bat` | Batch script to launch the application |

---

## 🚀 Getting Started

### Prerequisites
- Windows OS
- Python 3.x installed
- A USB pendrive containing your DNA sequence key file

### Setup
```bash
# Clone the repository
git clone https://github.com/arshiyaa8/genomic-key-drive.git
cd genomic-key-drive

# Run the setup shortcut (optional)
powershell -ExecutionPolicy Bypass -File create_shortcut.ps1

# Launch the application
run.bat
```

---

## ⚠️ Disclaimer

This is an **experimental / educational project** built for demonstration purposes (e.g. science exhibitions and club showcases). It is **not intended for production use** as a real-world security system. DNA-based authentication raises important questions around privacy, data protection, and biometric security that this project explores conceptually rather than solves.

---

## 👥 Credits

Developed by the **Airtronics Club**.
