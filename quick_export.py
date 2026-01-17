#!/usr/bin/env python3
"""
Quick Export - Automated Attachment Export Assistant
Uses Python + AppleScript to avoid type coercion errors
"""

import subprocess
import os
from datetime import datetime
from pathlib import Path


def run_applescript(script):
    """Run AppleScript and return output."""
    try:
        result = subprocess.run(
            ['osascript', '-e', script],
            capture_output=True,
            text=True,
            timeout=30
        )
        return result.stdout.strip(), result.stderr.strip(), result.returncode
    except Exception as e:
        return "", str(e), 1


def main():
    # Configuration
    note_title = datetime.now().strftime("%Y-%m-%d")
    account_name = "chuxuan_fu@apple.com"
    folder_name = "Work Knowledge"
    
    # Use new date-based folder structure
    date_folder = datetime.now().strftime("%m%d%Y")
    export_path = Path.home() / "Documents" / "Work_Knowledge" / date_folder / "Original" / "Attachments"
    
    # Create export directory
    export_path.mkdir(parents=True, exist_ok=True)
    
    print("=" * 50)
    print("Quick Export - Attachment Assistant")
    print("=" * 50)
    print(f"\nLooking for note: {note_title}")
    print(f"In folder: {folder_name}")
    print(f"Account: {account_name}\n")
    
    # Step 1: Check if note exists and get attachment count
    check_script = f'''
    tell application "Notes"
        try
            set myAccount to account "{account_name}"
            set myFolder to folder "{folder_name}" of myAccount
            set allNotes to notes of myFolder
            
            set foundIt to false
            set attCount to 0
            
            repeat with aNote in allNotes
                if (name of aNote) as text is "{note_title}" then
                    set foundIt to true
                    set attCount to count of (attachments of aNote)
                    exit repeat
                end if
            end repeat
            
            if foundIt then
                return attCount as text
            else
                return "NOT_FOUND"
            end if
        on error errMsg
            return "ERROR:" & errMsg
        end try
    end tell
    '''
    
    stdout, stderr, code = run_applescript(check_script)
    
    if "NOT_FOUND" in stdout:
        print(f"❌ Note '{note_title}' not found!")
        print(f"\nPlease create a note in Apple Notes with:")
        print(f"  - Title: {note_title}")
        print(f"  - Folder: {folder_name}")
        print(f"  - Account: {account_name}")
        return 1
    
    if "ERROR:" in stdout or code != 0:
        print(f"❌ Error accessing Apple Notes:")
        print(f"   {stdout or stderr}")
        return 1
    
    try:
        attachment_count = int(stdout)
    except:
        print(f"❌ Unexpected response: {stdout}")
        return 1
    
    if attachment_count == 0:
        print("ℹ️  No attachments found in this note.")
        print("\nAdd voice memos, images, or other files to your note first.")
        return 0
    
    print(f"✓ Found {attachment_count} attachment(s)!\n")
    
    # Step 2: Open the note in Apple Notes
    open_script = f'''
    tell application "Notes"
        activate
        set myAccount to account "{account_name}"
        set myFolder to folder "{folder_name}" of myAccount
        
        repeat with aNote in notes of myFolder
            if (name of aNote) as text is "{note_title}" then
                show aNote
                exit repeat
            end if
        end repeat
    end tell
    '''
    
    print("Opening note in Apple Notes...")
    run_applescript(open_script)
    
    # Step 3: Open export folder
    print(f"Opening export folder: {export_path}\n")
    subprocess.run(['open', str(export_path)])
    
    # Step 4: Show instructions
    print("=" * 50)
    print("INSTRUCTIONS")
    print("=" * 50)
    print(f"\n1. In Apple Notes (now open), you'll see your note")
    print(f"2. Right-click on EACH of the {attachment_count} attachment(s)")
    print(f"3. Select 'Save Attachment...'")
    print(f"4. Save to the Finder window that just opened")
    print(f"5. Repeat for all {attachment_count} attachments")
    print(f"\nExport folder: {export_path}")
    print("\n" + "=" * 50)
    
    input("\nPress ENTER when you've finished exporting all attachments...")
    
    # Step 5: Verify exports
    exported_files = list(export_path.glob('*'))
    exported_files = [f for f in exported_files if f.is_file() and not f.name.startswith('.')]
    
    print(f"\n✓ Found {len(exported_files)} file(s) in export folder:")
    for f in exported_files:
        print(f"  - {f.name}")
    
    if len(exported_files) > 0:
        print(f"\n✅ SUCCESS! Attachments exported.")
        if len(exported_files) < attachment_count:
            print(f"\nℹ️  Note: Apple Notes counts text/tables as 'attachments' but they're not exportable files.")
            print(f"   You exported {len(exported_files)} actual file(s), which is correct!")
        print(f"\nNext step: Run ./run.sh to process your notes")
    else:
        print(f"\n⚠️  No files found in export folder.")
        print(f"   Make sure you saved the attachments to: {export_path}")
    
    return 0


if __name__ == "__main__":
    try:
        exit(main())
    except KeyboardInterrupt:
        print("\n\nCancelled by user.")
        exit(1)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        exit(1)
