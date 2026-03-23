from textual.app import App
from app.screens import EnterVaultScreen, MainScreen

class VaultStorageApp(App):
    CSS_PATH = "app/styles/body.tcss"

    def on_mount(self):
        self.push_screen(EnterVaultScreen("Open vault"), self.handle_vault_submit)

    def handle_vault_submit(self, password: str | None) -> None:
        if password is None:
            self.exit()
            return

        self.push_screen(MainScreen())
        self.notify(f"Entered password: {password}", title="Vault opened")


if __name__ == "__main__":
    app = VaultStorageApp()
    app.run()
