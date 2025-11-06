# Brain-dump Discord Bot

A Discord bot that facilitates brain-dumps by persistently listening in voice channels and transcribing conversations in real-time. The bot uses speech-to-text models that support fine-tuning with custom jargon dictionaries sourced from GitHub, and stores all transcriptions back to the same GitHub repository for further processing.

## Features

- 🎤 **Persistent Voice Channel Listening**: Connects to Discord voice channels and continuously records audio
- 📝 **Real-time Transcription**: Uses Whisper AI models to transcribe speech to text
- 📚 **Custom Jargon Dictionary**: Improves transcription accuracy using domain-specific terms from your GitHub repository
- 💾 **Automatic GitHub Storage**: Stores transcriptions as markdown files in your GitHub repository
- 🔄 **Dynamic Updates**: Refresh jargon dictionary without restarting the bot
- 🎯 **User-specific Tracking**: Tracks and saves transcriptions per user

## Architecture

```
┌─────────────────┐
│  Discord Voice  │
│    Channel      │
└────────┬────────┘
         │ Audio Stream
         ▼
┌─────────────────┐
│  Audio Recorder │
│   (Discord.py)  │
└────────┬────────┘
         │ PCM Audio
         ▼
┌─────────────────┐     ┌──────────────┐
│   Transcriber   │────▶│ Whisper Model│
│  (Faster-Whisper│     │   or OpenAI  │
│   or OpenAI API)│     └──────────────┘
└────────┬────────┘
         │ Text
         ▼
┌─────────────────┐     ┌──────────────┐
│ GitHub Manager  │────▶│  GitHub Repo │
│                 │     │  - jargon.txt│
│                 │     │  - transcripts/│
└─────────────────┘     └──────────────┘
```

## Prerequisites

