from typing import Iterable

from textual import on
from textual.containers import Container, Horizontal
from textual.screen import ModalScreen
from textual.widget import Widget
from textual.widgets import Button, Input, Label, TextArea

from app.vault_storage import VaultEntry


class AddEntryScreen(ModalScreen[VaultEntry | None]):
    def __init__(
        self,
        title: str = "Add entry",
        submit_label: str = "Save",
        entry: VaultEntry | None = None,
        error_message: str | None = None,
    ) -> None:
        super().__init__()
        self.dialog_title = title
        self.submit_label = submit_label
        self.entry = entry or VaultEntry(name="", username="", secret="", notes="")
        self.error_message = error_message

    def compose(self) -> Iterable[Widget]:
        with Container(id="dialog"):
            yield Label(self.dialog_title, id="title")
            yield Label(self.error_message or "", id="error")
            yield Input(value=self.entry.name, placeholder="Service", id="name")
            yield Input(value=self.entry.username, placeholder="Username", id="username")
            yield Input(value=self.entry.secret, password=True, placeholder="Secret", id="secret")
            yield Label("Notes", classes="field-label")
            yield TextArea(self.entry.notes, id="notes")

            with Horizontal(id="buttons"):
                yield Button(self.submit_label, variant="primary", id="save")
                yield Button("Cancel", id="cancel")

    @on(Button.Pressed, "#save")
    def save(self) -> None:
        name = self.query_one("#name", Input).value.strip()
        username = self.query_one("#username", Input).value.strip()
        secret = self.query_one("#secret", Input).value.strip()
        notes = self.query_one("#notes", TextArea).text.strip()
        error = self.query_one("#error", Label)

        if not name:
            error.update("Service is required")
            return

        if not secret:
            error.update("Secret is required")
            return

        self.dismiss(
            VaultEntry(
                name=name,
                username=username,
                secret=secret,
                notes=notes,
            )
        )

    @on(Input.Submitted, "#name")
    @on(Input.Submitted, "#username")
    @on(Input.Submitted, "#secret")
    def submit_on_enter(self) -> None:
        self.save()

    @on(Button.Pressed, "#cancel")
    def cancel(self) -> None:
        self.dismiss(None)
