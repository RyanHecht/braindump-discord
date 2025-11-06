"""GitHub integration for fetching jargon dictionary and storing transcriptions."""
import logging
from datetime import datetime
from pathlib import Path
from github import Github, GithubException
from config import Config

logger = logging.getLogger(__name__)


class GitHubManager:
    """Manages GitHub operations for jargon dictionary and transcriptions."""
    
    def __init__(self):
        """Initialize GitHub client."""
        self.client = Github(Config.GITHUB_TOKEN)
        self.repo = None
        self.jargon_cache = []
        self._connect()
    
    def _connect(self):
        """Connect to the GitHub repository."""
        try:
            self.repo = self.client.get_repo(Config.GITHUB_REPO)
            logger.info(f"Connected to GitHub repository: {Config.GITHUB_REPO}")
        except GithubException as e:
            logger.error(f"Failed to connect to GitHub repository: {e}")
            raise
    
    def fetch_jargon_dictionary(self):
        """
        Fetch the jargon dictionary from the GitHub repository.
        
        Returns:
            list: List of jargon terms.
        """
        try:
            contents = self.repo.get_contents(Config.JARGON_FILE_PATH)
            jargon_text = contents.decoded_content.decode('utf-8')
            # Split by newlines and filter empty lines and comments
            self.jargon_cache = [
                line.strip() 
                for line in jargon_text.split('\n') 
                if line.strip() and not line.strip().startswith('#')
            ]
            logger.info(f"Loaded {len(self.jargon_cache)} jargon terms from GitHub")
            return self.jargon_cache
        except GithubException as e:
            if e.status == 404:
                logger.warning(f"Jargon file not found at {Config.JARGON_FILE_PATH}, using empty dictionary")
                self.jargon_cache = []
                return []
            else:
                logger.error(f"Error fetching jargon dictionary: {e}")
                raise
    
    def get_jargon_dictionary(self):
        """
        Get the cached jargon dictionary.
        
        Returns:
            list: List of jargon terms.
        """
        if not self.jargon_cache:
            return self.fetch_jargon_dictionary()
        return self.jargon_cache
    
    def store_transcription(self, text, metadata=None):
        """
        Store a transcription in the GitHub repository.
        
        Args:
            text (str): The transcription text.
            metadata (dict, optional): Additional metadata to include.
        
        Returns:
            str: The path to the stored file.
        """
        timestamp = datetime.utcnow()
        filename = f"{timestamp.strftime('%Y%m%d_%H%M%S')}.md"
        filepath = f"{Config.TRANSCRIPTS_DIR}/{filename}"
        
        # Create markdown content
        content = f"# Brain Dump Transcription\n\n"
        content += f"**Date:** {timestamp.strftime('%Y-%m-%d %H:%M:%S UTC')}\n\n"
        
        if metadata:
            content += "## Metadata\n\n"
            for key, value in metadata.items():
                content += f"- **{key}:** {value}\n"
            content += "\n"
        
        content += "## Transcription\n\n"
        content += text
        
        try:
            # Check if file exists (shouldn't happen with timestamp, but just in case)
            try:
                existing = self.repo.get_contents(filepath)
                # Update existing file
                self.repo.update_file(
                    filepath,
                    f"Update transcription {filename}",
                    content,
                    existing.sha
                )
                logger.info(f"Updated transcription file: {filepath}")
            except GithubException as e:
                if e.status == 404:
                    # Create new file
                    self.repo.create_file(
                        filepath,
                        f"Add transcription {filename}",
                        content
                    )
                    logger.info(f"Created transcription file: {filepath}")
                else:
                    raise
            
            return filepath
        except GithubException as e:
            logger.error(f"Error storing transcription: {e}")
            raise
    
    def refresh_jargon(self):
        """Refresh the jargon dictionary from GitHub."""
        return self.fetch_jargon_dictionary()
