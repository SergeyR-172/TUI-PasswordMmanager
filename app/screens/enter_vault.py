from pathlib import Path
from typing import Iterable

from textual import on
from textual.binding import Binding
from textual.containers import Container, Horizontal, Vertical
from textual.screen import ModalScreen
from textual.widget import Widget
from textual.widgets import Button, DirectoryTree, Input, Label

from app.vault_storage import VaultOpenRequest


class EnterVaultScreen(ModalScreen[VaultOpenRequest | None]):
    BINDINGS = [
        Binding("backspace", "tree_up", "tree up", show=False),
    ]

    def __init__(self, title: str, vault_path, error_message: str | None = None):
        super().__init__()
        self.dialog_title = title
        self.vault_path = Path(vault_path)
        self.error_message = error_message

    def compose(self) -> Iterable[Widget]:
        submit_label = "Create" if self.dialog_title == "Create vault" else "Open"

        with Container(id="dialog"):
            yield Label(self.dialog_title, id="title")
            if self.error_message:
                yield Label(self.error_message, id="error")
            yield Label(f"Vault: {self.vault_path}", id="vault-path")
            yield Input(password=True, placeholder="Master password", id="password")
            yield Button("Change / import vault", id="toggle-tree")

            with Vertical(id="tree-container", classes="hidden"):
                yield Label(
                    "• Enter on file — choose file \n• Enter on directory — use as creation folder \n• Backspace — go to parent directory",
                    id="tree-hint",
                )
                yield DirectoryTree(str(self.vault_path.parent), id="vault-tree")

            with Horizontal(id="buttons"):
                yield Button(submit_label, variant="primary", id="ok")
                yield Button("Cancel", id="cancel")

    @on(Button.Pressed, "#ok")
    def submit(self) -> None:
        value = self.query_one("#password", Input).value
        self.dismiss(VaultOpenRequest(password=value, vault_path=self.vault_path))

    @on(Button.Pressed, "#toggle-tree")
    def toggle_tree(self) -> None:
        tree_container = self.query_one("#tree-container")
        is_hidden = tree_container.has_class("hidden")
        tree_container.set_class(not is_hidden, "hidden")

        if is_hidden:
            self.query_one("#vault-tree", DirectoryTree).focus()
            return

        self.query_one("#password", Input).focus()

    @on(DirectoryTree.FileSelected, "#vault-tree")
    def select_vault_file(self, event: DirectoryTree.FileSelected) -> None:
        self.vault_path = Path(event.path)
        self.query_one("#vault-path", Label).update(f"Vault: {self.vault_path}")
        self.query_one("#tree-container").add_class("hidden")
        self.query_one("#password", Input).focus()

    def action_tree_up(self) -> None:
        tree = self.query_one("#vault-tree", DirectoryTree)
        if tree.parent is None or self.query_one("#tree-container").has_class("hidden"):
            return

        current_path = Path(tree.path)
        parent_path = current_path.parent
        if parent_path == current_path:
            return

        tree.path = str(parent_path)
        tree.reload()
        tree.focus()

    @on(DirectoryTree.DirectorySelected, "#vault-tree")
    def select_vault_directory(self, event: DirectoryTree.DirectorySelected) -> None:
        self.vault_path = Path(event.path) / self.vault_path.name
        self.query_one("#vault-path", Label).update(f"Vault: {self.vault_path}")

    @on(Input.Submitted, "#password")
    def submit_on_enter(self) -> None:
        self.submit()

    @on(Button.Pressed, "#cancel")
    def cancel(self) -> None:
        self.dismiss(None)
