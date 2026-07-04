from agent.orchestrator import handle_command


def main() -> None:
    print("İHA Pilot Asistanı — çıkmak için 'q' yaz\n")
    while True:
        command = input("Komut> ").strip()
        if command.lower() in ("q", "quit", "exit"):
            break
        if not command:
            continue
        try:
            print(handle_command(command))
        except Exception as e:
            print(f"[hata] Komut işlenemedi: {e}")
            print("Lütfen tekrar deneyin.")


if __name__ == "__main__":
    main()