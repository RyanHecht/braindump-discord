"""Unit tests for the braindump Discord bot components."""
import unittest
from unittest.mock import Mock, patch, MagicMock
import tempfile
import os
from pathlib import Path


class TestConfig(unittest.TestCase):
    """Test configuration management."""
    
    @patch.dict(os.environ, {
        'DISCORD_TOKEN': 'test_token',
        'VOICE_CHANNEL_ID': '12345',
        'GITHUB_TOKEN': 'gh_token',
        'GITHUB_REPO': 'user/repo'
    })
    def test_config_validation_success(self):
        """Test configuration validation with valid values."""
        from config import Config
        self.assertTrue(Config.validate())
    
    @patch.dict(os.environ, {}, clear=True)
    def test_config_validation_failure(self):
        """Test configuration validation with missing values."""
        from config import Config
        with self.assertRaises(ValueError):
            Config.validate()


class TestGitHubManager(unittest.TestCase):
    """Test GitHub integration."""
    
    @patch('github_manager.Github')
    def test_github_connection(self, mock_github):
        """Test GitHub repository connection."""
        from github_manager import GitHubManager
        
        mock_repo = Mock()
        mock_github.return_value.get_repo.return_value = mock_repo
        
        with patch('github_manager.Config') as mock_config:
            mock_config.GITHUB_TOKEN = 'test_token'
            mock_config.GITHUB_REPO = 'user/repo'
            
            manager = GitHubManager()
            self.assertIsNotNone(manager.repo)
    
    @patch('github_manager.Github')
    def test_fetch_jargon_dictionary(self, mock_github):
        """Test fetching jargon dictionary."""
        from github_manager import GitHubManager
        
        mock_contents = Mock()
        mock_contents.decoded_content = b'term1\nterm2\nterm3\n'
        
        mock_repo = Mock()
        mock_repo.get_contents.return_value = mock_contents
        
        mock_github.return_value.get_repo.return_value = mock_repo
        
        with patch('github_manager.Config') as mock_config:
            mock_config.GITHUB_TOKEN = 'test_token'
            mock_config.GITHUB_REPO = 'user/repo'
            mock_config.JARGON_FILE_PATH = 'jargon.txt'
            
            manager = GitHubManager()
            jargon = manager.fetch_jargon_dictionary()
            
            self.assertEqual(len(jargon), 3)
            self.assertIn('term1', jargon)


class TestTranscriber(unittest.TestCase):
    """Test transcription functionality."""
    
    @patch('transcriber.WhisperModel')
    def test_transcriber_initialization(self, mock_whisper):
        """Test transcriber initialization."""
        from transcriber import Transcriber
        
        transcriber = Transcriber(model_name='base', jargon_terms=['test'])
        
        self.assertEqual(transcriber.model_name, 'base')
        self.assertEqual(len(transcriber.jargon_terms), 1)
    
    def test_jargon_update(self):
        """Test updating jargon dictionary."""
        from transcriber import Transcriber
        
        with patch('transcriber.WhisperModel'):
            transcriber = Transcriber()
            transcriber.update_jargon(['new', 'terms'])
            
            self.assertEqual(len(transcriber.jargon_terms), 2)
    
    def test_prompt_creation(self):
        """Test initial prompt creation with jargon."""
        from transcriber import Transcriber
        
        with patch('transcriber.WhisperModel'):
            transcriber = Transcriber(jargon_terms=['api', 'kubernetes'])
            prompt = transcriber._create_prompt()
            
            self.assertIsNotNone(prompt)
            self.assertIn('api', prompt.lower())


class TestAudioRecorder(unittest.TestCase):
    """Test audio recording functionality."""
    
    def test_audio_sink_initialization(self):
        """Test audio sink initialization."""
        from audio_recorder import AudioSink
        
        sink = AudioSink()
        self.assertIsNotNone(sink.audio_data)
        self.assertEqual(len(sink.audio_data), 0)
    
    def test_audio_write(self):
        """Test writing audio data."""
        from audio_recorder import AudioSink
        
        sink = AudioSink()
        mock_user = Mock()
        test_data = b'\x00\x01\x02\x03'
        
        sink.write(test_data, mock_user)
        
        self.assertIn(mock_user, sink.audio_data)
        self.assertEqual(len(sink.audio_data[mock_user]), len(test_data))


if __name__ == '__main__':
    unittest.main()
