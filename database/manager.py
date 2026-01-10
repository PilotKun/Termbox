import sqlite3
import os
from typing import List, Dict, Any, Optional

DB_PATH = os.path.join("data", "user_data.db")

def get_connection():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    return sqlite3.connect(DB_PATH)

def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS watchlist (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        tmdb_id INTEGER NOT NULL,
        media_type TEXT NOT NULL,
        title TEXT NOT NULL,
        status TEXT DEFAULT 'Plan to watch',
        score INTEGER DEFAULT 0,
        progress_season INTEGER DEFAULT 0,
        progress_episode INTEGER DEFAULT 0,
        UNIQUE(tmdb_id, media_type)
        )
        """)
    conn.commit()
    conn.close()
    print(f"Database initialized at {DB_PATH}")

def add_to_list(tmdb_id: int, media_type: str, title: str, status: str = "Plan to watch") -> None:
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
        INSERT INTO watchlist (tmdb_id, media_type, title, status)
        VALUES (?, ?, ?, ?)
        """, (tmdb_id, media_type, title, status))
        conn.commit()
        print(f"Added {title} to watchlist.")
    except sqlite3.IntegrityError:
        print(f"{title} is already in the watchlist.")
    finally:
        conn.close()

def update_progress(tmdb_id: int, media_type: str, season: Optional[int] = None, episode: Optional[int] = None) -> None:
    conn = get_connection()
    cursor = conn.cursor()
    if season is not None and episode is not None:
        cursor.execute("""
        UPDATE watchlist
        SET progress_season = ?, progress_episode = ?
        WHERE tmdb_id = ? AND media_type = ?
        """, (season, episode, tmdb_id, media_type))
    conn.commit()
    conn.close()
    print(f"Updated progress for TMDB ID {tmdb_id}.")

def get_all_items() -> List[Dict[str, Any]]:
    conn = get_connection()
    conn.row_factory = sqlite3.Row # Allows accessing columns by name
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM watchlist ORDER BY id DESC")
    rows = cursor.fetchall()
    
    # Convert to a list of dicts for easier use in the UI
    items = [dict(row) for row in rows]
    conn.close()
    return items

# --- MANUAL TEST BLOCK ---
if __name__ == "__main__":
    print("--- Initializing Database ---")
    init_db()
    
    print("\n--- Adding Test Data ---")
    add_to_list(1396, "tv", "Breaking Bad", "Completed")
    add_to_list(27205, "movie", "Inception", "Plan to Watch")
    
    print("\n--- Updating Progress ---")
    # Let's say we watched Season 1 Episode 5 of Breaking Bad
    update_progress(1396, "tv", 1, 5)

    print("\n--- Fetching List ---")
    my_list = get_all_items()
    for item in my_list:
        print(f"[{item['status']}] {item['title']} (S{item['progress_season']} E{item['progress_episode']})")
