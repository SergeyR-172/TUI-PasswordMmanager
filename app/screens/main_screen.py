from typing import Iterable

from textual import on
from textual.binding import Binding
from textual.containers import Container, HorizontalGroup, Vertical
from textual.screen import Screen
from textual.widget import Widget
from textual.widgets import DataTable, Footer, Header, Input

from app.screens.add_entry import AddEntryScreen
from app.vault_storage import VaultEntry, VaultStorage


class Table(DataTable):
    BINDINGS = [
        Binding("tab", "screen.focus_search", "search", show=True),
        Binding("slash", "screen.focus_search", "search", key_display="/", show=True),
    ]

    def on_mount(self) -> None:
        self.cursor_type = "row"
        self.add_columns("service", "username", "notes")


class SearchInput(Input):
    BINDINGS = [
        Binding("tab", "screen.focus_table", "table", show=True),
    ]


class SearchContainer(Container):
    DEFAULT_ID = "search-container"

    def compose(self) -> Iterable[Widget]:
        with Vertical():
            yield SearchInput(placeholder="Search by service, username or notes", id="search")


class TableContainer(Container):
    def compose(self) -> Iterable[Widget]:
        yield Table(id="table")


class Body(HorizontalGroup):
    def __init__(self, storage: VaultStorage) -> None:
        super().__init__()
        self.storage = storage
        self.visible_entry_indexes: list[int] = []

    def compose(self) -> Iterable[Widget]:
        yield SearchContainer()
        yield TableContainer()

    def on_mount(self) -> None:
        self.refresh_entries()

    @on(Input.Changed, "#search")
    def on_search_change(self) -> None:
        self.refresh_entries()

    def refresh_entries(self) -> None:
        table = self.query_one("#table", DataTable)
        query = self.query_one("#search", Input).value.strip().lower()
        matched_entries = self._filter_entries(query)

        table.clear(columns=False)
        self.visible_entry_indexes = [index for index, _ in matched_entries]

        if not matched_entries:
            if query:
                table.add_row("No matches found", "", "")
            else:
                table.add_row("Vault is empty", "", "")
            return

        for _, entry in matched_entries:
            table.add_row(entry.name, entry.username, entry.notes)

    def get_selected_entry_index(self) -> int | None:
        if not self.visible_entry_indexes:
            return None

        table = self.query_one("#table", DataTable)
        row_index = table.cursor_row
        if row_index < 0 or row_index >= len(self.visible_entry_indexes):
            return None

        return self.visible_entry_indexes[row_index]

    def _filter_entries(self, query: str) -> list[tuple[int, VaultEntry]]:
        indexed_entries = list(enumerate(self.storage.entries))
        if not query:
            return indexed_entries

        return [
            (index, entry)
            for index, entry in indexed_entries
            if query in entry.name.lower()
            or query in entry.username.lower()
            or query in entry.notes.lower()
        ]


class MainScreen(Screen):
    BINDINGS = [
        Binding("a", "add_entry", "add", show=True),
        Binding("e", "edit_entry", "edit", show=True),
        Binding("d", "delete_entry", "delete", show=True),
        Binding("c", "copy_password", "copy password", show=True),
        Binding("v", "copy_username", "copy login", show=True),
    ]

    def __init__(self, storage: VaultStorage) -> None:
        super().__init__()
        self.storage = storage
        self._editing_entry_index: int | None = None

    def compose(self) -> Iterable[Widget]:
        yield Header()
        yield Body(self.storage)
        yield Footer()

    def action_add_entry(self) -> None:
        self._editing_entry_index = None
        self.app.push_screen(AddEntryScreen(), self._handle_entry_submit)

    def action_edit_entry(self) -> None:
        index = self._get_selected_entry_index()
        if index is None:
            self.notify("Select an entry to edit", severity="warning")
            return

        self._editing_entry_index = index
        self.app.push_screen(
            AddEntryScreen(title="Edit entry", submit_label="Update", entry=self.storage.entries[index]),
            self._handle_entry_submit,
        )

    def action_delete_entry(self) -> None:
        index = self._get_selected_entry_index()
        if index is None:
            self.notify("Select an entry to delete", severity="warning")
            return

        deleted_name = self.storage.entries[index].name
        self.storage.delete_entry(index)
        self.query_one(Body).refresh_entries()
        self.notify(f"Entry '{deleted_name}' deleted")

    def action_copy_username(self) -> None:
        index = self._get_selected_entry_index()
        if index is None:
            self.notify("Select an entry to copy username", severity="warning")
            return

        self.app.copy_to_clipboard(self.storage.entries[index].username)
        self.notify("Username copied")

    def action_copy_password(self) -> None:
        index = self._get_selected_entry_index()
        if index is None:
            self.notify("Select an entry to copy password", severity="warning")
            return

        self.app.copy_to_clipboard(self.storage.entries[index].secret)
        self.notify("Password copied")

    def action_focus_search(self) -> None:
        self.query_one("#search", Input).focus()

    def action_focus_table(self) -> None:
        self.query_one("#table", Table).focus()

    def _handle_entry_submit(self, entry: VaultEntry | None) -> None:
        if entry is None:
            self._editing_entry_index = None
            return

        if self._editing_entry_index is None:
            self.storage.add_entry(entry)
            message = f"Entry '{entry.name}' saved"
        else:
            self.storage.update_entry(self._editing_entry_index, entry)
            message = f"Entry '{entry.name}' updated"

        self._editing_entry_index = None
        self.query_one(Body).refresh_entries()
        self.notify(message)

    def _get_selected_entry_index(self) -> int | None:
        return self.query_one(Body).get_selected_entry_index()