- Python 3.8 or higher
- Discord Bot Token ([Create a bot](https://discord.com/developers/applications))
- GitHub Personal Access Token with repo permissions
- FFmpeg (for audio processing)

## Installation

### 1. Clone the Repository

```bash
git clone https://github.com/RyanHecht/braindump-discord.git
cd braindump-discord
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Install FFmpeg

**Ubuntu/Debian:**
```bash
sudo apt update
sudo apt install ffmpeg
```

**MacOS:**
```bash
brew install ffmpeg
```

**Windows:**
Download from [ffmpeg.org](https://ffmpeg.org/download.html)

### 4. Configure Environment Variables

Copy the example environment file and edit it with your credentials:

```bash
cp .env.example .env
```

Edit `.env` with your configuration:

```env
# Discord Bot Configuration
DISCORD_TOKEN=your_discord_bot_token_here
VOICE_CHANNEL_ID=your_voice_channel_id_here

# GitHub Configuration
GITHUB_TOKEN=your_github_personal_access_token_here
GITHUB_REPO=username/repository
JARGON_FILE_PATH=jargon.txt
TRANSCRIPTS_DIR=transcripts

# Transcription Configuration
WHISPER_MODEL=base
# Options: tiny, base, small, medium, large-v2, large-v3

# Optional: OpenAI API for enhanced transcription
OPENAI_API_KEY=your_openai_api_key_here
USE_OPENAI=false
```

### 5. Set Up GitHub Repository

Create a file named `jargon.txt` in your GitHub repository with domain-specific terms (one per line):

```
kubernetes
microservices
API gateway
machine learning
neural network
```

The bot will create a `transcripts/` directory automatically when storing transcriptions.

## Usage

### Starting the Bot

```bash
python bot.py
```

The bot will automatically connect to the configured voice channel and start recording.

### Bot Commands

- `!connect` - Connect the bot to your current voice channel
- `!disconnect` - Disconnect the bot and save all pending transcriptions
- `!refresh_jargon` - Reload the jargon dictionary from GitHub
- `!status` - Display current bot status
- `!help_braindump` - Show help information

### How It Works

1. **Voice Channel Connection**: The bot connects to the specified Discord voice channel
2. **Audio Recording**: Continuously captures audio from all users in the channel
3. **Transcription**: Every 30 seconds, audio is processed and transcribed using Whisper
4. **Jargon Enhancement**: Custom jargon terms are used to improve transcription accuracy
5. **Storage**: Transcriptions are automatically saved to your GitHub repository as markdown files

### Transcription Output

Transcriptions are saved in the `transcripts/` directory with timestamps:

```
transcripts/
├── 20250106_143022.md
├── 20250106_145130.md
└── 20250106_151245.md
```

Each file contains:
- Timestamp
- User metadata
- Full transcription text

## Configuration Options

### Whisper Models

Choose a model based on your needs:

| Model | Size | Speed | Accuracy | Use Case |
|-------|------|-------|----------|----------|
| `tiny` | 39M | Fastest | Good | Quick testing |
| `base` | 74M | Fast | Better | Default option |
| `small` | 244M | Medium | Good | Balanced |
| `medium` | 769M | Slow | Very Good | High accuracy |
| `large-v3` | 1550M | Slowest | Best | Maximum accuracy |

### OpenAI API vs Local Whisper

**Local Whisper (faster-whisper):**
- ✅ Free
- ✅ No API calls
- ✅ Complete privacy
- ❌ Requires computational resources

**OpenAI API:**
- ✅ No local computation
- ✅ Highly optimized
- ❌ Costs money per minute
- ❌ Requires internet

## Project Structure

```
braindump-discord/
├── bot.py                 # Main bot application
├── config.py              # Configuration management
├── audio_recorder.py      # Discord audio recording
├── transcriber.py         # Speech-to-text transcription
├── github_manager.py      # GitHub integration
├── requirements.txt       # Python dependencies
├── .env.example          # Example environment file
├── .gitignore            # Git ignore rules
└── README.md             # This file
```

## Development

### Adding Custom Jargon

Edit `jargon.txt` in your GitHub repository:

```
term1
term2
technical-term
```

Then refresh in Discord:
```
!refresh_jargon
```

### Testing

The bot logs all activities. Check the console output for debugging:

```
2025-01-06 14:30:22 - __main__ - INFO - Logged in as BraindumpBot#1234
2025-01-06 14:30:25 - __main__ - INFO - Connected to voice channel: General
2025-01-06 14:30:25 - audio_recorder - INFO - Started recording audio
```

## Troubleshooting

### Bot doesn't connect to voice channel

1. Ensure the bot has proper permissions in Discord
2. Check that `VOICE_CHANNEL_ID` is correct
3. Verify the bot is in the same server as the channel

### Transcription is inaccurate

1. Try a larger Whisper model (`medium` or `large-v3`)
2. Add more jargon terms to `jargon.txt`
3. Consider using OpenAI API for better accuracy

### GitHub integration fails

1. Verify your `GITHUB_TOKEN` has repo permissions
2. Check that `GITHUB_REPO` format is correct (`username/repo`)
3. Ensure `jargon.txt` exists in the repository

### Audio quality issues

1. Check FFmpeg installation: `ffmpeg -version`
2. Ensure users have good microphones
3. Reduce background noise in voice channel

## Security Considerations

- Never commit `.env` file to version control
- Keep your Discord token and GitHub token secure
- Use environment variables for sensitive data
- Review GitHub repository permissions

## Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

This project is open source and available under the MIT License.

## Support

For issues, questions, or contributions, please open an issue on GitHub.

## Acknowledgments

- [Discord.py](https://github.com/Rapptz/discord.py) - Discord API wrapper
- [Faster-Whisper](https://github.com/guillaumekln/faster-whisper) - Efficient Whisper implementation
- [OpenAI Whisper](https://github.com/openai/whisper) - Speech recognition model
- [PyGithub](https://github.com/PyGithub/PyGithub) - GitHub API wrapper