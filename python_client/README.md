# MiniMax Music API Python Client

Python 客户端库，用于与本地 MiniMax Music API 服务交互。

## 架构

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   Python Client │────▶│  Python Server  │────▶│  Next.js API    │
│   (client.py)   │     │   (server.py)   │     │  (port 3000)    │
│   (port 8000)   │◀────│                 │◀────│                 │
└─────────────────┘     └─────────────────┘     └─────────────────┘
        │                        │
        │                        │
        ▼                        ▼
   ┌─────────────────────────────────┐
   │         SQLite Database         │
   │      (minimax_music.db)         │
   └─────────────────────────────────┘
```

## 安装

```bash
pip install -r python_client/requirements.txt
npm install
```

## 启动服务

### 一键启动（推荐）
```bash
npm run dev
```
这会同时启动：
- Next.js API 服务 (http://localhost:3000)
- Python API 服务器 (http://localhost:8000)

### 单独启动
```bash
# 只启动 Next.js
npm run dev:next-only

# 只启动 Python 服务
npm run dev:python-only
```

## 快速开始

```python
from python_client import MiniMaxClient

# 创建客户端（默认连接 http://localhost:8000）
client = MiniMaxClient()

# 生成音乐
music = client.generate("一首欢快的流行歌曲")
print(music[0].audio_url)
```

## Python API 服务端点

启动 Python 服务后，访问 http://localhost:8000/docs 查看完整的 API 文档。

| 端点 | 方法 | 说明 |
|------|------|------|
| `/api/generate` | POST | 生成音乐 |
| `/api/custom_generate` | POST | 自定义参数生成音乐 |
| `/api/generate_lyrics` | POST | 生成歌词 |
| `/api/get` | GET | 获取音乐信息 |
| `/api/get_limit` | GET | 获取 API 配额 |
| `/api/db/music` | GET | 获取所有本地保存的音乐 |
| `/api/db/history` | GET | 获取生成历史 |
| `/api/db/cleanup` | DELETE | 清理旧记录 |

## 使用示例

### 基本音乐生成

```python
from python_client import MiniMaxClient

client = MiniMaxClient()

# 简单的音乐生成
music_list = client.generate(
    prompt="A relaxing jazz piece with saxophone",
    make_instrumental=True  # 生成器乐
)
```

### 生成歌词

```python
# 生成歌词
lyrics = client.generate_lyrics(
    prompt="一首关于夏日海边浪漫约会的流行歌曲",
    mode="write_full_song"  # 或 "edit" 用于编辑/续写
)

print(f"歌名: {lyrics.song_title}")
print(f"风格: {lyrics.style_tags}")
print(lyrics.lyrics)
```

### 使用自定义歌词生成音乐

```python
custom_lyrics = """[Verse 1]
阳光洒满海面
你我漫步在沙滩

[Chorus]
这是我们的夏日
永远铭记的瞬间
"""

music = client.generate_with_lyrics(
    prompt="轻快流行,浪漫,夏日海边",
    lyrics=custom_lyrics,
    tags="Pop, Summer",
    title="夏日的约定"
)
```

### 数据库操作

```python
from python_client import MiniMaxClient, Database

# 客户端会自动创建数据库
client = MiniMaxClient()

# 生成音乐（自动保存到数据库）
music = client.generate("一首欢快的歌曲")

# 获取所有保存的音乐
all_music = client.get_all_music()

# 获取生成历史
history = client.get_history()

# 清理旧记录（保留30天）
client.cleanup_old_records(days=30)
```

## 环境变量

### Python 服务端
```bash
MINIMAX_API_KEY=your_api_key        # MiniMax API 密钥
NEXTJS_URL=http://localhost:3000    # Next.js API 地址
PYTHON_SERVER_PORT=8000             # Python 服务端口
MINIMAX_DB_PATH=minimax_music.db   # 数据库路径
```

### Python 客户端
```python
client = MiniMaxClient(
    base_url="http://localhost:8000"  # Python 服务地址
)
```

## API 参考

### MiniMaxClient

| 方法 | 说明 |
|------|------|
| `generate(prompt, model, make_instrumental, wait_audio)` | 生成音乐 |
| `generate_music(request)` | 使用 GenerationRequest 生成音乐 |
| `generate_with_lyrics(prompt, lyrics, ...)` | 使用自定义歌词生成音乐 |
| `generate_lyrics(prompt, mode, title)` | 生成歌词 |
| `get_music(music_ids)` | 获取音乐信息 |
| `get_all_music(limit)` | 从本地数据库获取所有音乐 |
| `get_song_by_id(music_id)` | 根据ID获取单首音乐 |
| `delete_song(music_id)` | 删除音乐 |
| `get_limit()` | 获取API配额信息 |
| `get_history(limit)` | 获取生成历史 |
| `cleanup_old_records(days)` | 清理旧记录 |

## 数据库表结构

### music 表
- `id` - 音乐ID (主键)
- `title` - 歌曲标题
- `audio_url` - 音频URL
- `lyric` - 歌词
- `prompt` - 生成提示词
- `tags` - 风格标签
- `status` - 状态 (pending/completed/failed)
- `model_name` - 使用的模型
- `duration` - 时长
- `created_at` - 创建时间

### lyrics 表
- `id` - 歌词ID (主键)
- `song_title` - 歌曲标题
- `style_tags` - 风格标签
- `lyrics` - 歌词内容
- `prompt` - 生成提示词
- `status_code` - 状态码
- `status_msg` - 状态信息
- `created_at` - 创建时间

### generation_history 表
- `id` - 记录ID (主键)
- `music_id` - 关联音乐ID
- `lyrics_id` - 关联歌词ID
- `generation_type` - 生成类型 (music/lyrics)
- `model` - 使用的模型
- `request_data` - 请求数据 (JSON)
- `created_at` - 创建时间
