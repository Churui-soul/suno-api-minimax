# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is an API service that wraps [MiniMax](https://platform.minimaxi.com) music generation APIs. It provides REST endpoints to generate music and lyrics, with an OpenAI-compatible `/v1/chat/completions` endpoint.

## Architecture

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   Python Client │────▶│  Python Server  │────▶│  Next.js API    │
│   (client.py)   │     │   (server.py)   │     │  (port 3000)    │
│   (port 8000)   │◀────│                 │◀────│                 │
└─────────────────┘     └─────────────────┘     └─────────────────┘
```

## Commands

```bash
# Install dependencies
npm install
pip install -r python_client/requirements.txt

# Start all services (Next.js + Python server)
npm run dev

# Start individual services
npm run dev:next-only   # Next.js only (port 3000)
npm run dev:python-only  # Python server only (port 8000)

# Build and run
npm run build
npm run start
npm run lint
```

## Services

### Next.js API (port 3000)
Handles MiniMax API calls directly from web clients.

### Python Server (port 8000)
FastAPI server that wraps the Next.js API for Python clients. Provides database persistence and additional endpoints.

## Environment Variables

### .env (Next.js)
```bash
MINIMAX_API_KEY=your_api_key
```

### Python Server Environment Variables
```bash
MINIMAX_API_KEY=your_api_key        # MiniMax API key
NEXTJS_URL=http://localhost:3000    # Next.js API URL
PYTHON_SERVER_PORT=8000            # Python server port
MINIMAX_DB_PATH=minimax_music.db   # SQLite database path
```

## API Endpoints

### Next.js API Routes (`src/app/api/`)

- `/api/generate` - Generate music from prompt
- `/api/custom_generate` - Custom mode with lyrics, tags, title
- `/api/generate_lyrics` - Generate lyrics
- `/api/get_limit` - Get quota info

### Python Server Endpoints

- `POST /api/generate` - Generate music
- `POST /api/custom_generate` - Custom music generation
- `POST /api/generate_lyrics` - Generate lyrics
- `GET /api/get` - Get music by IDs
- `GET /api/get_limit` - Get API limit
- `GET /api/db/music` - Get all music from database
- `GET /api/db/history` - Get generation history
- `DELETE /api/db/cleanup` - Cleanup old records

## Important Notes

- **No tests exist** - This project has no test suite
- **Server-side only** - All API logic runs on server; API key never exposed to client
- **Instance caching** - MiniMaxApi instances are cached by API key
- **Synchronous generation** - MiniMax music generation is synchronous
