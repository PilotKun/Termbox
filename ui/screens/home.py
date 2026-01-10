from textual.app import ComposeResult
from textual.screen import Screen
from textual.widgets import Header, Footer, Static, Input, ListItem, ListView, Label
from textual.containers import Container, Vertical, Horizontal

# Import API function
from api.tmdb import get_details, search_catalog

class HomeScreen(Screen):
    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        # Left Column - Search and Results
        with Container(id="sidebar"):
            yield Label("Search")
            yield Input(placeholder="Type movie name..", id="search-box")

            yield Label("Results")
            # List view will hold the search results
            yield ListView(id="results-list")

        # Right Column - Details Area
        with Container(id="main-content"):
            yield Static("Select a movie from the left to see details.", id="details-placeholder")
            yield Static(id="details-title")
            yield Static(id="details-meta")
            yield Static(id="details-overview")
        
        yield Footer()

    def on_input_submitted(self, event: Input.Submitted):
        query = event.value
        if not query:
            return
        
        # 1 Call API
        results = search_catalog(query)

        # 2 Get the listView widget
        list_view = self.query_one("#results-list", ListView)
        list_view.clear()

        # 3 Populate ListView
        if not results:
            list_view.append(ListItem(Label("No results found.")))
        else:
            for item in results:
                # We store the full item data in the widget for later use
                # The label shows: "Title (Year) [Type]"
                title = item['title']
                year = item['date'].split("-")[0] if item['date'] else "N/A"
                media_type = item['media_type'].upper()

                # Create a list item
                list_item = ListItem(Label(f"{title} ({year}) [{media_type}]"))

                # Attach the ID so we can look it up later
                list_item.tmdb_id = item['id']
                list_item.media_type = item['media_type']

                list_view.append(list_item)

        self.notify(f"Found {len(results)} items")

    def on_list_view_selected(self, event: ListView.Selected):
        # 1 Get data from the selected item
        item = event.item
        if not hasattr(item, 'tmdb_id'):
            return # Ignore clicks on no results found label
        
        # 2 Fetch full details from API
        details = get_details(item.tmdb_id, item.media_type)
        if not details:
            self.notify("Error fetching details.")
            return
        
        # 3 Update the right panel
        # Hide the place holder
        self.query_one("#details-placeholder").styles.display = "none"

        # Update title
        title = details.get('title') or details.get('name')
        self.query_one("#details-title").update(f"{title}")

        # Update meta (score, seasons, status)
        score = round(details.get('vote_average', 0), 1)
        status = details.get('status', 'Unknown')
        meta_text = f"Score: {score}/10 | Status: {status}"

        if item.media_type == 'tv':
            seasons = details.get('number_of_seasons', 0)
            meta_text += f" | Seasons: {seasons}"

        self.query_one("#details-meta").update(meta_text)

        # Update overview
        overview = details.get('overview', 'No overview available.')
        self.query_one('#details-overview').update(overview)

