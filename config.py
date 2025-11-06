"""Configuration management for the braindump Discord bot."""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """Configuration class for the bot."""
    
    # Discord Configuration
    DISCORD_TOKEN = os.getenv('DISCORD_TOKEN')
    VOICE_CHANNEL_ID = int(os.getenv('VOICE_CHANNEL_ID', 0))
    
    # GitHub Configuration
    GITHUB_TOKEN = os.getenv('GITHUB_TOKEN')
    GITHUB_REPO = os.getenv('GITHUB_REPO')
    JARGON_FILE_PATH = os.getenv('JARGON_FILE_PATH', 'jargon.txt')
    TRANSCRIPTS_DIR = os.getenv('TRANSCRIPTS_DIR', 'transcripts')
    
    # Transcription Configuration
    WHISPER_MODEL = os.getenv('WHISPER_MODEL', 'base')
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
    USE_OPENAI = os.getenv('USE_OPENAI', 'false').lower() == 'true'
    
    # Audio Configuration
    SAMPLE_RATE = 16000
    CHUNK_DURATION = 30  # seconds
    SILENCE_THRESHOLD = 500  # milliseconds
    
    @classmethod
    def validate(cls):
        """Validate that required configuration is present."""
        errors = []
        
        if not cls.DISCORD_TOKEN:
            errors.append("DISCORD_TOKEN is required")
        if not cls.VOICE_CHANNEL_ID:
            errors.append("VOICE_CHANNEL_ID is required")
        if not cls.GITHUB_TOKEN:
            errors.append("GITHUB_TOKEN is required")
        if not cls.GITHUB_REPO:
            errors.append("GITHUB_REPO is required")
        
        if errors:
            raise ValueError(f"Configuration errors: {', '.join(errors)}")
        
        return True
