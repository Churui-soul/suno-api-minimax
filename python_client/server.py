#!/usr/bin/env python3
"""
MiniMax Music API Server

A Python FastAPI server that wraps the MiniMax API.
Runs alongside the Next.js dev server for Python client access.

Usage:
    python -m python_client.server
    # or
    uvicorn python_client.server:app --reload
"""

import os
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
import uvicorn

from python_client import MiniMaxClient, Database
from python_client.models import GenerationRequest, LyricsRequest

# Initialize FastAPI app
app = FastAPI(
    title="MiniMax Music API Server",
    description="Python API server for MiniMax Music Generation",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize database path
DB_PATH = os.environ.get("MINIMAX_DB_PATH", "minimax_music.db")

# Global client instance
_client: Optional[MiniMaxClient] = None


def get_client() -> MiniMaxClient:
    """Get or create the global client instance"""
    global _client
    if _client is None:
        db = Database(DB_PATH)
        base_url = os.environ.get("NEXTJS_URL", "http://localhost:3000")
        _client = MiniMaxClient(base_url=base_url, db=db)
    return _client


# Request/Response models
class GenerateMusicRequest(BaseModel):
    prompt: str
    model: str = "music-2.6"
    lyrics: Optional[str] = None
    tags: Optional[str] = None
    title: Optional[str] = None
    make_instrumental: bool = False
    wait_audio: bool = True


class GenerateWithLyricsRequest(BaseModel):
    prompt: str
    lyrics: str
    model: str = "music-2.6"
    tags: Optional[str] = None
    title: Optional[str] = None
    wait_audio: bool = True


class GenerateLyricsRequest(BaseModel):
    prompt: str
    mode: str = "write_full_song"
    title: Optional[str] = None


class GenerateLyricsEditRequest(BaseModel):
    prompt: str
    existing_lyrics: str
    mode: str = "edit"
    title: Optional[str] = None


# API endpoints
@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "service": "MiniMax Music API Server",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
async def health():
    """Health check endpoint"""
    return {"status": "healthy"}


@app.post("/api/generate", response_model=List[dict])
async def generate_music(request: GenerateMusicRequest):
    """Generate music from prompt"""
    try:
        client = get_client()
        gen_request = GenerationRequest(
            prompt=request.prompt,
            model=request.model,
            lyrics=request.lyrics,
            tags=request.tags,
            title=request.title,
            make_instrumental=request.make_instrumental,
            wait_audio=request.wait_audio
        )
        music_list = client.generate_music(gen_request)
        return [m.to_dict() for m in music_list]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/custom_generate", response_model=List[dict])
async def custom_generate_music(request: GenerateWithLyricsRequest):
    """Generate music with custom lyrics"""
    try:
        client = get_client()
        music_list = client.generate_with_lyrics(
            prompt=request.prompt,
            lyrics=request.lyrics,
            model=request.model,
            tags=request.tags,
            title=request.title,
            wait_audio=request.wait_audio
        )
        return [m.to_dict() for m in music_list]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/generate_lyrics")
async def generate_lyrics(request: GenerateLyricsRequest):
    """Generate lyrics from prompt"""
    try:
        client = get_client()
        lyrics = client.generate_lyrics(
            prompt=request.prompt,
            mode=request.mode,
            title=request.title
        )
        return {
            "song_title": lyrics.song_title,
            "style_tags": lyrics.style_tags,
            "lyrics": lyrics.lyrics,
            "base_resp": {
                "status_code": lyrics.status_code,
                "status_msg": lyrics.status_msg
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/get")
async def get_music(ids: str):
    """Get music by IDs (comma-separated)"""
    try:
        client = get_client()
        music_ids = [m.strip() for m in ids.split(",") if m.strip()]
        music_list = client.get_music(music_ids)
        return [m.to_dict() for m in music_list]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/get_limit")
async def get_limit():
    """Get API limit info"""
    try:
        client = get_client()
        return client.get_limit()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/db/music")
async def get_all_music(limit: int = 100):
    """Get all music from local database"""
    try:
        client = get_client()
        music_list = client.get_all_music(limit=limit)
        return [m.to_dict() for m in music_list]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/db/music/{music_id}")
async def get_music_by_id(music_id: str):
    """Get music by ID from database"""
    try:
        client = get_client()
        music = client.get_song_by_id(music_id)
        if music is None:
            raise HTTPException(status_code=404, detail="Music not found")
        return music.to_dict()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/api/db/music/{music_id}")
async def delete_music(music_id: str):
    """Delete music from database"""
    try:
        client = get_client()
        success = client.delete_song(music_id)
        if not success:
            raise HTTPException(status_code=404, detail="Music not found")
        return {"success": True}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/db/history")
async def get_history(limit: int = 50):
    """Get generation history"""
    try:
        client = get_client()
        return client.get_history(limit=limit)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/api/db/cleanup")
async def cleanup_old(days: int = 30):
    """Delete records older than specified days"""
    try:
        client = get_client()
        deleted = client.cleanup_old_records(days=days)
        return {"deleted": deleted}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


def main():
    """Run the server"""
    port = int(os.environ.get("PYTHON_SERVER_PORT", 8000))
    host = os.environ.get("PYTHON_SERVER_HOST", "0.0.0.0")

    print(f"\n{'='*50}")
    print(f"  MiniMax Music API Server")
    print(f"{'='*50}")
    print(f"  URL: http://{host}:{port}")
    print(f"  Docs: http://{host}:{port}/docs")
    print(f"  Database: {DB_PATH}")
    print(f"{'='*50}\n")

    uvicorn.run(
        "python_client.server:app",
        host=host,
        port=port,
        reload=True,
        log_level="info"
    )


if __name__ == "__main__":
    main()
