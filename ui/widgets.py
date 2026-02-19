from textual.app import ComposeResult
from textual.widgets import Static, Button, Select, Digits
from textual.containers import Vertical, VerticalScroll, Horizontal, Container
from textual_image.widget import Image
from PIL import Image as PILImage
from io import BytesIO
from pathlib import Path
from typing import Optional
from ui.screens.modals import AddToListModal

# --- CUSTOM WIDGET: Counter Button ---
class CounterBtn(Button):
    # Fix 1: Use Optional[int] so Pylance knows None is acceptable
    def __init__(self, label_prefix: str, max_val: Optional[int] = None, id: Optional[str] = None, classes: str = ""):
        super().__init__(label=f"{label_prefix}: 0", id=id, classes=classes)
        self.count = 0
        self.prefix = label_prefix
        # Actually assign the max_val to the instance
        self.max_val = max_val

    def on_click(self) -> None:
        if self.max_val is not None and self.count >= self.max_val:
            return # Stop incrementing when max is reached
        
        self.count += 1
        self.label = f"{self.prefix}: {self.count}"


# --- Search Result Widget ---
class ResultWidget(Static):
    def __init__(self, item: dict):
        super().__init__()
        self.item = item
        self.media_type = item.get("media_type", "movie")
        
        # Handle different types of results
        if self.media_type == "movie":
            self.title = item.get("title", "Unknown")
            self.year = item.get("release_date", "N/A")[:4] if item.get("release_date") else "N/A"
        elif self.media_type == "tv":
            self.title = item.get("name", "Unknown")
            self.year = item.get("first_air_date", "N/A")[:4] if item.get("first_air_date") else "N/A"
        else:  # person
            self.title = item.get("name", "Unknown")
            self.year = "Person"
            
        self.item_id = item.get("id")

    def compose(self) -> ComposeResult:
        media_label = f"[{self.media_type.upper()}]" if self.media_type != "movie" else ""
        yield Static(f"{media_label} {self.title}", classes="result-title")
        yield Static(f"Year: {self.year}", classes="result-year")

    def on_click(self) -> None:
        if self.media_type != "person":
            # Silence Pylance error for custom app method
            self.app.call_from_child("show_details", self.item) # type: ignore


