from agent.orchestrator import handle_command


def main() -> None:
    print("İHA Pilot Asistanı — çıkmak için 'q' yaz\n")
    while True:
        command = input("Komut> ").strip()
        if command.lower() in ("q", "quit", "exit"):
            break
        if not command:
            continue
        print(handle_command(command))


if __name__ == "__main__":
    main()