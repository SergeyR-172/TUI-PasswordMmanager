from typing import Iterable

from textual import on
from textual.screen import ModalScreen
from textual.containers import Container, Horizontal
from textual.widgets import Input, Button, Label
from textual.widget import Widget

from app.vault_storage import VaultOpenRequest


class EnterVaultScreen(ModalScreen[VaultOpenRequest | None]):
    def __init__(self, title: str, error_message: str | None = None):
        super().__init__()
        self.dialog_title = title
        self.error_message = error_message

    def compose(self) -> Iterable[Widget]:
        with Container(id="dialog"):
            yield Label(self.dialog_title, id="title")
            if self.error_message:
                yield Label(self.error_message, id="error")
            yield(Input(password=True, placeholder="Master password", id="password"))

            with Horizontal(id="buttons"):
                yield Button("OK", variant="primary", id="ok")
                yield Button("Cancel", id="cancel")

    @on(Button.Pressed, "#ok")
    def submit(self) -> None:
        value = self.query_one("#password", Input).value
        self.dismiss(VaultOpenRequest(password=value))

    @on(Button.Pressed, "#cancel")
    def cancel(self) -> None:
        self.dismiss(None)
