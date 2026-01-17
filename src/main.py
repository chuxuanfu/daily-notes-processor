#!/usr/bin/env python3
"""
Daily Notes Processor - Main Script

This script orchestrates the entire workflow of processing daily notes from Apple Notes
and uploading them to Quip.
"""

import os
import sys
import yaml
import subprocess
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv

# Add src directory to path
sys.path.insert(0, str(Path(__file__).parent))

from apple_notes_importer import AppleNotesImporter
from media_processor import MediaProcessor
from markdown_generator import MarkdownGenerator
from llm_enhancer import LLMEnhancer


def load_config(config_path: str = "config.yaml") -> dict:
    """Load configuration from YAML file."""
    try:
        with open(config_path, 'r') as f:
            return yaml.safe_load(f)
    except Exception as e:
        print(f"Error loading config: {e}")
        sys.exit(1)


def setup_date_folders(config: dict, date: datetime) -> dict:
    """
    Set up folder structure for the given date.
    
    Args:
        config: Configuration dictionary
        date: Date to process
        
    Returns:
        Dictionary with all paths
    """
    # Expand base directory
    base_dir = Path(os.path.expanduser(config['paths']['base_dir']))
    
    # Create date folder name (e.g., "01162026")
    date_folder = date.strftime(config['paths']['date_folder_format'])
    
    # Build paths
    day_dir = base_dir / date_folder
    original_dir = day_dir / "Original"
    attachments_dir = original_dir / "Attachments"
    plots_dir = original_dir / "Plots"
    
    # Create all directories
    attachments_dir.mkdir(parents=True, exist_ok=True)
    plots_dir.mkdir(parents=True, exist_ok=True)
    
    return {
        'day_dir': str(day_dir),
        'original_dir': str(original_dir),
        'attachments_dir': str(attachments_dir),
        'plots_dir': str(plots_dir),
        'date_folder': date_folder
    }


def user_confirms_content(filepath: str) -> bool:
    """
    Prompt user to review and confirm content.
    
    Args:
        filepath: Path to file to review
        
    Returns:
        True if user confirms, False otherwise
    """
    print("\n" + "="*60)
    print("REVIEW REQUIRED")
    print("="*60)
    print(f"\nA temporary markdown file has been created at:")
    print(f"  {filepath}")
    print("\nPlease review and edit the file as needed.")
    print("The file will open in your default editor...")
    
    # Try to open file in default editor
    try:
        if sys.platform == 'darwin':  # macOS
            subprocess.run(['open', filepath])
        elif sys.platform == 'win32':  # Windows
            os.startfile(filepath)
        else:  # Linux
            subprocess.run(['xdg-open', filepath])
    except Exception as e:
        print(f"Could not open file automatically: {e}")
        print("Please open it manually.")
    
    print("\n" + "-"*60)
    
    while True:
        response = input("\nAre you satisfied with the content? (yes/no): ").strip().lower()
        
        if response in ['yes', 'y']:
            return True
        elif response in ['no', 'n']:
            print("Process cancelled by user.")
            return False
        else:
            print("Please enter 'yes' or 'no'")


def main():
    """Main execution function."""
    print("="*60)
    print("Daily Notes Processor")
    print("="*60)
    
    # Load environment variables
    load_dotenv()
    
    # Load configuration
    print("\n[1/7] Loading configuration...")
    config = load_config()
    
    # Get today's date
    today = datetime.now()
    date_str = today.strftime(config['apple_notes']['date_format'])
    print(f"Processing notes for: {date_str}")
    
    # Setup date-specific folders
    print("\n[2/7] Setting up folder structure...")
    paths = setup_date_folders(config, today)
    print(f"Working directory: {paths['day_dir']}")
    print(f"  - Original notes: {paths['original_dir']}")
    print(f"  - Attachments: {paths['attachments_dir']}")
    print(f"  - Plots: {paths['plots_dir']}")
    
    # Update config with date-specific paths
    config['paths']['temp_dir'] = paths['original_dir']
    config['paths']['output_dir'] = paths['day_dir']
    config['paths']['attachments_dir'] = paths['attachments_dir']
    config['paths']['plots_dir'] = paths['plots_dir']
    
    # Initialize components
    print("\n[3/7] Initializing components...")
    try:
        importer = AppleNotesImporter(config)
        media_processor = MediaProcessor(config)
        markdown_generator = MarkdownGenerator(config)
        llm_enhancer = LLMEnhancer(config)
    except Exception as e:
        print(f"Error initializing components: {e}")
        sys.exit(1)
    
    # Import note from Apple Notes
    print("\n[4/7] Importing note from Apple Notes...")
    try:
        note_content, attachments = importer.get_note_by_date(today)
        print(f"Note imported successfully ({len(note_content)} characters)")
        if attachments:
            print(f"Found {len(attachments)} attachment(s)")
    except ValueError as e:
        print(f"Error: {e}")
        print("\nPlease ensure:")
        print(f"  1. A note titled '{date_str}' exists in Apple Notes")
        print(f"  2. It's in the folder: {config['apple_notes']['folder']}")
        print(f"  3. Under account: {config['apple_notes']['account']}")
        sys.exit(1)
    except Exception as e:
        print(f"Unexpected error importing note: {e}")
        sys.exit(1)
    
    # Process media (voice, images, tables)
    print("\n[5/7] Processing media content...")
    try:
        if attachments:
            processed_content, metadata = media_processor.process_attachments(attachments, note_content)
        else:
            processed_content, metadata = media_processor.process_content_only(note_content)
        print("Media processing complete")
    except Exception as e:
        print(f"Error processing media: {e}")
        print("Continuing with original content...")
        processed_content = note_content
        metadata = {}
    
    # Generate temporary markdown file
    print("\n[6/7] Generating temporary markdown file...")
    try:
        temp_file = markdown_generator.generate_temp_markdown(processed_content, today, metadata)
    except Exception as e:
        print(f"Error generating markdown: {e}")
        sys.exit(1)
    
    # Prompt user for review
    print("\n[7/7] Waiting for user review...")
    if not user_confirms_content(temp_file):
        print("\nProcess cancelled. Temporary file saved at:")
        print(f"  {temp_file}")
        sys.exit(0)
    
    # Read potentially edited content
    edited_content = markdown_generator.read_markdown(temp_file)
    if edited_content is None:
        print("Error reading edited content")
        sys.exit(1)
    
    # Enhance with LLM
    print("\nEnhancing content with LLM...")
    try:
        enhanced_content = llm_enhancer.enhance_content(edited_content)
        
        if enhanced_content is None:
            print("Warning: LLM enhancement failed, using original content")
            enhanced_content = edited_content
        else:
            print("Content enhanced successfully")
    except Exception as e:
        print(f"Error during LLM enhancement: {e}")
        print("Using original content...")
        enhanced_content = edited_content
    
    # Save final markdown
    try:
        final_file = markdown_generator.generate_final_markdown(enhanced_content, today)
    except Exception as e:
        print(f"Error saving final markdown: {e}")
        sys.exit(1)
    
    # Done!
    print("\n" + "="*60)
    print("SUCCESS!")
    print("="*60)
    print(f"\nYour notes have been processed successfully!")
    print(f"\nFiles saved:")
    print(f"  - Temporary: {temp_file}")
    print(f"  - Final: {final_file}")
    print(f"\nLocation: {paths['day_dir']}")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nProcess interrupted by user.")
        sys.exit(0)
    except Exception as e:
        print(f"\nUnexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
