## api/tmdb.py
import aiohttp
from typing import Optional

class TMDBClient:
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://api.themoviedb.org/3"
        self.image_base_url = "https://image.tmdb.org/t/p/w500"
        
    async def search_multi(self, query: str):
        """Search for movies, TV shows, and people"""
        url = f"{self.base_url}/search/multi"
        params = {"api_key": self.api_key, "query": query, "page": 1}
        
        async with aiohttp.ClientSession() as session:
            async with session.get(url, params=params) as response:
                if response.status == 200:
                    return await response.json()
                return None
    
    async def get_movie_details(self, movie_id: int):
        url = f"{self.base_url}/movie/{movie_id}"
        params = {"api_key": self.api_key, "append_to_response": "credits,release_dates"}
        
        async with aiohttp.ClientSession() as session:
            async with session.get(url, params=params) as response:
                if response.status == 200:
                    return await response.json()
                return None
    
    async def get_tv_details(self, tv_id: int):
        """Get TV show details"""
        url = f"{self.base_url}/tv/{tv_id}"
        params = {"api_key": self.api_key, "append_to_response": "credits"}
        
        async with aiohttp.ClientSession() as session:
            async with session.get(url, params=params) as response:
                if response.status == 200:
                    return await response.json()
                return None
    
    async def get_poster_image(self, poster_path: str) -> Optional[bytes]:
        if not poster_path:
            return None
        
        url = f"{self.image_base_url}{poster_path}"
        
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as response:
                if response.status == 200:
                    return await response.read()
                return None