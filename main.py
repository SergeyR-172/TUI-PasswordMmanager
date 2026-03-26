from textual.app import App

from app.app_state import AppState
from app import VaultOpenRequest, VaultStorage
from app.screens import EnterVaultScreen, MainScreen


class VaultStorageApp(App):
    CSS_PATH = "app/styles/main.tcss"

    def __init__(self) -> None:
        super().__init__()
        self.app_state = AppState()
        self.storage = VaultStorage(self.app_state.load_last_vault_path())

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


if __name__ == "__main__":
    app = VaultStorageApp()
    app.run()
