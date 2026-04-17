"""
MiniMax Music API Client

A Python client for interacting with the local MiniMax Music API service.
"""

from .client import MiniMaxClient
from .db import Database
from .models import Music, Lyrics, GenerationStatus

__version__ = "1.0.0"
__all__ = ["MiniMaxClient", "Database", "Music", "Lyrics", "GenerationStatus"]
