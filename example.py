#!/usr/bin/env python3
"""
Example usage of the MiniMax Music API Client

Make sure the local API server is running before executing this script:
    npm run dev

Usage:
    python example.py
"""

import sys
import os

# Add the project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from python_client import MiniMaxClient, Database, GenerationRequest, Music
from python_client.models import LyricsRequest


def example_basic_generation():
    """Basic music generation example"""
    print("\n" + "=" * 50)
    print("Example 1: Basic Music Generation")
    print("=" * 50)

    client = MiniMaxClient(base_url="http://localhost:8000")

    # Generate instrumental music
    print("\nGenerating instrumental music...")
    music_list = client.generate(
        prompt="A relaxing jazz piece with saxophone and piano",
        make_instrumental=True
    )

    for music in music_list:
        print(f"\nGenerated Music:")
        print(f"  ID: {music.id}")
        print(f"  Title: {music.title}")
        print(f"  Status: {music.status}")
        print(f"  Duration: {music.duration}s")
        if music.audio_url:
            print(f"  Audio URL: {music.audio_url[:80]}...")

    return music_list


def example_lyrics_generation():
    """Generate lyrics example"""
    print("\n" + "=" * 50)
    print("Example 2: Lyrics Generation")
    print("=" * 50)

    client = MiniMaxClient(base_url="http://localhost:8000")

    print("\nGenerating lyrics...")
    lyrics = client.generate_lyrics(
        prompt="一首关于夏日海边浪漫约会的轻快流行歌曲",
        mode="write_full_song"
    )

    print(f"\nGenerated Lyrics:")
    print(f"  Song Title: {lyrics.song_title}")
    print(f"  Style Tags: {lyrics.style_tags}")
    print(f"  Status: {lyrics.status_code} - {lyrics.status_msg}")
    print(f"\n  Lyrics Content:")
    print("-" * 40)
    print(lyrics.lyrics[:500] + "..." if len(lyrics.lyrics) > 500 else lyrics.lyrics)
    print("-" * 40)

    return lyrics


def example_generate_with_lyrics():
    """Generate music with custom lyrics"""
    print("\n" + "=" * 50)
    print("Example 3: Generate Music with Custom Lyrics")
    print("=" * 50)

    client = MiniMaxClient(base_url="http://localhost:8000")

    custom_lyrics = """[Intro]
(Ooh-ooh-ooh)

[Verse 1]
阳光洒满海面
你我漫步在沙滩
浪花拍打着脚边
留下我们的足迹

[Pre-Chorus]
微风轻轻吹过
心跳加速不停

[Chorus]
这是我们的夏日
永远铭记的瞬间
海风带不走
这份甜蜜的爱
"""

    print("\nGenerating music with custom lyrics...")
    music_list = client.generate_with_lyrics(
        prompt="轻快流行,浪漫,夏日海边",
        lyrics=custom_lyrics,
        tags="Pop, Summer, Romance",
        title="夏日的约定"
    )

    for music in music_list:
        print(f"\nGenerated Music:")
        print(f"  ID: {music.id}")
        print(f"  Title: {music.title}")
        print(f"  Status: {music.status}")
        if music.audio_url:
            print(f"  Audio URL: {music.audio_url[:80]}...")

    return music_list


def example_database_operations():
    """Database operations example"""
    print("\n" + "=" * 50)
    print("Example 4: Database Operations")
    print("=" * 50)

    # Initialize database
    db = Database("example_music.db")

    # Create client with database
    client = MiniMaxClient(base_url="http://localhost:3000", db=db)

    # Generate a song and save to database
    print("\nGenerating and saving to database...")
    music_list = client.generate(
        prompt="A happy electronic dance music track",
        make_instrumental=True
    )

    # Retrieve from database
    print("\nRetrieving all music from database:")
    all_music = client.get_all_music()
    for m in all_music:
        print(f"  - {m.title} (ID: {m.id[:20]}... Status: {m.status})")

    # Get generation history
    print("\nGeneration History:")
    history = client.get_history(limit=10)
    for h in history:
        print(f"  - Type: {h['generation_type']}, Model: {h['model']}, At: {h['created_at']}")

    # Cleanup
    print("\nCleaning up old records (older than 30 days)...")
    deleted = client.cleanup_old_records(days=30)
    print(f"  Deleted {deleted} old records")

    # Close database connection by deleting
    del db
    # Remove the example database
    if os.path.exists("example_music.db"):
        os.remove("example_music.db")
        print("  Removed example database file")

    return all_music


def example_check_limit():
    """Check API limit example"""
    print("\n" + "=" * 50)
    print("Example 5: Check API Limit")
    print("=" * 50)

    client = MiniMaxClient(base_url="http://localhost:8000")

    print("\nFetching API limit info...")
    limit_info = client.get_limit()
    print(f"\nLimit Info:")
    for key, value in limit_info.items():
        print(f"  {key}: {value}")


def main():
    """Run all examples"""
    print("\n" + "#" * 60)
    print("# MiniMax Music API Client - Usage Examples")
    print("#" * 60)

    # Check if server is running
    print("\nNote: Make sure the API server is running on http://localhost:3000")
    print("Start it with: npm run dev\n")

    try:
        # Run examples (some may fail if API is not available)
        try:
            example_basic_generation()
        except Exception as e:
            print(f"\nExample 1 skipped/failed: {e}")

        try:
            example_lyrics_generation()
        except Exception as e:
            print(f"\nExample 2 skipped/failed: {e}")

        try:
            example_generate_with_lyrics()
        except Exception as e:
            print(f"\nExample 3 skipped/failed: {e}")

        try:
            example_database_operations()
        except Exception as e:
            print(f"\nExample 4 skipped/failed: {e}")

        try:
            example_check_limit()
        except Exception as e:
            print(f"\nExample 5 skipped/failed: {e}")

    except KeyboardInterrupt:
        print("\n\nExamples interrupted by user")

    print("\n" + "#" * 60)
    print("# Examples Completed")
    print("#" * 60)


if __name__ == "__main__":
    main()
