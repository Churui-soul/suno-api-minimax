"""
SQLite database module for storing music and lyrics data
"""

import sqlite3
import json
from datetime import datetime
from pathlib import Path
from typing import Optional, List
from contextlib import contextmanager

from .models import Music, Lyrics, GenerationStatus


class Database:
    """SQLite database for storing music generation history"""

    def __init__(self, db_path: str = "minimax_music.db"):
        """
        Initialize the database

        Args:
            db_path: Path to the SQLite database file
        """
        self.db_path = db_path
        self._init_db()

    def _get_connection(self) -> sqlite3.Connection:
        """Get a database connection"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    @contextmanager
    def _get_cursor(self):
        """Context manager for database cursor"""
        conn = self._get_connection()
        try:
            cursor = conn.cursor()
            yield cursor
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def _init_db(self):
        """Initialize database tables"""
        with self._get_cursor() as cursor:
            # Music table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS music (
                    id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    audio_url TEXT,
                    lyric TEXT,
                    prompt TEXT,
                    tags TEXT,
                    status TEXT DEFAULT 'pending',
                    model_name TEXT DEFAULT 'music-2.6',
                    duration TEXT,
                    created_at TEXT NOT NULL,
                    error_message TEXT,
                    metadata TEXT
                )
            """)

            # Lyrics table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS lyrics (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    song_title TEXT NOT NULL,
                    style_tags TEXT,
                    lyrics TEXT NOT NULL,
                    prompt TEXT,
                    status_code INTEGER,
                    status_msg TEXT,
                    created_at TEXT NOT NULL
                )
            """)

            # Generation history table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS generation_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    music_id TEXT,
                    lyrics_id INTEGER,
                    generation_type TEXT NOT NULL,
                    model TEXT,
                    request_data TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (music_id) REFERENCES music(id),
                    FOREIGN KEY (lyrics_id) REFERENCES lyrics(id)
                )
            """)

    def save_music(self, music: Music) -> bool:
        """
        Save music to database

        Args:
            music: Music object to save

        Returns:
            True if saved successfully
        """
        try:
            with self._get_cursor() as cursor:
                cursor.execute("""
                    INSERT OR REPLACE INTO music
                    (id, title, audio_url, lyric, prompt, tags, status, model_name, duration, created_at, error_message)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    music.id,
                    music.title,
                    music.audio_url,
                    music.lyric,
                    music.prompt,
                    music.tags,
                    music.status,
                    music.model_name,
                    music.duration,
                    music.created_at,
                    music.error_message
                ))
            return True
        except Exception as e:
            print(f"Error saving music: {e}")
            return False

    def get_music(self, music_id: str) -> Optional[Music]:
        """
        Get music by ID

        Args:
            music_id: Music ID

        Returns:
            Music object or None
        """
        with self._get_cursor() as cursor:
            cursor.execute("SELECT * FROM music WHERE id = ?", (music_id,))
            row = cursor.fetchone()
            if row:
                return Music.from_dict(dict(row))
            return None

    def get_all_music(self, limit: int = 100, offset: int = 0) -> List[Music]:
        """
        Get all music, ordered by creation date (newest first)

        Args:
            limit: Maximum number of results
            offset: Offset for pagination

        Returns:
            List of Music objects
        """
        with self._get_cursor() as cursor:
            cursor.execute("""
                SELECT * FROM music
                ORDER BY created_at DESC
                LIMIT ? OFFSET ?
            """, (limit, offset))
            rows = cursor.fetchall()
            return [Music.from_dict(dict(row)) for row in rows]

    def get_music_by_status(self, status: str) -> List[Music]:
        """
        Get music by status

        Args:
            status: Status to filter by

        Returns:
            List of Music objects
        """
        with self._get_cursor() as cursor:
            cursor.execute("""
                SELECT * FROM music
                WHERE status = ?
                ORDER BY created_at DESC
            """, (status,))
            rows = cursor.fetchall()
            return [Music.from_dict(dict(row)) for row in rows]

    def update_music_status(self, music_id: str, status: str, audio_url: Optional[str] = None) -> bool:
        """
        Update music status

        Args:
            music_id: Music ID
            status: New status
            audio_url: Optional audio URL update

        Returns:
            True if updated successfully
        """
        try:
            with self._get_cursor() as cursor:
                if audio_url:
                    cursor.execute("""
                        UPDATE music
                        SET status = ?, audio_url = ?
                        WHERE id = ?
                    """, (status, audio_url, music_id))
                else:
                    cursor.execute("""
                        UPDATE music
                        SET status = ?
                        WHERE id = ?
                    """, (status, music_id))
            return True
        except Exception as e:
            print(f"Error updating music status: {e}")
            return False

    def delete_music(self, music_id: str) -> bool:
        """
        Delete music from database

        Args:
            music_id: Music ID to delete

        Returns:
            True if deleted successfully
        """
        try:
            with self._get_cursor() as cursor:
                cursor.execute("DELETE FROM music WHERE id = ?", (music_id,))
            return True
        except Exception as e:
            print(f"Error deleting music: {e}")
            return False

    def save_lyrics(self, lyrics: Lyrics, prompt: str = "") -> Optional[int]:
        """
        Save lyrics to database

        Args:
            lyrics: Lyrics object to save
            prompt: Prompt used for generation

        Returns:
            Lyrics ID if saved successfully
        """
        try:
            with self._get_cursor() as cursor:
                cursor.execute("""
                    INSERT INTO lyrics
                    (song_title, style_tags, lyrics, prompt, status_code, status_msg, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    lyrics.song_title,
                    lyrics.style_tags,
                    lyrics.lyrics,
                    prompt,
                    lyrics.status_code,
                    lyrics.status_msg,
                    datetime.now().isoformat()
                ))
                return cursor.lastrowid
        except Exception as e:
            print(f"Error saving lyrics: {e}")
            return None

    def get_lyrics(self, lyrics_id: int) -> Optional[Lyrics]:
        """
        Get lyrics by ID

        Args:
            lyrics_id: Lyrics ID

        Returns:
            Lyrics object or None
        """
        with self._get_cursor() as cursor:
            cursor.execute("SELECT * FROM lyrics WHERE id = ?", (lyrics_id,))
            row = cursor.fetchone()
            if row:
                return Lyrics(
                    song_title=row["song_title"],
                    style_tags=row["style_tags"],
                    lyrics=row["lyrics"],
                    status_code=row["status_code"],
                    status_msg=row["status_msg"]
                )
            return None

    def get_all_lyrics(self, limit: int = 100, offset: int = 0) -> List[Lyrics]:
        """
        Get all lyrics, ordered by creation date (newest first)

        Args:
            limit: Maximum number of results
            offset: Offset for pagination

        Returns:
            List of Lyrics objects
        """
        with self._get_cursor() as cursor:
            cursor.execute("""
                SELECT * FROM lyrics
                ORDER BY created_at DESC
                LIMIT ? OFFSET ?
            """, (limit, offset))
            rows = cursor.fetchall()
            return [
                Lyrics(
                    song_title=row["song_title"],
                    style_tags=row["style_tags"],
                    lyrics=row["lyrics"],
                    status_code=row["status_code"],
                    status_msg=row["status_msg"]
                )
                for row in rows
            ]

    def save_generation_history(self, music_id: Optional[str], lyrics_id: Optional[int],
                                 generation_type: str, model: str, request_data: dict) -> Optional[int]:
        """
        Save generation history

        Args:
            music_id: Associated music ID
            lyrics_id: Associated lyrics ID
            generation_type: Type of generation (music/lyrics)
            model: Model used
            request_data: Request payload

        Returns:
            History ID if saved successfully
        """
        try:
            with self._get_cursor() as cursor:
                cursor.execute("""
                    INSERT INTO generation_history
                    (music_id, lyrics_id, generation_type, model, request_data, created_at)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    music_id,
                    lyrics_id,
                    generation_type,
                    model,
                    json.dumps(request_data),
                    datetime.now().isoformat()
                ))
                return cursor.lastrowid
        except Exception as e:
            print(f"Error saving generation history: {e}")
            return None

    def get_generation_history(self, limit: int = 50) -> List[dict]:
        """
        Get generation history

        Args:
            limit: Maximum number of results

        Returns:
            List of generation history records
        """
        with self._get_cursor() as cursor:
            cursor.execute("""
                SELECT * FROM generation_history
                ORDER BY created_at DESC
                LIMIT ?
            """, (limit,))
            rows = cursor.fetchall()
            return [dict(row) for row in rows]

    def delete_old_records(self, days: int = 30) -> int:
        """
        Delete records older than specified days

        Args:
            days: Number of days to keep

        Returns:
            Number of deleted records
        """
        try:
            with self._get_cursor() as cursor:
                cursor.execute("""
                    DELETE FROM music
                    WHERE created_at < datetime('now', '-' || ? || ' days')
                """, (days,))
                deleted_music = cursor.rowcount

                cursor.execute("""
                    DELETE FROM lyrics
                    WHERE created_at < datetime('now', '-' || ? || ' days')
                """, (days,))
                deleted_lyrics = cursor.rowcount

                return deleted_music + deleted_lyrics
        except Exception as e:
            print(f"Error deleting old records: {e}")
            return 0
