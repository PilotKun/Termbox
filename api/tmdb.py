import os
import requests
from typing import Dict, List, Any, Optional

#Const
BASE_URL = "https://api.themoviedb.org/3"

def get_headers() -> Dict[str, str]:
    api_key = os.getenv("TMDB_API_KEY")
    if not api_key:
        raise ValueError("TMDB API key not found in environment variables.")
    return{}

def search_catelog(querry:str) -> List[Dict[str, Any]]:
    api_key = os.getenv("TMDB_API_KEY")
    if not api_key:
        print("Error: No API key found")
        return[]
    
    endpoint = f'{BASE_URL}/search/multi'
    params = {
        "api_key": api_key,
        "query": querry,
        "include_adult": False,
        "language": "en-US",
        "page": 1
    }

    try:
        response = requests.get(endpoint, params=params)
        response.raise_for_status()
        data = response.json()

        results = []
        for item in data.get("results", []):
            media_type = item.get("media_type")
            if media_type not in ["movie", 'tv']:
                continue

            title = item.get("title") if media_type == "movie" else item.get("name")
            date = item.get("release_date") if media_type == "movie" else item.get("first_air_date")

            results.append({
                "id": item.get("id"),
                "media_type": media_type,
                "title": title,
                "date": date,
                "vote_average": item.get("vote_average"),
                "poster_path": item.get("poster_path")
            })

        return results

    except requests.exceptions.RequestException as e:
        print(f"API Error: {e}")
        return[]

def get_details(tmdb_id: int, media_type: str) -> Optional[Dict[str, Any]]:
    api_key = os.getenv("TMDB_API_KEY")
    endpoint = f"{BASE_URL}/{media_type}/{tmdb_id}"
    params = {
        "api_key": api_key,
        "language": "en-US"
    }

    try:
        response = requests.get(endpoint, params=params)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error fetching details: {e}")
        return None

# TEST Block
if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv()

    print("Testing Search")
    results = search_catelog("Breaking Bad")
    if results:
        print(f"Found {len(results)} results.")
        print(f"Top result: {results[0]['title']} ({results[0]['media_type']})")
        
        print("\n--- Testing Details ---")
        top_item = results[0]
        details = get_details(top_item['id'], top_item['media_type'])
        if details:
            print(f"Details fetched for: {results[0]['title']}")
            print(f"Status: {details.get('status')}")
            if top_item['media_type'] == 'tv':
                print(f"Seasons: {details.get('number_of_seasons')}")
    else:
        print("No results found. Check your API key or internet connection.")