import os
from dotenv import load_dotenv
from api.tmdb import TMDBClient
from ui.app import TMDBBrowserApp

def main():
    load_dotenv()
    api_key = os.getenv("TMDB_API_KEY")

    if not api_key:
        print("Error: TMDB_API_KEY not found in environment variables")
        return
    
    # Initialize Client
    client = TMDBClient(api_key)
    
    # Start App
    app = TMDBBrowserApp(client)
    app.run()

if __name__ == "__main__":
    main()