from textual.app import App, ComposeResult
from textual.widgets import Header, Footer, Static

class MovieApp(App):
    CSS_PATH = "style.tcss" # Link the CSS file here

    BINDINGS = [
        ("q", "quit", "Quit"),
        ("d", "toggle_dark", "DARK mode"),
    ]

def compose(self) -> ComposeResult:
    yield Header()
    yield Static("Welcome to the Movie App! (Skeleton Mode)")
    yield Footer()