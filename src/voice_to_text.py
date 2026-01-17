"""
Voice to Text Converter Module

This module handles converting voice memos to text using OpenAI Whisper.
"""

import os
import subprocess
import ssl
from pathlib import Path
from typing import Optional
import whisper
import torch

# Fix SSL certificate verification for Whisper model downloads
ssl._create_default_https_context = ssl._create_unverified_context


class VoiceToTextConverter:
    """Convert voice memos to text using Whisper."""
    
    def __init__(self, config: dict):
        """
        Initialize the voice to text converter.
        
        Args:
            config: Configuration dictionary containing media settings
        """
        self.model_name = config['media']['voice_model']
        self.supported_formats = config['media']['supported_audio_formats']
        self.model = None
        
    def load_model(self):
        """Load the Whisper model."""
        if self.model is None:
            print(f"Loading Whisper model: {self.model_name}")
            self.model = whisper.load_model(self.model_name)
            print("Model loaded successfully")
    
    def convert_audio_format(self, input_path: str, output_path: str) -> bool:
        """
        Convert audio file to WAV format using ffmpeg.
        
        Args:
            input_path: Path to input audio file
            output_path: Path to output WAV file
            
        Returns:
            True if successful, False otherwise
        """
        try:
            subprocess.run(
                ['ffmpeg', '-i', input_path, '-ar', '16000', '-ac', '1', '-y', output_path],
                capture_output=True,
                check=True
            )
            return True
        except subprocess.CalledProcessError as e:
            print(f"Warning: Failed to convert audio format: {e.stderr}")
            return False
        except FileNotFoundError:
            print("Warning: ffmpeg not found. Please install ffmpeg to convert audio formats.")
            return False
    
    def transcribe_audio(self, audio_path: str) -> Optional[str]:
        """
        Transcribe audio file to text.
        Whisper can directly handle m4a, mp3, wav, and other formats without conversion.
        
        Args:
            audio_path: Path to audio file
            
        Returns:
            Transcribed text or None if failed
        """
        if not os.path.exists(audio_path):
            print(f"Error: Audio file not found: {audio_path}")
            return None
        
        # Load model if not already loaded
        self.load_model()
        
        try:
            print(f"Transcribing: {audio_path}")
            # Whisper can directly process m4a, mp3, wav, etc. without conversion
            result = self.model.transcribe(audio_path)
            text = result['text'].strip()
            print(f"Transcription complete: {len(text)} characters")
            return text
        except Exception as e:
            print(f"Error transcribing audio: {e}")
            return None
    
    def is_audio_file(self, file_path: str) -> bool:
        """
        Check if file is an audio file.
        
        Args:
            file_path: Path to file
            
        Returns:
            True if audio file, False otherwise
        """
        ext = Path(file_path).suffix.lower()
        return ext in self.supported_formats


def test_transcription():
    """Test function for voice transcription."""
    config = {
        'media': {
            'voice_model': 'base',
            'supported_audio_formats': ['.m4a', '.mp3', '.wav', '.aac']
        }
    }
    
    converter = VoiceToTextConverter(config)
    
    # Test with a sample audio file (you'll need to provide one)
    test_file = "test_audio.m4a"
    if os.path.exists(test_file):
        text = converter.transcribe_audio(test_file)
        print(f"\nTranscribed text:\n{text}")
    else:
        print(f"Test file not found: {test_file}")


if __name__ == "__main__":
    test_transcription()
