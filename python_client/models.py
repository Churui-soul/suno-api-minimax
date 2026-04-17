"""
Data models for the MiniMax Music API Client
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional, List


class GenerationStatus(Enum):
    """Music generation status"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class Lyrics:
    """Lyrics data model"""
    song_title: str
    style_tags: str
    lyrics: str
    status_code: int
    status_msg: str

    @classmethod
    def from_dict(cls, data: dict) -> "Lyrics":
        base_resp = data.get("base_resp", {})
        return cls(
            song_title=data.get("song_title", ""),
            style_tags=data.get("style_tags", ""),
            lyrics=data.get("lyrics", ""),
            status_code=base_resp.get("status_code", 0),
            status_msg=base_resp.get("status_msg", "")
        )


@dataclass
class Music:
    """Music data model"""
    id: str
    title: str
    audio_url: Optional[str] = None
    lyric: Optional[str] = None
    prompt: Optional[str] = None
    tags: Optional[str] = None
    status: str = "pending"
    model_name: str = "music-2.6"
    duration: Optional[str] = None
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    error_message: Optional[str] = None

    @classmethod
    def from_dict(cls, data: dict) -> "Music":
        return cls(
            id=data.get("id", ""),
            title=data.get("title", "Untitled"),
            audio_url=data.get("audio_url"),
            lyric=data.get("lyric"),
            prompt=data.get("prompt"),
            tags=data.get("tags"),
            status=data.get("status", "pending"),
            model_name=data.get("model_name", "music-2.6"),
            duration=data.get("duration"),
            created_at=data.get("created_at", datetime.now().isoformat()),
            error_message=data.get("error_message")
        )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "audio_url": self.audio_url,
            "lyric": self.lyric,
            "prompt": self.prompt,
            "tags": self.tags,
            "status": self.status,
            "model_name": self.model_name,
            "duration": self.duration,
            "created_at": self.created_at,
            "error_message": self.error_message
        }


@dataclass
class GenerationRequest:
    """Request to generate music"""
    prompt: str
    model: str = "music-2.6"
    lyrics: Optional[str] = None
    tags: Optional[str] = None
    title: Optional[str] = None
    make_instrumental: bool = False
    wait_audio: bool = True

    def to_dict(self) -> dict:
        data = {
            "prompt": self.prompt,
            "model": self.model,
            "make_instrumental": self.make_instrumental,
            "wait_audio": self.wait_audio
        }
        if self.lyrics:
            data["lyrics"] = self.lyrics
        if self.tags:
            data["tags"] = self.tags
        if self.title:
            data["title"] = self.title
        return data


@dataclass
class LyricsRequest:
    """Request to generate lyrics"""
    prompt: str
    mode: str = "write_full_song"  # or "edit"
    title: Optional[str] = None
    existing_lyrics: Optional[str] = None

    def to_dict(self) -> dict:
        data = {
            "prompt": self.prompt,
            "mode": self.mode
        }
        if self.title:
            data["title"] = self.title
        if self.mode == "edit" and self.existing_lyrics:
            data["lyrics"] = self.existing_lyrics
        return data
