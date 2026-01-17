"""
Claude MCP Uploader Module

This module uploads files to Quip using the terminal 'claude' command with MCP.
"""

import os
import subprocess
import tempfile
from pathlib import Path
from typing import Optional


class ClaudeMCPUploader:
    """Upload documents to Quip using terminal claude command with MCP."""
    
    def __init__(self, config: dict):
        """
        Initialize the Claude MCP uploader.
        
        Args:
            config: Configuration dictionary containing quip settings
        """
        self.folder_name = config['quip']['folder_name']
        
        # Check if claude command is available
        if not self._check_claude_available():
            raise RuntimeError("Claude CLI not found. Please install it first.")
    
    def _check_claude_available(self) -> bool:
        """
        Check if claude command is available.
        
        Returns:
            True if available, False otherwise
        """
        try:
            result = subprocess.run(
                ['which', 'claude'],
                capture_output=True,
                text=True,
                timeout=5
            )
            return result.returncode == 0
        except:
            return False
    
    def upload_file(self, file_path: str, title: str) -> bool:
        """
        Upload a markdown file to Quip using Claude MCP (interactive).
        
        Args:
            file_path: Path to markdown file
            title: Document title
            
        Returns:
            True if successful, False otherwise
        """
        if not os.path.exists(file_path):
            print(f"Error: File not found: {file_path}")
            return False
        
        try:
            print(f"\n{'='*60}")
            print(f"Uploading to Quip via Claude MCP: {title}")
            print(f"{'='*60}")
            
            # Read file content
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Create a prompt for Claude to upload the file
            prompt = f"""Please upload the following markdown content to Quip using the Quip MCP:

Title: {title}
Folder: {self.folder_name}

Content:
{content}

Please use the Quip MCP to create a new document with this content in the "{self.folder_name}" folder.
"""
            
            # Save prompt to a temp file for reference
            prompt_file = f"/tmp/claude_quip_upload_{title.replace('/', '-')}.txt"
            with open(prompt_file, 'w', encoding='utf-8') as f:
                f.write(prompt)
            
            print(f"\nOpening interactive Claude session...")
            print(f"Prompt saved to: {prompt_file}")
            print(f"\nClaude will ask for permission to use Quip MCP.")
            print(f"Please grant permission when prompted.")
            print(f"{'='*60}\n")
            
            # Open interactive claude session with the prompt
            result = subprocess.run(
                ['claude'],
                input=prompt,
                text=True
                # No capture_output - let it be interactive
                # No timeout - let user interact
            )
            
            print(f"\n{'='*60}")
            if result.returncode == 0:
                print("✅ Claude session completed successfully!")
                return True
            else:
                print(f"⚠️  Claude session ended with code: {result.returncode}")
                return False
                    
        except Exception as e:
            print(f"❌ Error uploading via Claude MCP: {e}")
            return False
    
    def upload_with_interactive_prompt(self, file_path: str, title: str) -> bool:
        """
        Upload using interactive claude command (opens in terminal).
        
        Args:
            file_path: Path to markdown file
            title: Document title
            
        Returns:
            True if successful, False otherwise
        """
        if not os.path.exists(file_path):
            print(f"Error: File not found: {file_path}")
            return False
        
        try:
            print(f"\n{'='*60}")
            print(f"Ready to upload to Quip: {title}")
            print(f"{'='*60}")
            print(f"\nFile: {file_path}")
            print(f"Folder: {self.folder_name}")
            print(f"\nOpening Claude CLI for upload...")
            print(f"Please tell Claude: 'Upload this file to Quip folder {self.folder_name}'")
            print(f"{'='*60}\n")
            
            # Open interactive claude session with file
            result = subprocess.run(
                ['claude', '--file', file_path],
                timeout=300  # 5 minutes for interactive session
            )
            
            return result.returncode == 0
            
        except subprocess.TimeoutExpired:
            print("Session timed out")
            return False
        except Exception as e:
            print(f"Error: {e}")
            return False


def test_uploader():
    """Test function for Claude MCP uploader."""
    config = {
        'quip': {
            'folder_name': 'Work Knowledge'
        }
    }
    
    try:
        uploader = ClaudeMCPUploader(config)
        
        # Create a test file
        test_content = """# Test Document

This is a test document for Claude MCP upload.

## Features
- Automatic upload via Claude CLI
- Uses configured Quip MCP
- No manual API token needed

## Status
Testing upload functionality.
"""
        
        test_file = "/tmp/test_claude_mcp_upload.md"
        with open(test_file, 'w') as f:
            f.write(test_content)
        
        print("Test file created:", test_file)
        success = uploader.upload_file(test_file, "Test Document")
        
        if success:
            print("\n✅ Test successful!")
        else:
            print("\n❌ Test failed")
            
    except RuntimeError as e:
        print(f"Setup error: {e}")


if __name__ == "__main__":
    test_uploader()
