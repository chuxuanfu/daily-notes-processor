"""
Quip Uploader Module

This module handles uploading markdown files to Quip using MCP (Model Context Protocol).
Falls back to direct API if MCP is not available.
"""

import os
import json
import subprocess
import requests
from typing import Optional, Dict
from pathlib import Path


class QuipUploader:
    """Upload documents to Quip using MCP or direct API."""
    
    def __init__(self, config: dict):
        """
        Initialize the Quip uploader.
        
        Args:
            config: Configuration dictionary containing quip settings
        """
        self.folder_name = config['quip']['folder_name']
        token_env = config['quip']['api_token_env']
        self.api_token = os.getenv(token_env)
        
        if not self.api_token:
            raise ValueError(f"Quip API token not found in environment variable: {token_env}")
        
        self.base_url = "https://platform.quip.com/1"
        self.headers = {
            "Authorization": f"Bearer {self.api_token}"
        }
        
        # Check if MCP is available
        self.use_mcp = self._check_mcp_available()
        if self.use_mcp:
            print("Using Quip MCP for upload")
        else:
            print("MCP not available, using direct Quip API")
    
    def _check_mcp_available(self) -> bool:
        """
        Check if Quip MCP service is available.
        
        Returns:
            True if MCP is available, False otherwise
        """
        try:
            # Try to check if MCP server is configured
            # This is a simple check - in production you'd want more robust detection
            result = subprocess.run(
                ['which', 'mcp'],
                capture_output=True,
                text=True,
                timeout=5
            )
            return result.returncode == 0
        except:
            return False
    
    def _upload_via_mcp(self, file_path: str, title: str) -> Optional[str]:
        """
        Upload document via MCP.
        
        Args:
            file_path: Path to markdown file
            title: Document title
            
        Returns:
            Document ID or None if failed
        """
        try:
            print(f"Uploading via MCP: {title}")
            
            # Read file content
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Use MCP to create document
            # Note: This is a placeholder - actual MCP integration would depend on
            # how the Quip MCP server is configured in Claude Desktop
            mcp_request = {
                "method": "quip.create_document",
                "params": {
                    "title": title,
                    "content": content,
                    "folder": self.folder_name,
                    "format": "markdown"
                }
            }
            
            # In a real MCP integration, this would go through the MCP protocol
            # For now, we'll fall back to direct API
            print("MCP integration placeholder - falling back to direct API")
            return None
            
        except Exception as e:
            print(f"Error uploading via MCP: {e}")
            return None
    
    def get_folder_id(self) -> Optional[str]:
        """
        Get the folder ID for the target folder.
        
        Returns:
            Folder ID or None if not found
        """
        try:
            # Get user's folders
            response = requests.get(
                f"{self.base_url}/folders",
                headers=self.headers,
                timeout=30
            )
            
            if response.status_code != 200:
                print(f"Error getting folders: {response.status_code}")
                return None
            
            folders = response.json()
            
            # Search for target folder
            for folder_id, folder_data in folders.items():
                if folder_data.get('folder', {}).get('title') == self.folder_name:
                    return folder_id
            
            print(f"Folder '{self.folder_name}' not found")
            return None
            
        except Exception as e:
            print(f"Error getting folder ID: {e}")
            return None
    
    def create_document(self, title: str, content: str, folder_id: Optional[str] = None) -> Optional[str]:
        """
        Create a new document in Quip.
        
        Args:
            title: Document title
            content: Document content (HTML or Markdown)
            folder_id: Optional folder ID to place document in
            
        Returns:
            Document ID or None if failed
        """
        try:
            print(f"Creating Quip document: {title}")
            
            # Prepare request data
            data = {
                "title": title,
                "content": content,
                "format": "markdown"
            }
            
            if folder_id:
                data["member_ids"] = folder_id
            
            # Create document
            response = requests.post(
                f"{self.base_url}/threads/new-document",
                headers=self.headers,
                data=data,
                timeout=60
            )
            
            if response.status_code == 200:
                result = response.json()
                doc_id = result.get('thread', {}).get('id')
                doc_url = result.get('thread', {}).get('link')
                
                print(f"Document created successfully!")
                print(f"Document ID: {doc_id}")
                print(f"Document URL: {doc_url}")
                
                return doc_id
            else:
                print(f"Error creating document: {response.status_code}")
                print(f"Response: {response.text}")
                return None
                
        except Exception as e:
            print(f"Error creating document: {e}")
            return None
    
    def upload_file(self, file_path: str, title: str) -> Optional[str]:
        """
        Upload a markdown file to Quip.
        
        Args:
            file_path: Path to markdown file
            title: Document title
            
        Returns:
            Document ID or None if failed
        """
        if not os.path.exists(file_path):
            print(f"Error: File not found: {file_path}")
            return None
        
        # Try MCP first if available
        if self.use_mcp:
            doc_id = self._upload_via_mcp(file_path, title)
            if doc_id:
                return doc_id
            print("MCP upload failed, falling back to direct API")
        
        # Fall back to direct API
        # Read file content
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
        except Exception as e:
            print(f"Error reading file: {e}")
            return None
        
        # Get folder ID
        folder_id = self.get_folder_id()
        if not folder_id:
            print(f"Warning: Could not find folder '{self.folder_name}', creating document in root")
        
        # Create document
        return self.create_document(title, content, folder_id)
    
    def update_document(self, doc_id: str, content: str) -> bool:
        """
        Update an existing document.
        
        Args:
            doc_id: Document ID to update
            content: New content
            
        Returns:
            True if successful, False otherwise
        """
        try:
            print(f"Updating Quip document: {doc_id}")
            
            response = requests.post(
                f"{self.base_url}/threads/edit-document",
                headers=self.headers,
                data={
                    "thread_id": doc_id,
                    "content": content,
                    "format": "markdown"
                },
                timeout=60
            )
            
            if response.status_code == 200:
                print("Document updated successfully!")
                return True
            else:
                print(f"Error updating document: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"Error updating document: {e}")
            return False


def test_uploader():
    """Test function for Quip uploader."""
    # Load environment variables
    from dotenv import load_dotenv
    load_dotenv()
    
    config = {
        'quip': {
            'folder_name': 'Work Knowledge',
            'api_token_env': 'QUIP_API_TOKEN'
        }
    }
    
    try:
        uploader = QuipUploader(config)
        
        # Test with sample content
        sample_content = """# Test Document

This is a test document created by the Daily Notes Processor.

## Features
- Markdown support
- Automatic upload
- Folder organization

## Next Steps
- Test with real notes
- Verify formatting
"""
        
        doc_id = uploader.create_document("Test Document", sample_content)
        
        if doc_id:
            print(f"\nTest successful! Document ID: {doc_id}")
        else:
            print("\nTest failed")
            
    except ValueError as e:
        print(f"Configuration error: {e}")
        print("Please set QUIP_API_TOKEN in your .env file")


if __name__ == "__main__":
    test_uploader()
