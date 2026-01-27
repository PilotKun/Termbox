from textual.app import App
from ui.screens.home import HomeScreen

class TMDBBrowserApp(App):
    CSS_PATH = "style.tcss"

    def __init__(self, tmdb_client):
        super().__init__()
        self.tmdb_client = tmdb_client

    def on_mount(self):
        self.push_screen(HomeScreen(self.tmdb_client))

    # Helper to allow widgets to call back to the app/screen
    def action_show_details(self, item: dict):
        # This is a bit of a hack to get the active screen
        if isinstance(self.screen, HomeScreen):
            self.screen.show_details(item)
            
    # Bridge for ResultWidget calling self.app.call_from_child("show_details", ...)
    def call_from_child(self, method_name, *args):
        if hasattr(self.screen, method_name):
            getattr(self.screen, method_name)(*args)