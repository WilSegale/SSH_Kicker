
from DontEdit import *
import psutil
import os
import subprocess


def get_ssh_connections():
    ssh_info = []

    for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
        try:
            name = (proc.info['name'] or '').lower()

            if name != 'sshd':
                continue

            connections = proc.net_connections(kind='inet')

            for conn in connections:
                if conn.status == psutil.CONN_ESTABLISHED:
                    ssh_info.append({
                        'pid': proc.info['pid'],
                        'local_address': conn.laddr,
                        'remote_address': conn.raddr
                    })

        except (
            psutil.NoSuchProcess,
            psutil.AccessDenied,
            psutil.ZombieProcess
        ):
            continue

    return ssh_info


try:
    if os.geteuid() == ROOT:

        if __name__ == "__main__":

            ssh_sessions = get_ssh_connections()

            if ssh_sessions:

                print("\nActive SSH sessions:\n")

                for session in ssh_sessions:
                    print(
                        f"PID: {session['pid']}, "
                        f"Local: {session['local_address']}, "
                        f"Remote: {session['remote_address']}"
                    )

                print(
                    "\nDo you want to terminate an SSH process?"
                    " (y/kick/n/help/nslookup/who)"
                )

                choice = input(">>> ").strip().lower()

                if choice == "y" or choice in KICK:

                    pid_input = input("Enter SSH PID: ").strip()

                    try:
                        pid = int(pid_input)

                        matching = [
                            session for session in ssh_sessions
                            if session['pid'] == pid
                        ]

                        if not matching:
                            print(f"{RED}SSH PID not found.{RESET}")

                        else:
                            confirm = input(
                                f"Terminate PID {pid}? (y/n): "
                            ).strip().lower()

                            if confirm == "y":
                                process = psutil.Process(pid)

                                # Verify that the process is still sshd.
                                if process.name() != "sshd":
                                    print("Selected process is not sshd.")
                                else:
                                    process.terminate()

                                    print(
                                        f"{GREEN}Termination requested "
                                        f"for PID {pid}.{RESET}"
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
                    print("SSH sessions will not be terminated.")

                elif choice == "help":
                    print(
                        "\nOptions:\n"
                        "y/kick - Terminate selected process\n"
                        "n - Do not terminate\n"
                        "nslookup - Run nslookup\n"
                        "who - Show connected users"
                    )

                elif choice == "nslookup":
                    try:
                        subprocess.run(["nslookup"])
                    except KeyboardInterrupt:
                        print("\nReturning...")

                elif choice == "who":
                    try:
                        subprocess.run(["who"])
                    except KeyboardInterrupt:
                        print("\nReturning...")

                else:
                    print("Invalid input. No changes made.")

            else:
                print(f"{RED}\nNo SSH sessions found.{RESET}")

    else:
        print(f"{RED}\nPLEASE USE ROOT PRIVILEGES{RESET}")

except KeyboardInterrupt:
    print("\nExiting program...")
