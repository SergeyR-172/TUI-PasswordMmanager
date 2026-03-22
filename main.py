from textual.app import App, ComposeResult
from textual.widgets import Header, Footer
from app import Body

class VaultStorageApp(App):
    CSS_PATH = "app/styles/body.tcss"
    
    def compose(self) -> ComposeResult:
        yield Header()
        yield Body()
        yield Footer()

if __name__ == "__main__":
    app = VaultStorageApp()  
    app.run()
