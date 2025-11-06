"""Main Discord bot for brain-dump transcription."""
import asyncio
import logging
import discord
from discord.ext import commands
from config import Config
from github_manager import GitHubManager
from transcriber import Transcriber, OpenAITranscriber
from audio_recorder import AudioRecorder

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class BraindumpBot(commands.Bot):
    """Discord bot for recording and transcribing brain-dumps."""
    
    def __init__(self):
        """Initialize the bot."""
        intents = discord.Intents.default()
        intents.message_content = True
        intents.voice_states = True
        intents.guilds = True
        
        super().__init__(
            command_prefix='!',
            intents=intents,
            description='Brain-dump transcription bot'
        )
        
        self.github_manager = None
        self.transcriber = None
        self.audio_recorder = None
        self.voice_client = None
        self.transcription_buffer = {}
    
    async def setup_hook(self):
        """Set up the bot before it starts."""
        # Initialize GitHub manager
        self.github_manager = GitHubManager()
        
        # Fetch jargon dictionary
        jargon_terms = self.github_manager.fetch_jargon_dictionary()
        
        # Initialize transcriber
        if Config.USE_OPENAI and Config.OPENAI_API_KEY:
            logger.info("Using OpenAI Whisper API for transcription")
            self.transcriber = OpenAITranscriber(
                Config.OPENAI_API_KEY,
                jargon_terms
            )
        else:
            logger.info(f"Using local Whisper model: {Config.WHISPER_MODEL}")
            self.transcriber = Transcriber(
                Config.WHISPER_MODEL,
                jargon_terms
            )
        
        # Initialize audio recorder
        self.audio_recorder = AudioRecorder(self.process_transcription)
        
        logger.info("Bot setup completed")
    
    async def on_ready(self):
        """Called when the bot is ready."""
        logger.info(f'Logged in as {self.user} (ID: {self.user.id})')
        logger.info('------')
        
        # Auto-connect to voice channel if configured
        if Config.VOICE_CHANNEL_ID:
            await self.connect_to_voice_channel()
    
    async def connect_to_voice_channel(self):
        """Connect to the configured voice channel."""
        try:
            channel = self.get_channel(Config.VOICE_CHANNEL_ID)
            
            if not channel:
                logger.error(f"Voice channel {Config.VOICE_CHANNEL_ID} not found")
                return
            
            if not isinstance(channel, discord.VoiceChannel):
                logger.error(f"Channel {Config.VOICE_CHANNEL_ID} is not a voice channel")
                return
            
            # Connect to voice channel
            self.voice_client = await channel.connect()
            logger.info(f"Connected to voice channel: {channel.name}")
            
            # Start recording
            await self.audio_recorder.start_recording(self.voice_client)
            
        except Exception as e:
            logger.error(f"Error connecting to voice channel: {e}")
    
    async def process_transcription(self, user, audio_data):
        """
        Process audio data and transcribe it.
        
        Args:
            user: Discord user who spoke.
            audio_data: Audio data in PCM format.
        """
        try:
            logger.info(f"Processing audio from user: {user.name}")
            
            # Transcribe audio
            text = self.transcriber.transcribe(audio_data)
            
            if not text:
                logger.debug("No transcription generated (possibly silence)")
                return
            
            logger.info(f"Transcribed text: {text[:100]}...")
            
            # Accumulate transcription for this user
            if user.id not in self.transcription_buffer:
                self.transcription_buffer[user.id] = {
                    'user': user,
                    'segments': []
                }
            
            self.transcription_buffer[user.id]['segments'].append(text)
            
            # If we have multiple segments, consider saving
            # For now, save each segment individually to avoid data loss
            await self.save_transcription(user)
            
        except Exception as e:
            logger.error(f"Error processing transcription: {e}")
    
    async def save_transcription(self, user):
        """
        Save accumulated transcription to GitHub.
        
        Args:
            user: Discord user.
        """
        try:
            if user.id not in self.transcription_buffer:
                return
            
            buffer = self.transcription_buffer[user.id]
            
            if not buffer['segments']:
                return
            
            # Combine segments
            full_text = '\n\n'.join(buffer['segments'])
            
            # Create metadata
            # Use display_name for better compatibility with Discord's username system
            user_display = user.display_name if hasattr(user, 'display_name') else user.name
            metadata = {
                'User': user_display,
                'User ID': str(user.id),
                'Segments': len(buffer['segments'])
            }
            
            # Store in GitHub
            filepath = self.github_manager.store_transcription(full_text, metadata)
            logger.info(f"Saved transcription to GitHub: {filepath}")
            
            # Clear buffer after saving
            self.transcription_buffer[user.id]['segments'] = []
            
        except Exception as e:
            logger.error(f"Error saving transcription: {e}")
    
    async def on_voice_state_update(self, member, before, after):
        """Handle voice state updates."""
        # If someone leaves the channel, save their transcription
        if before.channel and not after.channel:
            if member.id in self.transcription_buffer:
                await self.save_transcription(member)


