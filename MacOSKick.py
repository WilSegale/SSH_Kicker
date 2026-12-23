
from DontEdit import *
import psutil
import os
import subprocess


def get_ssh_connections():
    ssh_info = []

    for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
        try:
            name = (proc.info['name'] or '').lower()

            if name not in ('sshd', 'ssh'):
                continue

            connections = proc.net_connections(kind='inet')

            for conn in connections:
                if conn.status == psutil.CONN_ESTABLISHED:
                    ssh_info.append({
                        'pid': proc.info['pid'],
                        'local_address': conn.laddr,
                        'remote_address': conn.raddr
                    })

        except (psutil.NoSuchProcess,
                psutil.AccessDenied,
                psutil.ZombieProcess):
            continue

    return ssh_info


def show_ssh_connections():
    ssh_sessions = get_ssh_connections()

    if not ssh_sessions:
        print(f"{RED}\nNo SSH connections found.{RESET}")
        return

    print("\nActive SSH connections:\n")

    for session in ssh_sessions:
        print(
            f"PID: {session['pid']}, "
            f"Local: {session['local_address']}, "
            f"Remote: {session['remote_address']}"
        )

    print(
        "\nOptions:\n"
        "y         - Terminate a selected process\n"
        "n         - Do not terminate\n"
        "help      - Show help\n"
        "nslookup  - Run nslookup\n"
        "who       - Show connected users"
    )

    choice = input("\n>>> ").strip().lower()

    if choice == "y" or choice in KICK:

        pid_input = input("Enter PID to terminate: ").strip()

        try:
            pid = int(pid_input)

            if pid not in [s['pid'] for s in ssh_sessions]:
                print(f"{RED}PID not found in SSH results.{RESET}")
                return

            confirm = input(
                f"Are you sure you want to terminate PID {pid}? (y/n): "
            ).strip().lower()

            if confirm == "y":
                process = psutil.Process(pid)

                # Only terminate a verified, selected process.
                process.terminate()

                print(
                    f"{GREEN}Process {pid} termination requested.{RESET}"
                )

            else:
                print("Termination cancelled.")

        except ValueError:
            print("Invalid PID.")

        except psutil.NoSuchProcess:
            print("Process no longer exists.")

        except psutil.AccessDenied:
            print("Permission denied.")

    elif choice == "n":
        print("SSH connections will not be terminated.")

    elif choice == "help":
        print(
            "\nOptions:\n"
            "y - Terminate selected process\n"
            "n - Keep connections\n"
            "nslookup - DNS lookup\n"
            "who - Show logged-in users"
        )

    elif choice == "nslookup":
        try:
            subprocess.run(["nslookup"])
        except KeyboardInterrupt:
            print("\nReturning to SSH monitor...")

    elif choice == "who":
        try:
            subprocess.run(["who"])
        except KeyboardInterrupt:
            print("\nReturning to SSH monitor...")

    else:
        print("Invalid input. No changes made.")


if __name__ == "__main__":

    try:
        if os.geteuid() == ROOT:
            show_ssh_connections()

        else:
            print(f"{RED}\nPLEASE USE ROOT PRIVILEGES{RESET}")

    except KeyboardInterrupt:
        print("\nExiting program...")