# --- Details View ---
class DetailsView(Container):
    def __init__(self, item_data: dict, tmdb_client):
        super().__init__()
        self.item_data = item_data
        self.tmdb_client = tmdb_client
        self.details = None
        self.media_type = item_data.get("media_type", "movie")

    def compose(self) -> ComposeResult:
        with Horizontal(id="details-top"):
            # Poster Image
            yield Image(id="dt-poster")

            # Score Box
            with Vertical(id="dt-score-box"):
                yield Static("SCORE", classes="score-label")
                rating = self.item_data.get("vote_average", 0)
                yield Digits(f"{rating:.1f}", classes="score-number")

            with Vertical(id="dt-right-col"):
                yield Static("Loading details...", id="dt-stats-text")
                with Horizontal(id="dt-controls-row"):
                    # REPLACED 'Select' with 'Button'
                    yield Button("Add to List", id="btn-add-list", classes="control-item-btn", variant="primary")
                    yield CounterBtn("Score", classes="control-item-btn")
                    if self.media_type == "tv":
                        yield CounterBtn("Episodes", classes="control-item-btn")
                    else:
                        yield CounterBtn("Watch Count", classes="control-item-btn")

        # Bottom Row
        with Horizontal(id="details-bottom"):
            with VerticalScroll(id="dt-synopsis-box"):
                yield Static("SYNOPSIS:\n", classes="section-title")
                overview = self.item_data.get("overview", "No synopsis available")
                yield Static(overview)

            with VerticalScroll(id="dt-info-sidebar"):
                yield Static("Loading additional info...", classes="sidebar-text", id="sidebar-info")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "btn-add-list":
            # Push the floating screen onto the app, which natively takes focus
            self.app.push_screen(AddToListModal(self.item_data))
            event.stop()

    async def on_mount(self) -> None:
        await self.load_details()
        
    async def load_details(self) -> None:
        try:
            item_id = self.item_data.get("id")
            
            if self.media_type == "tv":
                self.details = await self.tmdb_client.get_tv_details(item_id)
            else:
                self.details = await self.tmdb_client.get_movie_details(item_id)
            
            if self.details:
                self._update_ui_text()
                
                # Load poster image
                poster_path = self.item_data.get("poster_path")
                if poster_path:
                    await self.load_poster_image(poster_path)
                    
        except Exception as e:
            stats_widget = self.query_one("#dt-stats-text", Static)
            stats_widget.update(f"Error loading details: {str(e)}")

    def _update_ui_text(self):
        # Fix 3: Ensure self.details is populated before calling .get()
        if not isinstance(self.details, dict):
            return

        # Stats Widget Logic
        if self.media_type == "tv":
            episodes = self.details.get("number_of_episodes", 0)
            seasons = self.details.get("number_of_seasons", 0)
            status = self.details.get("status", "N/A")
            first_air = self.details.get("first_air_date", "N/A")
            vote_count = self.details.get("vote_count", 0)
            popularity = self.details.get("popularity", 0)
            
            stats_text = (
                f"Rating: {vote_count:,} votes   Popularity: {popularity:.1f}\n\n"
                f"{first_air}   |   {status}   |   {seasons} Seasons, {episodes} Episodes"
            )
        else:
            runtime = self.details.get("runtime", 0)
            status = self.details.get("status", "N/A")
            release_date = self.details.get("release_date", "N/A")
            vote_count = self.details.get("vote_count", 0)
            popularity = self.details.get("popularity", 0)
            
            stats_text = (
                f"Rating: {vote_count:,} votes   Popularity: {popularity:.1f}\n\n"
                f"{release_date}   |   {status}   |   {runtime} min"
            )
        
        self.query_one("#dt-stats-text", Static).update(stats_text)

        # Sidebar Logic
        genres = [g["name"] for g in self.details.get("genres", [])]
        genres_str = ", ".join(genres) if genres else "N/A"
        
        if self.media_type == "tv":
            title = self.details.get("name", "N/A")
            original_title = self.details.get("original_name", "N/A")
            episodes = self.details.get("number_of_episodes", 0)
            seasons = self.details.get("number_of_seasons", 0)
            
            sidebar_text = (
                f"INFORMATION:\n"
                f"Title: {title}\n"
                f"Original Title: {original_title}\n\n"
                f"Genres: {genres_str}\n"
                f"Seasons: {seasons}\n"
                f"Total Episodes: {episodes}\n"
                f"Status: {self.details.get('status', 'N/A')}"
            )
        else:
            budget = self.details.get("budget", 0)
            revenue = self.details.get("revenue", 0)
            budget_str = f"${budget:,}" if budget > 0 else "N/A"
            revenue_str = f"${revenue:,}" if revenue > 0 else "N/A"
            runtime = self.details.get("runtime", 0)
            
            sidebar_text = (
                f"INFORMATION:\n"
                f"Title: {self.details.get('title', 'N/A')}\n"
                f"Original Title: {self.details.get('original_title', 'N/A')}\n\n"
                f"Genres: {genres_str}\n"
                f"Runtime: {runtime} minutes\n"
                f"Budget: {budget_str}\n"
                f"Revenue: {revenue_str}\n"
                f"Status: {self.details.get('status', 'N/A')}"
            )
        
        self.query_one("#sidebar-info", Static).update(sidebar_text)
    
    async def load_poster_image(self, poster_path: str) -> None:
        try:
            image_data = await self.tmdb_client.get_poster_image(poster_path)
            
            if image_data:
                img = PILImage.open(BytesIO(image_data))
                img_path = Path("/tmp/tmdb_poster.png")
                img.save(str(img_path))
                
                poster_widget = self.query_one("#dt-poster", Image)
                poster_widget.image = str(img_path)
        except Exception as e:
            print(f"Failed to load poster: {e}")

class ListView(Container):
    def compose(self) -> ComposeResult:
        # Category Tabs at the top
        with Horizontal(id="list-tabs"):
            yield Button("ALL", id="tab-all", classes="list-tab-btn", variant="primary")
            yield Button("WATCHING", id="tab-watching", classes="list-tab-btn")
            yield Button("COMPLETED", id="tab-completed", classes="list-tab-btn")
            yield Button("PLANNING", id="tab-planning", classes="list-tab-btn")
            yield Button("ON-HOLD", id="tab-onhold", classes="list-tab-btn")
            yield Button("DROPPED", id="tab-dropped", classes="list-tab-btn")

        # Container for the saved list items
        with VerticalScroll(id="list-items-container"):
            yield Static("List items will appear here..", classes="placeholder")