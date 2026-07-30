"""
dna_reader.py
--------------
USB-side DNA reader for Genomic KeyDrive.

- Finds the first .fa/.fasta/.txt file in the USB folder
- Counts A/T/C/G bases
- Sends live progress to the lock screen
- Stops after 8 seconds OR once enough bases are verified
"""

import json
import os
import socket
import time

HOST = "127.0.0.1"
PORT = 51515

MIN_BASES = 7_000_000
CHUNK_SIZE = 4 * 1024 * 1024      # 4 MB
SEND_INTERVAL = 0.1
TIME_LIMIT = 8                    # seconds

VALID_BASES = set(b"ACGTacgt")

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))


def find_dna_file(folder):
    for name in sorted(os.listdir(folder)):
        if name.lower().endswith((".fa", ".fasta", ".txt")):
            return os.path.join(folder, name)
    return None


def send(sock, obj):
    sock.sendall((json.dumps(obj) + "\n").encode())


def connect(retry_seconds=10):
    deadline = time.time() + retry_seconds
    first = True

    while True:
        try:
            return socket.create_connection((HOST, PORT), timeout=2)

        except (ConnectionRefusedError, OSError):

            remain = int(deadline - time.time())

            if remain <= 0:
                return None

            if first:
                print("Waiting for lock screen...")
                first = False

            print(
                f"\rRetrying... {remain}s ",
                end="",
                flush=True,
            )

            time.sleep(1)


def main():

    print("Genomic KeyDrive — Reading DNA...")

    sock = connect()

    if sock is None:
        print("\nLock screen is not running.")
        print("Open the Gmail shortcut first.")
        return

    dna_file = find_dna_file(SCRIPT_DIR)

    if dna_file is None:
        send(
            sock,
            {
                "type": "result",
                "success": False,
                "message": "No DNA file found."
            }
        )

        print("No DNA file found.")
        sock.close()
        return

    print(f"Reading: {os.path.basename(dna_file)}")

    count = 0
    last_sent = 0
    start = time.time()

    try:

        with open(dna_file, "rb") as f:

            while True:

                elapsed = time.time() - start

                if elapsed >= TIME_LIMIT:
                    print("\nTime limit reached.")
                    break

                chunk = f.read(CHUNK_SIZE)

                if not chunk:
                    print("\nEnd of DNA file.")
                    break

                count += sum(1 for b in chunk if b in VALID_BASES)

                now = time.time()

                if now - last_sent >= SEND_INTERVAL:

                    tape = bytes(
                        b for b in chunk if b in VALID_BASES
                    )[-50:].decode(
                        "ascii",
                        errors="ignore"
                    ).upper()

                    send(
                        sock,
                        {
                            "type": "progress",
                            "count": count,
                            "tape": tape,
                            "elapsed": round(elapsed, 1),
                            "time_limit": TIME_LIMIT
                        }
                    )

                    print(
                        f"\rTime: {elapsed:4.1f}/8.0 s   Bases: {count:,}",
                        end="",
                        flush=True,
                    )

                    last_sent = now

                if count >= MIN_BASES:
                    print("\nRequired DNA verified.")
                    break

    except Exception as e:

        send(
            sock,
            {
                "type": "result",
                "success": False,
                "message": str(e)
            }
        )

        print(e)
        sock.close()
        return

    print()

    if count >= MIN_BASES:

        send(
            sock,
            {
                "type": "result",
                "success": True,
                "message": f"{count:,} bases verified."
            }
        )

        print("====================================")
        print(" DNA VERIFIED")
        print(f" Total Bases : {count:,}")
        print("====================================")

    else:

        send(
            sock,
            {
                "type": "result",
                "success": False,
                "message": f"Only {count:,} bases found."
            }
        )

        print("====================================")
        print(" VERIFICATION FAILED")
        print(f" Bases Found : {count:,}")
        print(" Need        : 7,000,000")
        print("====================================")

    sock.close()


if __name__ == "__main__":
    main()