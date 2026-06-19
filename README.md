# Discord Music Bot

A lightweight Discord music bot written in Python.

The bot supports YouTube search and playback, playlists, queue management, and voice channel controls.

---

## Features

- Play music from YouTube
- Playlist support
- Queue management
- Shuffle queue
- Pause and resume playback
- Stop playback
- Join and leave voice channels
- Queue display
- Automatic playback of queued songs

---

## Commands

| Command | Description |
|----------|-------------|
| `!join` | Join your voice channel |
| `!leave` | Disconnect from the voice channel |
| `!play <song>` | Search and play a song |
| `!pause` | Pause playback |
| `!resume` | Resume playback |
| `!stop` | Stop playback and clear the queue |
| `!queue` | Display the current queue |
| `!shuffle` | Shuffle the queue |
| `!clear` | Clear the queue |
| `!ping` | Check bot latency |

---

## Requirements

- Python 3.10+
- FFmpeg installed and available in PATH
- Discord Bot Token

---

## Installation

Clone the repository:

```bash
git clone https://github.com/YOUR_USERNAME/DiscordMusicBot.git
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the bot:

```bash
python main.py
```

---
## Environment Variables

Create a `.env` file in the project root based on `.env.example`.

Example:

```env
DISCORD_TOKEN=your_discord_token_here
SPOTIFY_CLIENT_ID=your_client_id
SPOTIFY_CLIENT_SECRET=your_client_secret
```

The `.env` file is ignored by Git and should never be committed to the repository.
---

## Technologies

- discord.py
- yt-dlp
- Spotipy
- FFmpeg
- asyncio

---

## Notes

FFmpeg must be installed on your system for audio playback.

The bot streams audio directly from YouTube without downloading files.

---

## Future Improvements

- Spotify playlist import
- Lyrics support
- Volume control
- Skip voting
- Loop mode
- Slash commands
- Web dashboard

---

## License

MIT License