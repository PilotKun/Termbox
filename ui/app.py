from textual.app import App
from ui.screens.home import HomeScreen

class MovieApp(App):
    CSS_PATH = "style.tcss"
    
    def on_mount(self):
        # Immediately push the Home Screen when the app starts
        self.push_screen(HomeScreen())

if __name__ == "__main__":
    app = MovieApp()
    app.run()