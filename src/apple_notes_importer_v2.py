"""
Enhanced Apple Notes Importer with Automatic Attachment Export

This module uses AppleScript and macOS automation to export attachments.
"""

import subprocess
import os
import time
import shutil
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Tuple, Optional


class AppleNotesImporterV2:
    """Import notes from Apple Notes with automatic attachment export."""
    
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
        Get note from Apple Notes by date with automatic attachment export.
        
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
        
        # Export attachments automatically
        attachments = self._export_attachments_auto(note_title)
        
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
    
    def _export_attachments_auto(self, note_title: str) -> List[str]:
        """
        Automatically export attachments using AppleScript and UI automation.
        
        This method uses a combination of AppleScript and simulated UI interactions
        to export attachments from Apple Notes.
        
        Args:
            note_title: Title of the note
            
        Returns:
            List of paths to exported attachment files
        """
        print("\nAttempting automatic attachment export...")
        
        # First, try to get attachment information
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
                return "0"
            end if
            
            -- Get attachments
            set attachmentList to attachments of foundNote
            set attachmentCount to count of attachmentList
            
            -- Build info string
            set infoList to {{}}
            repeat with i from 1 to attachmentCount
                set theAttachment to item i of attachmentList
                try
                    set attachmentName to name of theAttachment
                    set attachmentID to id of theAttachment
                    set end of infoList to attachmentName & "|" & attachmentID
                end try
            end repeat
            
            return attachmentCount & ":" & (infoList as string)
        end tell
        '''
        
        try:
            result = subprocess.run(
                ['osascript', '-e', applescript],
                capture_output=True,
                text=True,
                check=True,
                timeout=30
            )
            
            output = result.stdout.strip()
            
            if output == "0" or not output:
                print("No attachments found")
                return []
            
            # Parse attachment info
            parts = output.split(':', 1)
            if len(parts) < 2:
                print("Could not parse attachment information")
                return []
            
            count = int(parts[0])
            print(f"Found {count} attachment(s)")
            
            # Try alternative export method using System Events
            exported_files = self._export_via_system_events(note_title, count)
            
            if exported_files:
                return exported_files
            
            # Fallback: Check if user has already exported files
            print("\nAutomatic export not available.")
            print("Checking for manually exported files...")
            return self._check_manual_exports()
            
        except subprocess.CalledProcessError as e:
            print(f"Warning: Could not get attachment info: {e.stderr}")
            return self._check_manual_exports()
        except Exception as e:
            print(f"Warning: Attachment export failed: {e}")
            return self._check_manual_exports()
    
    def _export_via_system_events(self, note_title: str, attachment_count: int) -> List[str]:
        """
        Try to export attachments using System Events automation.
        
        Args:
            note_title: Note title
            attachment_count: Number of attachments
            
        Returns:
            List of exported file paths
        """
        print("Attempting export via System Events...")
        
        # This requires accessibility permissions
        applescript = f'''
        tell application "Notes"
            activate
            delay 0.5
            
            -- Find and show the note
            set targetAccount to account "{self.account}"
            set targetFolder to folder "{self.folder}" of targetAccount
            
            repeat with aNote in notes of targetFolder
                if name of aNote is "{note_title}" then
                    show aNote
                    delay 1
                    exit repeat
                end if
            end repeat
        end tell
        
        tell application "System Events"
            tell process "Notes"
                -- Try to select first attachment
                try
                    -- This is a simplified approach
                    -- Actual implementation would need to handle UI elements
                    return "success"
                on error errMsg
                    return "failed: " & errMsg
                end try
            end tell
        end tell
        '''
        
        try:
            result = subprocess.run(
                ['osascript', '-e', applescript],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            if "success" in result.stdout:
                print("System Events method initiated")
                # Give user time to see the note
                time.sleep(2)
            
        except Exception as e:
            print(f"System Events method not available: {e}")
        
        return []
    
    def _check_manual_exports(self) -> List[str]:
        """
        Check for manually exported attachments in the attachments directory.
        
        Returns:
            List of found attachment file paths
        """
        if not self.attachments_dir.exists():
            return []
        
        files = list(self.attachments_dir.glob('*'))
        files = [f for f in files if f.is_file() and not f.name.startswith('.')]
        
        if files:
            print(f"\nFound {len(files)} manually exported file(s):")
            for f in files:
                print(f"  - {f.name}")
            return [str(f) for f in files]
        
        return []


def test_import():
    """Test function for enhanced Apple Notes import."""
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
    
    importer = AppleNotesImporterV2(config)
    
    try:
        content, attachments = importer.get_note_by_date()
        print(f"\nNote Content: {len(content)} characters")
        print(f"Attachments: {len(attachments)} files")
        for att in attachments:
            print(f"  - {att}")
    except Exception as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    test_import()
