from textual.app import ComposeResult
from textual.screen import ModalScreen
from textual.containers import Vertical
from textual.widgets import Static, Button
from database.manager import add_to_list

class AddToListModal(ModalScreen):
    def __init__(self, item_data: dict):
        super().__init__()
        self.item_data = item_data
        self.media_type = item_data.get("media_type", "movie")
        self.tmdb_id = item_data.get("id")

        # Resolve title correctly based on Tv or Movie
        if self.media_type == "tv":
            self.title_str = item_data.get("name", "Unknown")
        else:
            self.title_str = item_data.get("title", "Unknown")

    def compose(self) -> ComposeResult:
        with Vertical(id="modal-container"):
            yield Static(f"Add '{self.title_str}' to:", classes="section-title")
            yield Button("Watching", id="add-watching", classes="modal-btn")
            yield Button("Completed", id="add-completed", classes="modal-btn")
            yield Button("Planning", id="add-planning", classes="modal-btn")
            yield Button("On-Hold", id="add-onhold", classes="modal-btn")
            yield Button("Dropped", id="add-dropped", classes="modal-btn")
            yield Button("Cancel", id="cancel-modal", variant="error", classes="modal-btn")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "cancel_modal":
            self.dismiss()
        else:
            if isinstance(event.button.id, str):
                # Map button ids to database statues
                status_map = {
                    "add-watching": "Watching",
                    "add-completed": "Completed",
                    "add-planning": "Planning",
                    "add-onhold": "On-Hold",
                    "add-dropped": "Dropped"
                }
                status = status_map.get(event.button.id, "Unknown")
                if status and self.tmdb_id is not None:
                    add_to_list(self.tmdb_id, self.media_type, self.title_str, status)
            self.dismiss