# Define bot commands
bot = BraindumpBot()


@bot.command(name='connect')
async def connect(ctx):
    """Connect the bot to your current voice channel."""
    if not ctx.author.voice:
        await ctx.send("You need to be in a voice channel!")
        return
    
    channel = ctx.author.voice.channel
    
    if bot.voice_client and bot.voice_client.is_connected():
        await bot.voice_client.move_to(channel)
    else:
        bot.voice_client = await channel.connect()
        await bot.audio_recorder.start_recording(bot.voice_client)
    
    await ctx.send(f"Connected to {channel.name} and started recording!")


@bot.command(name='disconnect')
async def disconnect(ctx):
    """Disconnect the bot from voice channel."""
    if bot.voice_client and bot.voice_client.is_connected():
        # Save all pending transcriptions
        for user_id in list(bot.transcription_buffer.keys()):
            user = bot.transcription_buffer[user_id]['user']
            await bot.save_transcription(user)
        
        await bot.audio_recorder.stop_recording()
        await bot.voice_client.disconnect()
        bot.voice_client = None
        await ctx.send("Disconnected and saved all transcriptions!")
    else:
        await ctx.send("Not connected to a voice channel!")


@bot.command(name='refresh_jargon')
async def refresh_jargon(ctx):
    """Refresh the jargon dictionary from GitHub."""
    try:
        jargon_terms = bot.github_manager.refresh_jargon()
        bot.transcriber.update_jargon(jargon_terms)
        await ctx.send(f"Refreshed jargon dictionary with {len(jargon_terms)} terms!")
    except Exception as e:
        await ctx.send(f"Error refreshing jargon: {e}")


@bot.command(name='status')
async def status(ctx):
    """Show bot status."""
    status_msg = "**Bot Status**\n\n"
    
    if bot.voice_client and bot.voice_client.is_connected():
        status_msg += f"✅ Connected to: {bot.voice_client.channel.name}\n"
        status_msg += f"✅ Recording: {'Yes' if bot.audio_recorder.is_recording else 'No'}\n"
    else:
        status_msg += "❌ Not connected to voice channel\n"
    
    status_msg += f"\n📚 Jargon terms loaded: {len(bot.transcriber.jargon_terms)}\n"
    status_msg += f"📝 Active transcription buffers: {len(bot.transcription_buffer)}\n"
    status_msg += f"🤖 Model: {Config.WHISPER_MODEL}\n"
    
    await ctx.send(status_msg)


@bot.command(name='help_braindump')
async def help_braindump(ctx):
    """Show help information."""
    help_msg = """
**Brain-dump Bot Commands**

`!connect` - Connect bot to your current voice channel
`!disconnect` - Disconnect bot and save all transcriptions
`!refresh_jargon` - Refresh jargon dictionary from GitHub
`!status` - Show bot status
`!help_braindump` - Show this help message

**How it works:**
1. Bot connects to a voice channel
2. Continuously listens to conversations
3. Transcribes speech in real-time using Whisper
4. Uses custom jargon dictionary from GitHub for better accuracy
5. Saves transcriptions to GitHub repository automatically
"""
    await ctx.send(help_msg)


def main():
    """Main entry point."""
    try:
        # Validate configuration
        Config.validate()
        
        # Run the bot
        bot.run(Config.DISCORD_TOKEN)
    
    except ValueError as e:
        logger.error(f"Configuration error: {e}")
        logger.error("Please check your .env file and ensure all required variables are set.")
    except Exception as e:
        logger.error(f"Error running bot: {e}")


if __name__ == '__main__':
    main()
