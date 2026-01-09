from dotenv import load_dotenv
import os
from ui.app import MovieApp

def main():
    load_dotenv()
    api_key = os.getenv("TMDB_API_KEY")

    if not api_key:
        print("Error: TMDB API key not found in .env file.")
        return
    
    app = MovieApp()
    app.run()

if __name__ == "__main__":
    main()