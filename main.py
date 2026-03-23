from typing import Type

from textual.app import App
from textual.driver import Driver
from app.screens import EnterVaultScreen, MainScreen

from app import VaultStorage, VaultOpenRequest

class VaultStorageApp(App):
    CSS_PATH = "app/styles/body.tcss"

    def __init__(self):
        super().__init__()
        self.storage = VaultStorage()

    def on_mount(self):
        self.push_screen(EnterVaultScreen("Open vault"), self.handle_vault_submit)

    def handle_vault_submit(self, request: VaultOpenRequest | None) -> None:
        if request is None:
            self.exit()
            return

        try:
            self.storage = VaultStorage.open(request)
        except ValueError as error:
            self.push_screen(
                EnterVaultScreen("Open vault", error_message=str(error)),
                self.handle_vault_submit,
            )
            return

        self.push_screen(MainScreen(self.storage))
        self.notify("Vault opened", title=str(request.vault_path))


if __name__ == "__main__":
    app = VaultStorageApp()
    app.run()
