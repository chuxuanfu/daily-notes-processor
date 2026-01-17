"""
Media Processor Module

This module orchestrates processing of all media types (voice, images, tables).
"""

import os
from pathlib import Path
from typing import List, Dict, Tuple
from urllib.parse import quote
from voice_to_text import VoiceToTextConverter
from ocr_processor import OCRProcessor
from table_plotter import TablePlotter


class MediaProcessor:
    """Process all media types in notes."""
    
    def __init__(self, config: dict):
        """
        Initialize the media processor.
        
        Args:
            config: Configuration dictionary
        """
        self.config = config
        self.voice_converter = VoiceToTextConverter(config)
        self.ocr_processor = OCRProcessor(config)
        self.table_plotter = TablePlotter(config)
        
    def process_attachments(self, attachments: List[str], note_content: str) -> Tuple[str, Dict]:
        """
        Process all attachments and update note content.
        
        Args:
            attachments: List of attachment file paths (may not exist, will scan directory)
            note_content: Original note content
            
        Returns:
            Tuple of (updated_content, metadata_dict)
        """
        metadata = {
            'voice_transcriptions': [],
            'ocr_extractions': [],
            'generated_plots': []
        }
        
        updated_content = note_content
        
        # Get actual exported files from attachments directory
        attachments_dir = Path(self.config['paths']['attachments_dir'])
        if attachments_dir.exists():
            actual_files = list(attachments_dir.glob('*'))
            actual_files = [f for f in actual_files if f.is_file() and not f.name.startswith('.')]
            print(f"Found {len(actual_files)} exported file(s) in {attachments_dir}")
        else:
            actual_files = []
            print(f"Attachments directory not found: {attachments_dir}")
        
        # Process voice memos
        print("\n=== Processing Voice Memos ===")
        for file_path in actual_files:
            if self.voice_converter.is_audio_file(str(file_path)):
                transcription = self.voice_converter.transcribe_audio(str(file_path))
                if transcription:
                    metadata['voice_transcriptions'].append({
                        'file': str(file_path),
                        'text': transcription
                    })
                    # Add transcription to content
                    updated_content += f"\n\n**Voice Memo Transcription ({file_path.name}):**\n{transcription}\n"
        
        # Process images (OCR)
        print("\n=== Processing Images (OCR) ===")
        for file_path in actual_files:
            if self.ocr_processor.is_image_file(str(file_path)):
                extracted_text = self.ocr_processor.extract_text(str(file_path))
                if extracted_text:
                    abs_image_path = os.path.abspath(str(file_path))
                    # URL encode the path to handle spaces and special characters
                    encoded_path = quote(abs_image_path, safe='/:')
                    metadata['ocr_extractions'].append({
                        'file': abs_image_path,
                        'text': extracted_text
                    })
                    # Add extracted text below image reference with URL-encoded absolute path
                    updated_content += f"\n\n**Image: {file_path.name}**\n![{file_path.name}](file://{encoded_path})\n\n*Extracted text:* {extracted_text}\n"
        
        # Process tables
        print("\n=== Processing Tables ===")
        tables = self.table_plotter.detect_tables(updated_content)
        for i, (table_text, start, end) in enumerate(tables):
            df = self.table_plotter.parse_table(table_text)
            if df is not None:
                plot_path = self.table_plotter.generate_plot(df, f"table_plot_{i+1}")
                if plot_path:
                    # Convert to absolute path for markdown
                    abs_plot_path = os.path.abspath(plot_path)
                    # URL encode the path to handle spaces and special characters
                    encoded_plot_path = quote(abs_plot_path, safe='/:')
                    metadata['generated_plots'].append({
                        'table_index': i,
                        'plot_path': abs_plot_path
                    })
                    # Add plot reference after table with URL-encoded absolute path
                    plot_ref = f"\n\n**Generated Plot:**\n![Table Plot {i+1}](file://{encoded_plot_path})\n"
                    updated_content += plot_ref
        
        return updated_content, metadata
    
    def process_content_only(self, note_content: str) -> Tuple[str, Dict]:
        """
        Process note content without attachments (for table detection).
        
        Args:
            note_content: Note content
            
        Returns:
            Tuple of (updated_content, metadata_dict)
        """
        metadata = {
            'generated_plots': []
        }
        
        updated_content = note_content
        
        # Process tables
        print("\n=== Processing Tables ===")
        tables = self.table_plotter.detect_tables(updated_content)
        
        if tables:
            print(f"Found {len(tables)} table(s)")
            
            for i, (table_text, start, end) in enumerate(tables):
                df = self.table_plotter.parse_table(table_text)
                if df is not None:
                    plot_path = self.table_plotter.generate_plot(df, f"table_plot_{i+1}")
                    if plot_path:
                        # Convert to absolute path for markdown
                        abs_plot_path = os.path.abspath(plot_path)
                        # URL encode the path to handle spaces and special characters
                        encoded_plot_path = quote(abs_plot_path, safe='/:')
                        metadata['generated_plots'].append({
                            'table_index': i,
                            'plot_path': abs_plot_path
                        })
                        # Add plot reference after table with URL-encoded absolute path
                        plot_ref = f"\n\n**Generated Plot:**\n![Table Plot {i+1}](file://{encoded_plot_path})\n"
                        updated_content += plot_ref
        else:
            print("No tables detected")
        
        return updated_content, metadata


def test_processor():
    """Test function for media processor."""
    import yaml
    
    # Load config
    with open('../config.yaml', 'r') as f:
        config = yaml.safe_load(f)
    
    processor = MediaProcessor(config)
    
    # Test with sample content
    sample_content = """# Daily Notes 2024-01-15

Meeting with team about Q1 goals.

Data table:
Date\tRevenue\tCosts
2024-01\t100\t60
2024-02\t120\t65
2024-03\t150\t70
"""
    
    updated_content, metadata = processor.process_content_only(sample_content)
    
    print("\n=== Updated Content ===")
    print(updated_content)
    
    print("\n=== Metadata ===")
    print(metadata)


if __name__ == "__main__":
    test_processor()
