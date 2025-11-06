# Getting Started with Brain-dump Bot

This guide will help you set up and run the brain-dump Discord bot.

## Quick Start

### Step 1: Create a Discord Bot

1. Go to [Discord Developer Portal](https://discord.com/developers/applications)
2. Click "New Application"
3. Give it a name (e.g., "Brain-dump Bot")
4. Go to "Bot" section
5. Click "Add Bot"
6. Under "Token", click "Copy" to get your bot token
7. Enable these Privileged Gateway Intents:
   - Server Members Intent
   - Message Content Intent
   - Voice States Intent

### Step 2: Invite Bot to Your Server

1. Go to "OAuth2" → "URL Generator"
2. Select scopes:
   - `bot`
   - `applications.commands`
3. Select bot permissions:
   - Connect
   - Speak
   - Use Voice Activity
   - Read Messages/View Channels
   - Send Messages
4. Copy the generated URL and open it in your browser
5. Select your server and authorize

### Step 3: Get Voice Channel ID

1. Enable Developer Mode in Discord:
   - User Settings → Advanced → Developer Mode
2. Right-click on your voice channel
3. Click "Copy ID"

### Step 4: Create GitHub Personal Access Token

1. Go to GitHub Settings → Developer settings → Personal access tokens → Tokens (classic)
2. Click "Generate new token (classic)"
3. Give it a name (e.g., "Brain-dump Bot")
4. Select scopes:
   - `repo` (Full control of private repositories)
5. Click "Generate token"
6. Copy the token immediately (you won't see it again)

### Step 5: Prepare GitHub Repository

1. Create or use an existing repository
2. Create a file named `jargon.txt` with your domain-specific terms:
   ```
   API
   Kubernetes
   microservices
   ```
3. The bot will automatically create a `transcripts/` directory

### Step 6: Configure the Bot

1. Clone this repository:
   ```bash
   git clone https://github.com/RyanHecht/braindump-discord.git
   cd braindump-discord
   ```

2. Copy the example environment file:
   ```bash
   cp .env.example .env
   ```

3. Edit `.env` with your values:
   ```env
   DISCORD_TOKEN=your_discord_bot_token
   VOICE_CHANNEL_ID=123456789012345678
   GITHUB_TOKEN=ghp_your_token_here
   GITHUB_REPO=yourusername/yourrepo
   WHISPER_MODEL=base
   ```

### Step 7: Install Dependencies

#### Option A: Using the Setup Script (Linux/Mac)

```bash
chmod +x setup.sh
./setup.sh
source venv/bin/activate
```

#### Option B: Manual Installation

```bash
# Install FFmpeg
# Ubuntu/Debian:
sudo apt install ffmpeg

# MacOS:
brew install ffmpeg

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install Python packages
pip install -r requirements.txt
```

#### Option C: Using Docker

```bash
docker-compose up -d
```

### Step 8: Run the Bot

```bash
python bot.py
```

You should see:
```
Logged in as Brain-dump Bot#1234 (ID: ...)
Connected to voice channel: General
Started recording audio from voice channel
```

## Using the Bot

### Commands

Once the bot is running and connected:

- `!status` - Check if the bot is working
- `!connect` - Manually connect to your voice channel
- `!disconnect` - Disconnect and save transcriptions
- `!refresh_jargon` - Reload jargon from GitHub
- `!help_braindump` - Show help message

### Transcription Flow

1. Speak in the voice channel
2. Bot transcribes speech every 30 seconds
3. Transcriptions are automatically saved to GitHub
4. Check your repository's `transcripts/` folder

## Troubleshooting

### Bot doesn't start

**Error: Configuration error**
- Check your `.env` file has all required values
- Verify tokens are correct and not expired

**Error: FFmpeg not found**
- Install FFmpeg (see installation instructions above)

### Bot connects but doesn't transcribe

**No transcriptions appearing:**
- Check the console for errors
- Verify you have enough disk space for the Whisper model
- Try a smaller model (`tiny` or `base`)

**Poor transcription quality:**
- Use a larger model (`medium` or `large-v3`)
- Add more jargon terms to `jargon.txt`
- Ensure good audio quality (reduce background noise)

### GitHub integration issues

**Error: Repository not found**
- Verify `GITHUB_REPO` format: `username/repository`
- Check your GitHub token has `repo` scope
- Ensure the repository exists

**Error: jargon.txt not found**
- Create `jargon.txt` in the root of your repository
- Or change `JARGON_FILE_PATH` in `.env`

## Best Practices

### Audio Quality
- Use a good microphone
- Reduce background noise
- Speak clearly
- Avoid crosstalk

### Jargon Dictionary
- Add technical terms specific to your domain
- Include acronyms (API, REST, CI/CD)
- Add proper nouns (product names, technologies)
- Keep it updated as your vocabulary grows

### Model Selection
- **Development/Testing**: `tiny` or `base` (fast, good enough)
- **Production**: `small` or `medium` (balanced)
- **High Accuracy**: `large-v3` (slow but best results)

### Resource Management
- Larger models require more RAM
- Consider using OpenAI API for better performance
- Monitor disk space for transcription storage

## Advanced Configuration

### Using OpenAI API

If you want faster, more accurate transcriptions without local computation:

1. Get OpenAI API key from [OpenAI Platform](https://platform.openai.com/)
2. Add to `.env`:
   ```env
   OPENAI_API_KEY=sk-...
   USE_OPENAI=true
   ```

### Custom Transcription Settings

Edit `config.py` to adjust:
- `CHUNK_DURATION`: How often to transcribe (default: 30 seconds)
- `SILENCE_THRESHOLD`: Minimum silence duration (default: 500ms)
- `SAMPLE_RATE`: Audio sample rate (default: 16000 Hz)

### Running as a Service (Linux)

Create `/etc/systemd/system/braindump-bot.service`:

```ini
[Unit]
Description=Brain-dump Discord Bot
After=network.target

[Service]
Type=simple
User=your_user
WorkingDirectory=/path/to/braindump-discord
ExecStart=/path/to/braindump-discord/venv/bin/python bot.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Then:
```bash
sudo systemctl daemon-reload
sudo systemctl enable braindump-bot
sudo systemctl start braindump-bot
```

## Next Steps

- Explore the transcriptions in your GitHub repository
- Process transcriptions with AI agents or scripts
- Integrate with your workflow tools
- Customize the bot for your specific needs

## Getting Help

- Check the [README.md](README.md) for detailed documentation
- Review logs in the console for error messages
- Open an issue on GitHub for bugs or feature requests
