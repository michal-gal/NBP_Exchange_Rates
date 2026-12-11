from __future__ import annotations

from src.menu_command import MenuCommand


class ConsoleMenu:
    def __init__(self) -> None:
        self._commands: dict[str, MenuCommand] = {}
        self._running = False

    def register(self, key: str, command: MenuCommand) -> None:
        self._commands[key] = command

    def stop(self) -> None:
        self._running = False

    def run(self) -> None:
        self._running = True
        while self._running:
            print("\n" + "-" * 40)
            print("MAIN MENU")
            print("-" * 40)
            for key, cmd in self._commands.items():
                print(f"  [{key}] {cmd.label}")
            print("-" * 40)
            command = self._commands.get(input("Select an option: ").strip())
            if command is None:
                print("Invalid selection. Choose one of the listed options.")
            else:
                print()
                command.execute()
