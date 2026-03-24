from textual.containers import HorizontalGroup, Container
from textual.widgets import Input, DataTable, Header, Footer
from textual.widget import Widget
from textual import on

from textual.screen import Screen
from typing import Iterable

from app.vault_storage import VaultStorage


class Table(DataTable):
    def on_mount(self):
        self.cursor_type = "row"

        self.add_columns(*("service", "username", "test"))
        self.add_row("GitHub", "sergey", "example-password")
        self.add_row("Google", "sergey@gmail.com", "example-password")
        self.add_row("Steam", "sergey_player", "example-password")

class SearchContainer(Container):
    DEFAULT_ID = "search-container"

    def compose(self) -> Iterable[Widget]:
        yield Input(placeholder="Enter value here...", id="search")

class TableContainer(Container):
    def compose(self) -> Iterable[Widget]:
        yield Table(id="table")

class Body(HorizontalGroup):
    def __init__(self, storage: VaultStorage) -> None:
        super().__init__()
        self.storage = storage

    def compose(self) -> Iterable[Widget]:
        yield SearchContainer()
        yield TableContainer()

    @on(Input.Changed, "#search")
    def on_search_change(self) -> None:
        self._refresh_table()


    def _refresh_table(self) -> None:
        table = self.query_one("#table", DataTable)
        query = self.query_one("#search", Input).value.strip().lower()
        




class MainScreen(Screen):
    def __init__(self, storage: VaultStorage) -> None:
        super().__init__()
        self.storage = storage

    def compose(self) -> Iterable[Widget]:
        yield Header()
        yield Body(self.storage)
        yield Footer()
