"""
MiniMax Music API Client

A Python client for interacting with the local MiniMax Music API service.
"""

import requests
import time
from typing import Optional, List, Dict, Any
from dataclasses import dataclass

from .models import Music, Lyrics, GenerationRequest, LyricsRequest, GenerationStatus
from .db import Database


@dataclass
class MiniMaxClient:
    """
    Client for interacting with the local MiniMax Music API service

    Attributes:
        base_url: Base URL of the local API service (default: http://localhost:8000 for Python server)
        db: Database instance for storing results
        timeout: Request timeout in seconds
    """

    base_url: str = "http://localhost:8000"
    db: Optional[Database] = None
    timeout: int = 120

    def __post_init__(self):
        """Initialize database if not provided"""
        if self.db is None:
            self.db = Database()

    def _request(self, method: str, endpoint: str, data: Optional[Dict] = None,
                 params: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Make HTTP request to the API

        Args:
            method: HTTP method (GET, POST)
            endpoint: API endpoint
            data: Request body data
            params: Query parameters

        Returns:
            Response JSON data

        Raises:
            requests.RequestException: If request fails
        """
        url = f"{self.base_url}{endpoint}"
        headers = {"Content-Type": "application/json"}

        try:
            if method.upper() == "GET":
                response = requests.get(url, params=params, headers=headers, timeout=self.timeout)
            else:
                response = requests.post(url, json=data, headers=headers, timeout=self.timeout)

            response.raise_for_status()
            return response.json()
        except requests.exceptions.Timeout:
            raise TimeoutError(f"Request to {url} timed out after {self.timeout} seconds")
        except requests.exceptions.RequestException as e:
            raise RuntimeError(f"API request failed: {e}")

    def generate_music(self, request: GenerationRequest) -> List[Music]:
        """
        Generate music from prompt

        Args:
            request: GenerationRequest object with generation parameters

        Returns:
            List of Music objects

        Example:
            >>> client = MiniMaxClient()
            >>> req = GenerationRequest(
            ...     prompt="A happy pop song about summer",
            ...     model="music-2.6"
            ... )
            >>> music_list = client.generate_music(req)
            >>> for m in music_list:
            ...     print(f"{m.title}: {m.audio_url}")
        """
        response = self._request("POST", "/api/custom_generate", data=request.to_dict())

        music_list = []
        for item in response:
            music = Music.from_dict(item)
            music_list.append(music)

            # Save to database
            if self.db:
                self.db.save_music(music)
                self.db.save_generation_history(
                    music_id=music.id,
                    lyrics_id=None,
                    generation_type="music",
                    model=request.model,
                    request_data=request.to_dict()
                )

        return music_list

    def generate(
        self,
        prompt: str,
        model: str = "music-2.6",
        make_instrumental: bool = False,
        wait_audio: bool = True
    ) -> List[Music]:
        """
        Simple music generation from prompt

        Args:
            prompt: Music description/prompt
            model: Model to use (music-2.6, music-2.6-free, music-cover, music-cover-free)
            make_instrumental: Generate instrumental music (no vocals)
            wait_audio: Wait for audio to be ready

        Returns:
            List of Music objects
        """
        request = GenerationRequest(
            prompt=prompt,
            model=model,
            make_instrumental=make_instrumental,
            wait_audio=wait_audio
        )
        return self.generate_music(request)

    def generate_with_lyrics(
        self,
        prompt: str,
        lyrics: str,
        model: str = "music-2.6",
        tags: Optional[str] = None,
        title: Optional[str] = None,
        wait_audio: bool = True
    ) -> List[Music]:
        """
        Generate music with custom lyrics

        Args:
            prompt: Music description/prompt
            lyrics: Song lyrics (with structure tags like [Verse], [Chorus], etc.)
            model: Model to use
            tags: Music style tags (e.g., "Pop, Happy, Upbeat")
            title: Song title
            wait_audio: Wait for audio to be ready

        Returns:
            List of Music objects
        """
        request = GenerationRequest(
            prompt=prompt,
            model=model,
            lyrics=lyrics,
            tags=tags,
            title=title,
            wait_audio=wait_audio
        )
        return self.generate_music(request)

    def generate_lyrics(
        self,
        prompt: str,
        mode: str = "write_full_song",
        title: Optional[str] = None
    ) -> Lyrics:
        """
        Generate lyrics from prompt

        Args:
            prompt: Prompt describing the song theme/style
            mode: Generation mode - "write_full_song" or "edit"
            title: Optional title for the song

        Returns:
            Lyrics object

        Example:
            >>> client = MiniMaxClient()
            >>> lyrics = client.generate_lyrics("A romantic pop song about海边日落")
            >>> print(f"Title: {lyrics.song_title}")
            >>> print(f"Style: {lyrics.style_tags}")
            >>> print(lyrics.lyrics)
        """
        request = LyricsRequest(prompt=prompt, mode=mode, title=title)
        response = self._request("POST", "/api/generate_lyrics", data=request.to_dict())

        lyrics = Lyrics.from_dict(response)

        # Save to database
        if self.db:
            lyrics_id = self.db.save_lyrics(lyrics, prompt)
            self.db.save_generation_history(
                music_id=None,
                lyrics_id=lyrics_id,
                generation_type="lyrics",
                model=mode,
                request_data=request.to_dict()
            )

        return lyrics

    def get_music(self, music_ids: List[str]) -> List[Music]:
        """
        Get music information by IDs

        Args:
            music_ids: List of music IDs

        Returns:
            List of Music objects
        """
        if not music_ids:
            return []

        ids_param = ",".join(music_ids)
        response = self._request("GET", "/api/get", params={"ids": ids_param})

        return [Music.from_dict(item) for item in response]

    def get_all_music(self, limit: int = 100) -> List[Music]:
        """
        Get all music from local database

        Args:
            limit: Maximum number of results

        Returns:
            List of Music objects from database
        """
        if self.db:
            return self.db.get_all_music(limit=limit)
        return []

    def get_limit(self) -> Dict[str, Any]:
        """
        Get API quota/limit information

        Returns:
            Dictionary with limit information
        """
        return self._request("GET", "/api/get_limit")

    def get_song_by_id(self, music_id: str) -> Optional[Music]:
        """
        Get a single song by ID from local database

        Args:
            music_id: Music ID

        Returns:
            Music object or None
        """
        if self.db:
            return self.db.get_music(music_id)
        return None

    def delete_song(self, music_id: str) -> bool:
        """
        Delete a song from local database

        Args:
            music_id: Music ID to delete

        Returns:
            True if deleted successfully
        """
        if self.db:
            return self.db.delete_music(music_id)
        return False

    def get_history(self, limit: int = 50) -> List[Dict]:
        """
        Get generation history

        Args:
            limit: Maximum number of records

        Returns:
            List of generation history records
        """
        if self.db:
            return self.db.get_generation_history(limit=limit)
        return []

    def cleanup_old_records(self, days: int = 30) -> int:
        """
        Delete records older than specified days

        Args:
            days: Number of days to keep

        Returns:
            Number of deleted records
        """
        if self.db:
            return self.db.delete_old_records(days=days)
        return 0

    def create_playlist(self, music_ids: List[str], name: str = "My Playlist") -> Dict[str, Any]:
        """
        Create a playlist from multiple songs (client-side only)

        Args:
            music_ids: List of music IDs to include
            name: Playlist name

        Returns:
            Playlist data with songs
        """
        songs = []
        for mid in music_ids:
            music = self.get_song_by_id(mid)
            if music:
                songs.append(music)

        return {
            "name": name,
            "songs": songs,
            "count": len(songs),
            "total_duration": sum(
                int(float(m.duration)) if m.duration else 0
                for m in songs
            )
        }


# Convenience functions for quick usage
_default_client: Optional[MiniMaxClient] = None


def get_client(base_url: str = "http://localhost:8000", db_path: str = "minimax_music.db") -> MiniMaxClient:
    """
    Get or create a default client instance

    Args:
        base_url: Base URL of the API service
        db_path: Path to SQLite database

    Returns:
        MiniMaxClient instance
    """
    global _default_client
    if _default_client is None:
        _default_client = MiniMaxClient(base_url=base_url, db=Database(db_path))
    return _default_client


def generate_music(prompt: str, model: str = "music-2.6", make_instrumental: bool = False) -> List[Music]:
    """
    Quick function to generate music

    Args:
        prompt: Music description
        model: Model to use
        make_instrumental: Generate instrumental

    Returns:
        List of Music objects
    """
    client = get_client()
    return client.generate(prompt=prompt, model=model, make_instrumental=make_instrumental)


def generate_lyrics(prompt: str, mode: str = "write_full_song") -> Lyrics:
    """
    Quick function to generate lyrics

    Args:
        prompt: Song theme/prompt
        mode: Generation mode

    Returns:
        Lyrics object
    """
    client = get_client()
    return client.generate_lyrics(prompt=prompt, mode=mode)
