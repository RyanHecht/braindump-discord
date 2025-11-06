"""Audio recording from Discord voice channels."""
import asyncio
import logging
import wave
import io
import numpy as np
from collections import deque
import discord

logger = logging.getLogger(__name__)


class AudioSink(discord.sinks.Sink):
    """Custom audio sink for recording voice channel audio."""
    
    def __init__(self, callback=None):
        """
        Initialize the audio sink.
        
        Args:
            callback: Async function to call when audio data is ready.
        """
        super().__init__()
        self.audio_data = {}
        self.callback = callback
        self.buffer_size = 480000  # ~30 seconds at 48kHz stereo (48000 * 2 * 2 bytes * 30 / 4)
    
    def write(self, data, user):
        """
        Write audio data from a user.
        
        Args:
            data: Audio data bytes.
            user: Discord user object.
        """
        if user not in self.audio_data:
            self.audio_data[user] = deque(maxlen=self.buffer_size)
        
        self.audio_data[user].extend(data)
    
    def cleanup(self):
        """Clean up resources."""
        self.finished = True
        self.audio_data.clear()
    
    async def get_audio_data(self, user):
        """
        Get accumulated audio data for a user.
        
        Args:
            user: Discord user object.
        
        Returns:
            bytes: Audio data in PCM format.
        """
        if user in self.audio_data:
            data = bytes(self.audio_data[user])
            self.audio_data[user].clear()
            return data
        return b''


class AudioRecorder:
    """Manages audio recording from Discord voice channels."""
    
    def __init__(self, transcription_callback):
        """
        Initialize the audio recorder.
        
        Args:
            transcription_callback: Async function to call with audio data.
        """
        self.transcription_callback = transcription_callback
        self.sink = None
        self.voice_client = None
        self.recording_task = None
        self.is_recording = False
    
    async def start_recording(self, voice_client):
        """
        Start recording audio from the voice channel.
        
        Args:
            voice_client: Discord voice client connection.
        """
        self.voice_client = voice_client
        self.sink = AudioSink()
        self.is_recording = True
        
        # Start recording with the sink
        self.voice_client.start_recording(
            self.sink,
            self._recording_finished_callback,
            self.voice_client.channel
        )
        
        # Start processing loop
        self.recording_task = asyncio.create_task(self._process_audio_loop())
        logger.info("Started recording audio from voice channel")
    
    async def stop_recording(self):
        """Stop recording audio."""
        self.is_recording = False
        
        if self.recording_task:
            self.recording_task.cancel()
            try:
                await self.recording_task
            except asyncio.CancelledError:
                pass
        
        if self.voice_client and self.voice_client.is_connected():
            self.voice_client.stop_recording()
        
        logger.info("Stopped recording audio from voice channel")
    
    def _recording_finished_callback(self, sink, channel):
        """Callback when recording is finished."""
        logger.info("Recording finished callback triggered")
    
    async def _process_audio_loop(self):
        """Continuously process audio data from the sink."""
        try:
            while self.is_recording:
                await asyncio.sleep(30)  # Process every 30 seconds
                
                if not self.sink or not self.sink.audio_data:
                    continue
                
                # Process audio for each user
                for user, audio_queue in list(self.sink.audio_data.items()):
                    if len(audio_queue) < 48000:  # Less than 0.5 seconds of audio
                        continue
                    
                    # Get audio data
                    audio_bytes = bytes(audio_queue)
                    audio_queue.clear()
                    
                    if audio_bytes:
                        # Convert to format suitable for transcription
                        audio_data = self._convert_audio(audio_bytes)
                        
                        # Call transcription callback
                        if self.transcription_callback:
                            await self.transcription_callback(user, audio_data)
        
        except asyncio.CancelledError:
            logger.info("Audio processing loop cancelled")
            raise
        except Exception as e:
            logger.error(f"Error in audio processing loop: {e}")
    
    def _convert_audio(self, audio_bytes):
        """
        Convert Discord audio format to format suitable for transcription.
        
        Args:
            audio_bytes: Raw audio bytes from Discord (48kHz, stereo, 16-bit PCM).
        
        Returns:
            bytes: Audio data in 16kHz mono 16-bit PCM format.
        """
        try:
            # Discord provides 48kHz stereo 16-bit PCM
            # Convert to numpy array
            audio_array = np.frombuffer(audio_bytes, dtype=np.int16)
            
            # Convert stereo to mono by averaging channels
            if len(audio_array) % 2 == 0:
                audio_array = audio_array.reshape(-1, 2).mean(axis=1).astype(np.int16)
            
            # Downsample from 48kHz to 16kHz for Whisper
            # Using simple decimation with averaging to reduce aliasing
            # For production, consider using scipy.signal.resample for better quality
            window_size = 3
            if len(audio_array) >= window_size:
                # Average every 3 samples to reduce aliasing before downsampling
                padded_length = (len(audio_array) // window_size) * window_size
                audio_trimmed = audio_array[:padded_length]
                audio_reshaped = audio_trimmed.reshape(-1, window_size)
                audio_array = audio_reshaped.mean(axis=1).astype(np.int16)
            
            return audio_array.tobytes()
        
        except Exception as e:
            logger.error(f"Error converting audio: {e}")
            return audio_bytes
