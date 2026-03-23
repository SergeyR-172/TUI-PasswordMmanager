from textual.containers import HorizontalGroup, Container
from textual.widgets import Input, DataTable, Header, Footer
from textual.widget import Widget

from textual.screen import Screen
from typing import Iterable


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
        yield Input(placeholder="Enter value here...")

class TableContainer(Container):
    def compose(self) -> Iterable[Widget]:
        yield Table()

class Body(HorizontalGroup):
    def compose(self) -> Iterable[Widget]:
        yield SearchContainer()
        yield TableContainer()



class MainScreen(Screen):
    def compose(self) -> Iterable[Widget]:
        yield Header()
        yield Body()
        yield Footer()
