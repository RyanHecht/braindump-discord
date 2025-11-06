"""Speech-to-text transcription using Whisper models."""
import logging
import io
import wave
import tempfile
from pathlib import Path
import numpy as np

logger = logging.getLogger(__name__)


class Transcriber:
    """Handles speech-to-text transcription."""
    
    def __init__(self, model_name='base', jargon_terms=None):
        """
        Initialize the transcriber.
        
        Args:
            model_name (str): Whisper model to use (tiny, base, small, medium, large-v2, large-v3).
            jargon_terms (list): List of jargon terms for improved recognition.
        """
        self.model_name = model_name
        self.jargon_terms = jargon_terms or []
        self.model = None
        self._load_model()
    
    def _load_model(self):
        """Load the Whisper model."""
        try:
            from faster_whisper import WhisperModel
            
            # Use CPU for compatibility, can be changed to 'cuda' if GPU available
            self.model = WhisperModel(self.model_name, device="cpu", compute_type="int8")
            logger.info(f"Loaded Whisper model: {self.model_name}")
        
        except Exception as e:
            logger.error(f"Error loading Whisper model: {e}")
            raise
    
    def update_jargon(self, jargon_terms):
        """
        Update the jargon dictionary.
        
        Args:
            jargon_terms (list): List of jargon terms.
        """
        self.jargon_terms = jargon_terms
        logger.info(f"Updated jargon dictionary with {len(jargon_terms)} terms")
    
    def transcribe(self, audio_data):
        """
        Transcribe audio data to text.
        
        Args:
            audio_data (bytes): Audio data in 16kHz mono 16-bit PCM format.
        
        Returns:
            str: Transcribed text.
        """
        if not audio_data or len(audio_data) < 1000:
            return ""
        
        try:
            # Save audio to temporary WAV file
            with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as temp_file:
                temp_path = temp_file.name
                
                # Write WAV file
                with wave.open(temp_path, 'wb') as wav_file:
                    wav_file.setnchannels(1)  # Mono
                    wav_file.setsampwidth(2)  # 16-bit
                    wav_file.setframerate(16000)  # 16kHz
                    wav_file.writeframes(audio_data)
            
            # Transcribe
            initial_prompt = self._create_prompt()
            segments, info = self.model.transcribe(
                temp_path,
                language='en',
                initial_prompt=initial_prompt,
                vad_filter=True,  # Voice activity detection
                vad_parameters=dict(
                    min_silence_duration_ms=500
                )
            )
            
            # Combine segments
            transcription = ' '.join([segment.text for segment in segments])
            
            # Clean up temporary file
            try:
                Path(temp_path).unlink()
            except (FileNotFoundError, PermissionError) as e:
                logger.warning(f"Could not delete temporary file {temp_path}: {e}")
            
            return transcription.strip()
        
        except Exception as e:
            logger.error(f"Error transcribing audio: {e}")
            return ""
    
    def _create_prompt(self):
        """
        Create an initial prompt with jargon terms to improve recognition.
        
        Returns:
            str: Initial prompt for the model.
        """
        if not self.jargon_terms:
            return None
        
        # Create a natural sentence with jargon terms
        # Whisper uses the initial prompt to adapt to vocabulary
        prompt = "Technical terms and jargon: " + ", ".join(self.jargon_terms[:50])
        return prompt


class OpenAITranscriber:
    """Alternative transcriber using OpenAI's Whisper API."""
    
    def __init__(self, api_key, jargon_terms=None):
        """
        Initialize the OpenAI transcriber.
        
        Args:
            api_key (str): OpenAI API key.
            jargon_terms (list): List of jargon terms.
        """
        self.api_key = api_key
        self.jargon_terms = jargon_terms or []
        self.client = None
        self._initialize_client()
    
    def _initialize_client(self):
        """Initialize OpenAI client."""
        try:
            from openai import OpenAI
            self.client = OpenAI(api_key=self.api_key)
            logger.info("Initialized OpenAI client for transcription")
        except Exception as e:
            logger.error(f"Error initializing OpenAI client: {e}")
            raise
    
    def update_jargon(self, jargon_terms):
        """Update jargon dictionary."""
        self.jargon_terms = jargon_terms
    
    def transcribe(self, audio_data):
        """
        Transcribe audio using OpenAI API.
        
        Args:
            audio_data (bytes): Audio data in 16kHz mono 16-bit PCM format.
        
        Returns:
            str: Transcribed text.
        """
        if not audio_data or len(audio_data) < 1000:
            return ""
        
        try:
            # Create temporary WAV file
            with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as temp_file:
                temp_path = temp_file.name
                
                with wave.open(temp_path, 'wb') as wav_file:
                    wav_file.setnchannels(1)
                    wav_file.setsampwidth(2)
                    wav_file.setframerate(16000)
                    wav_file.writeframes(audio_data)
            
            # Transcribe with OpenAI
            with open(temp_path, 'rb') as audio_file:
                prompt = self._create_prompt()
                response = self.client.audio.transcriptions.create(
                    model="whisper-1",
                    file=audio_file,
                    language="en",
                    prompt=prompt
                )
            
            # Clean up
            try:
                Path(temp_path).unlink()
            except (FileNotFoundError, PermissionError) as e:
                logger.warning(f"Could not delete temporary file {temp_path}: {e}")
            
            return response.text.strip()
        
        except Exception as e:
            logger.error(f"Error with OpenAI transcription: {e}")
            return ""
    
    def _create_prompt(self):
        """Create prompt with jargon terms."""
        if not self.jargon_terms:
            return None
        return "Technical terms: " + ", ".join(self.jargon_terms[:50])
