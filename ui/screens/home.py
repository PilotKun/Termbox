from textual.screen import Screen
from textual.app import ComposeResult
from textual.widgets import Static, Input, Button
from textual.containers import Vertical, VerticalScroll
from ui.widgets import ResultWidget, DetailsView, ListView

# Use an 'r' before the string so backslashes don't break the formatting!
HOME_ASCII = r"""
  _______                  ____            
 |__   __|                |  _ \           
    | | ___ _ __ _ __ ___ | |_) | _____  __
    | |/ _ \ '__| '_ ` _ \|  _ < / _ \ \/ /
    | |  __/ |  | | | | | | |_) | (_) >  < 
    |_|\___|_|  |_| |_| |_|____/ \___/_/\_\
"""

class HomeScreen(Screen):
    def __init__(self, tmdb_client):
        super().__init__()
        self.tmdb_client = tmdb_client

    def compose(self) -> ComposeResult:
        with Vertical(id="sidebar"):
            yield Input(placeholder="Search Movies/TV Shows...", id="widget-1")
            # changed to buttons so they are natively focusable via <tab>
            yield Static("Menu Options", id="nav-list", classes="siderbar-btn")
            yield Static("User Stats", id="nav-stats", classes="siderbar-btn")
            yield Static("Settings", id="nav-settings", classes="siderbar-btn")

        with Vertical(id="main-content"):
            yield Static("Home / Search Results", id="widget-8")
            with VerticalScroll(id="results-container"):
                yield Static(HOME_ASCII, id="home-ascii")

    async def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "nav-list":
            content_area = self.query_one("#main-content")
            # Remove whatever currently is in the main container
            if content_area.children:
                await content_area.children[-1].remove()
            # Mount the new 6-tab list page
            await content_area.mount(ListView())
            event.stop

    async def on_input_submitted(self, event: Input.Submitted):
        query = event.value.strip()
        if not query:
            return
            
        content_area = self.query_one("#main-content")
        # Ensure we are in result view
        if content_area.query("DetailsView"):
             content_area.children[-1].remove()
             await content_area.mount(VerticalScroll(id="results-container"))

        results_cont = self.query_one("#results-container")
        
        # Clear previous results
        for child in results_cont.children:
            await child.remove()
        
        # Show loading message
        loading = Static("Searching TMDB...", classes="placeholder")
        await results_cont.mount(loading)
        
        try:
            search_data = await self.tmdb_client.search_multi(query)
            await loading.remove()
            
            if search_data and search_data.get("results"):
                # Filter out person results and limit to 18
                results = [r for r in search_data["results"] if r.get("media_type") != "person"][:18]
                
                if results:
                    for item in results:
                        await results_cont.mount(ResultWidget(item))
                else:
                    await results_cont.mount(Static("No movies or TV shows found.", classes="placeholder"))
            else:
                await results_cont.mount(Static("No results found. Try a different search.", classes="placeholder"))
                
        except Exception as e:
            await loading.remove()
            await results_cont.mount(Static(f"Error: {str(e)}", classes="placeholder"))

    def show_details(self, item: dict):
        content_area = self.query_one("#main-content")
        content_area.children[-1].remove()
        content_area.mount(DetailsView(item, self.tmdb_client))