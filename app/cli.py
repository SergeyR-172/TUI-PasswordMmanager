import argparse
import getpass
import shutil
import subprocess
import sys
from pathlib import Path

from textual.app import App

from app import VaultOpenRequest, VaultStorage
from app.app_state import AppState
from app.screens import EnterVaultScreen, MainScreen
from app.settings import settings
from app.vault_storage import VaultEntry


class VaultStorageApp(App):
    CSS_PATH = "styles/main.tcss"

    def __init__(self) -> None:
        super().__init__()
        self.app_state = AppState()
        self.storage = VaultStorage(_resolve_vault_path(self.app_state.load_last_vault_path()))

    def on_mount(self) -> None:
        self.push_screen(
            EnterVaultScreen(self._get_dialog_title(), self.storage.vault_path),
            self.handle_vault_submit,
        )

    def handle_vault_submit(self, request: VaultOpenRequest | None) -> None:
        if request is None:
            self.exit()
            return

        vault_exists = request.vault_path.exists()

        try:
            self.storage = VaultStorage.open(request)
        except ValueError as error:
            self.push_screen(
                EnterVaultScreen(
                    self._get_dialog_title(request.vault_path),
                    request.vault_path,
                    error_message=str(error),
                ),
                self.handle_vault_submit,
            )
            return

        self.push_screen(MainScreen(self.storage))
        self.app_state.save_last_vault_path(request.vault_path)
        self.notify(
            "Vault created" if not vault_exists else "Vault opened",
            title=str(request.vault_path),
        )

    def _get_dialog_title(self, vault_path=None) -> str:
        path = vault_path or self.storage.vault_path
        return "Create vault" if not path.exists() else "Open vault"


def _copy_to_clipboard(value: str) -> None:
    if sys.platform.startswith("win"):
        subprocess.run("clip", input=value, text=True, check=True, shell=True)
        return

    if sys.platform == "darwin":
        subprocess.run(["pbcopy"], input=value, text=True, check=True)
        return

    if shutil.which("xclip"):
        subprocess.run(["xclip", "-selection", "clipboard"], input=value, text=True, check=True)
        return

    if shutil.which("xsel"):
        subprocess.run(["xsel", "--clipboard", "--input"], input=value, text=True, check=True)
        return

    raise RuntimeError("Clipboard utility is not available on this system")


def _resolve_vault_path(vault_path: Path) -> Path:
    if vault_path.exists() and vault_path.is_dir():
        return vault_path / "vault.bin"

    if (
        vault_path.name == "vault.bin"
        and vault_path.parent.name == "vault"
        and vault_path.parent.exists()
        and vault_path.parent.is_file()
    ):
        return vault_path.parent

    return vault_path


def _open_storage(password: str, vault_path: Path) -> VaultStorage:
    return VaultStorage.open(VaultOpenRequest(password=password, vault_path=_resolve_vault_path(vault_path)))


def _find_entry(storage: VaultStorage, name: str) -> VaultEntry:
    normalized_name = name.strip().lower()
    for entry in storage.entries:
        if entry.name.lower() == normalized_name:
            return entry
    raise ValueError(f"Entry '{name}' not found")


def _cli_list(storage: VaultStorage) -> int:
    if not storage.entries:
        print("Vault is empty")
        return 0

    print("Index\tService\tUsername")
    for index, entry in enumerate(storage.entries, start=1):
        print(f"{index}\t{entry.name}\t{entry.username}")
    return 0


def _cli_add(storage: VaultStorage, args: argparse.Namespace) -> int:
    entry = VaultEntry(
        name=args.name.strip(),
        username=args.username.strip(),
        secret=args.secret,
        notes=args.notes,
    )
    storage.add_entry(entry)
    print(f"Entry '{entry.name}' added")
    return 0


def _cli_copy_login(storage: VaultStorage, args: argparse.Namespace) -> int:
    entry = _find_entry(storage, args.name)
    _copy_to_clipboard(entry.username)
    print(f"Login copied for '{entry.name}'")
    return 0


def _cli_copy_password(storage: VaultStorage, args: argparse.Namespace) -> int:
    entry = _find_entry(storage, args.name)
    _copy_to_clipboard(entry.secret)
    print(f"Password copied for '{entry.name}'")
    return 0


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="pwdmng", description="TUI password manager with CLI commands")
    parser.add_argument("--vault", type=Path, default=_resolve_vault_path(settings.vault_path), help="Path to vault file")

    subparsers = parser.add_subparsers(dest="command")

    subparsers.add_parser("list", help="List all entries")

    add_parser = subparsers.add_parser("add", help="Add a new entry")
    add_parser.add_argument("--name", required=True, help="Service name")
    add_parser.add_argument("--username", default="", help="Login or username")
    add_parser.add_argument("--secret", required=True, help="Password/secret")
    add_parser.add_argument("--notes", default="", help="Additional notes")

    copy_login_parser = subparsers.add_parser("copy-login", help="Copy login to clipboard")
    copy_login_parser.add_argument("--name", required=True, help="Service name")

    copy_password_parser = subparsers.add_parser("copy-password", help="Copy password to clipboard")
    copy_password_parser.add_argument("--name", required=True, help="Service name")

    return parser


def _run_cli(args: argparse.Namespace) -> int:
    password = getpass.getpass("Master password: ")
    if not password.strip():
        print("Master password cannot be empty", file=sys.stderr)
        return 2

    storage = _open_storage(password=password, vault_path=args.vault)

    if args.command == "list":
        return _cli_list(storage)
    if args.command == "add":
        return _cli_add(storage, args)
    if args.command == "copy-login":
        return _cli_copy_login(storage, args)
    if args.command == "copy-password":
        return _cli_copy_password(storage, args)

    print("Unknown command", file=sys.stderr)
    return 2


def run() -> int:
    parser = _build_parser()
    args = parser.parse_args()

    if args.command is None:
        app = VaultStorageApp()
        app.run()
        return 0

    try:
        return _run_cli(args)
    except Exception as error:
        print(str(error), file=sys.stderr)
        return 1
