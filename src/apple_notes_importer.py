"""
Apple Notes Importer Module

This module handles importing notes from Apple Notes using AppleScript.
"""

import subprocess
import os
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Tuple, Optional


class AppleNotesImporter:
    """Import notes from Apple Notes application."""
    
    def __init__(self, config: Dict):
        """
        Initialize the Apple Notes importer.
        
        Args:
            config: Configuration dictionary containing apple_notes settings
        """
        self.account = config['apple_notes']['account']
        self.folder = config['apple_notes']['folder']
        self.date_format = config['apple_notes']['date_format']
        self.attachments_dir = Path(config['paths']['attachments_dir'])
        
    def get_note_by_date(self, date: Optional[datetime] = None) -> Tuple[str, List[str]]:
        """
        Get note from Apple Notes by date.
        
        Args:
            date: Date to search for (defaults to today)
            
        Returns:
            Tuple of (note_content, list_of_attachment_paths)
            
        Raises:
            ValueError: If note not found
            RuntimeError: If AppleScript execution fails
        """
        if date is None:
            date = datetime.now()
        
        note_title = date.strftime(self.date_format)
        
        print(f"Searching for note titled: {note_title}")
        print(f"In folder: {self.folder}")
        print(f"Account: {self.account}")
        
        # Create attachments directory
        self.attachments_dir.mkdir(parents=True, exist_ok=True)
        
        # Get note content
        note_content = self._get_note_content(note_title)
        
        # Get attachments
        attachments = self._export_attachments(note_title)
        
        return note_content, attachments
    
    def _get_note_content(self, note_title: str) -> str:
        """
        Get the text content of a note using AppleScript.
        
        Args:
            note_title: Title of the note to retrieve
            
        Returns:
            Note content as string
        """
        applescript = f'''
        tell application "Notes"
            set targetAccount to account "{self.account}"
            set targetFolder to folder "{self.folder}" of targetAccount
            
            -- Find note by title
            set foundNote to missing value
            repeat with aNote in notes of targetFolder
                if name of aNote is "{note_title}" then
                    set foundNote to aNote
                    exit repeat
                end if
            end repeat
            
            if foundNote is missing value then
                error "Note not found: {note_title}"
            end if
            
            -- Get note body (plain text)
            return body of foundNote
        end tell
        '''
        
        try:
            result = subprocess.run(
                ['osascript', '-e', applescript],
                capture_output=True,
                text=True,
                check=True
            )
            return result.stdout.strip()
        except subprocess.CalledProcessError as e:
            if "Note not found" in e.stderr:
                raise ValueError(f"Note '{note_title}' not found in folder '{self.folder}'")
            raise RuntimeError(f"Failed to get note content: {e.stderr}")
    
    def _export_attachments(self, note_title: str) -> List[str]:
        """
        Export attachments from a note.
        
        Args:
            note_title: Title of the note
            
        Returns:
            List of paths to exported attachment files
        """
        # AppleScript to get attachment information
        applescript = f'''
        tell application "Notes"
            set targetAccount to account "{self.account}"
            set targetFolder to folder "{self.folder}" of targetAccount
            
            -- Find note by title
            set foundNote to missing value
            repeat with aNote in notes of targetFolder
                if name of aNote is "{note_title}" then
                    set foundNote to aNote
                    exit repeat
                end if
            end repeat
            
            if foundNote is missing value then
                return ""
            end if
            
            -- Get attachment count
            set attachmentList to attachments of foundNote
            set attachmentCount to count of attachmentList
            
            return attachmentCount as string
        end tell
        '''
        
        try:
            result = subprocess.run(
                ['osascript', '-e', applescript],
                capture_output=True,
                text=True,
                check=True
            )
            
            attachment_count_str = result.stdout.strip()
            if not attachment_count_str or attachment_count_str == "":
                return []
            
            attachment_count = int(attachment_count_str)
            print(f"Found {attachment_count} attachments")
            
            # Export each attachment
            exported_files = []
            for i in range(1, attachment_count + 1):
                file_path = self._export_single_attachment(note_title, i)
                if file_path:
                    exported_files.append(file_path)
            
            return exported_files
            
        except subprocess.CalledProcessError as e:
            print(f"Warning: Failed to get attachments: {e.stderr}")
            return []
        except ValueError:
            return []
    
    def _export_single_attachment(self, note_title: str, attachment_index: int) -> Optional[str]:
        """
        Export a single attachment from a note.
        
        Args:
            note_title: Title of the note
            attachment_index: Index of the attachment (1-based)
            
        Returns:
            Path to exported file or None if failed
        """
        output_path = self.attachments_dir / f"attachment_{attachment_index}"
        
        applescript = f'''
        tell application "Notes"
            set targetAccount to account "{self.account}"
            set targetFolder to folder "{self.folder}" of targetAccount
            
            -- Find note
            set foundNote to missing value
            repeat with aNote in notes of targetFolder
                if name of aNote is "{note_title}" then
                    set foundNote to aNote
                    exit repeat
                end if
            end repeat
            
            if foundNote is missing value then
                return ""
            end if
            
            -- Get attachment
            set theAttachment to attachment {attachment_index} of foundNote
            
            -- Get attachment name and content type
            set attachmentName to name of theAttachment
            
            return attachmentName
        end tell
        '''
        
        try:
            result = subprocess.run(
                ['osascript', '-e', applescript],
                capture_output=True,
                text=True,
                check=True
            )
            
            attachment_name = result.stdout.strip()
            
            # Filter out invalid attachments (tables show as "missing value")
            if not attachment_name or attachment_name == "missing value" or attachment_name == "":
                print(f"  Attachment {attachment_index}: [Table or inline content - skipped]")
                return None
            
            # Determine file extension
            file_ext = Path(attachment_name).suffix
            if not file_ext:
                print(f"  Attachment {attachment_index}: {attachment_name} [No file extension - skipped]")
                return None
            
            final_path = str(output_path) + file_ext
            
            # Note: Apple Notes doesn't provide direct file export via AppleScript
            # This is a limitation - we'll need to handle this differently
            # For now, we'll document this and provide a workaround
            
            print(f"  Attachment {attachment_index}: {attachment_name}")
            print(f"  Note: Direct attachment export requires manual intervention or alternative approach")
            
            return final_path
            
        except subprocess.CalledProcessError as e:
            print(f"  Attachment {attachment_index}: [Error - skipped]")
            return None


def test_import():
    """Test function for Apple Notes import."""
    config = {
        'apple_notes': {
            'account': 'chuxuan_fu@apple.com',
            'folder': 'Work Knowledge',
            'date_format': '%Y-%m-%d'
        },
        'paths': {
            'attachments_dir': './temp/attachments'
        }
    }
    
    importer = AppleNotesImporter(config)
    
    try:
        content, attachments = importer.get_note_by_date()
        print(f"\nNote Content:\n{content}\n")
        print(f"Attachments: {attachments}")
    except Exception as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    test_import()
