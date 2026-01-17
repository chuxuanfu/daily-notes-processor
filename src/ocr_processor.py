"""
OCR Processor Module

This module handles extracting text from images using EasyOCR.
"""

import os
from pathlib import Path
from typing import Optional, List
import easyocr
from PIL import Image
import numpy as np


class OCRProcessor:
    """Extract text from images using OCR."""
    
    def __init__(self, config: dict):
        """
        Initialize the OCR processor.
        
        Args:
            config: Configuration dictionary containing media settings
        """
        self.languages = config['media']['ocr_languages']
        self.supported_formats = config['media']['supported_image_formats']
        self.reader = None
        
    def load_reader(self):
        """Load the EasyOCR reader."""
        if self.reader is None:
            print(f"Loading EasyOCR reader for languages: {self.languages}")
            self.reader = easyocr.Reader(self.languages, gpu=True)
            print("OCR reader loaded successfully")
    
    def extract_text(self, image_path: str) -> Optional[str]:
        """
        Extract text from an image.
        
        Args:
            image_path: Path to image file
            
        Returns:
            Extracted text or None if failed
        """
        if not os.path.exists(image_path):
            print(f"Error: Image file not found: {image_path}")
            return None
        
        # Load reader if not already loaded
        self.load_reader()
        
        try:
            print(f"Extracting text from: {image_path}")
            
            # Read image
            result = self.reader.readtext(image_path)
            
            # Extract text from results
            # EasyOCR returns list of (bbox, text, confidence)
            extracted_texts = []
            for detection in result:
                bbox, text, confidence = detection
                if confidence > 0.3:  # Filter low confidence detections
                    extracted_texts.append(text)
            
            if not extracted_texts:
                print("  No text detected in image")
                return None
            
            # Join all detected text
            full_text = ' '.join(extracted_texts)
            print(f"  Extracted {len(full_text)} characters")
            
            return full_text
            
        except Exception as e:
            print(f"Error extracting text from image: {e}")
            return None
    
    def is_image_file(self, file_path: str) -> bool:
        """
        Check if file is an image file.
        
        Args:
            file_path: Path to file
            
        Returns:
            True if image file, False otherwise
        """
        ext = Path(file_path).suffix.lower()
        return ext in self.supported_formats
    
    def is_screenshot(self, file_path: str) -> bool:
        """
        Heuristic to determine if an image is likely a screenshot.
        
        Args:
            file_path: Path to image file
            
        Returns:
            True if likely a screenshot, False otherwise
        """
        # Simple heuristic: check filename
        filename = Path(file_path).name.lower()
        screenshot_keywords = ['screenshot', 'screen shot', 'screen_shot', 'capture']
        
        for keyword in screenshot_keywords:
            if keyword in filename:
                return True
        
        # Could add more sophisticated checks (image dimensions, etc.)
        return False


def test_ocr():
    """Test function for OCR."""
    config = {
        'media': {
            'ocr_languages': ['en'],
            'supported_image_formats': ['.png', '.jpg', '.jpeg', '.heic']
        }
    }
    
    processor = OCRProcessor(config)
    
    # Test with a sample image (you'll need to provide one)
    test_file = "test_image.png"
    if os.path.exists(test_file):
        text = processor.extract_text(test_file)
        print(f"\nExtracted text:\n{text}")
    else:
        print(f"Test file not found: {test_file}")


if __name__ == "__main__":
    test_ocr()
