"""
LLM Enhancer Module

This module handles enhancing content using Ollama LLM.
"""

import requests
import json
import re
from typing import Optional, Dict
from bs4 import BeautifulSoup


class LLMEnhancer:
    """Enhance content using Ollama LLM."""
    
    def __init__(self, config: dict):
        """
        Initialize the LLM enhancer.
        
        Args:
            config: Configuration dictionary containing llm settings
        """
        self.model = config['llm']['model']
        self.endpoint = config['llm']['endpoint']
        self.temperature = config['llm']['temperature']
        self.max_tokens = config['llm']['max_tokens']
        
    def check_ollama_status(self) -> bool:
        """
        Check if Ollama service is running.
        
        Returns:
            True if Ollama is running, False otherwise
        """
        try:
            response = requests.get(f"{self.endpoint}/api/tags", timeout=5)
            return response.status_code == 200
        except requests.exceptions.RequestException:
            return False
    
    def enhance_content(self, content: str) -> Optional[str]:
        """
        Enhance content using LLM.
        
        Args:
            content: Original content to enhance
            
        Returns:
            Enhanced content or None if failed
        """
        if not self.check_ollama_status():
            print("Error: Ollama service is not running")
            print("Please start Ollama with: ollama serve")
            return None
        
        prompt = self._create_enhancement_prompt(content)
        
        try:
            print(f"Enhancing content with {self.model}...")
            
            response = requests.post(
                f"{self.endpoint}/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": self.temperature,
                        "num_predict": self.max_tokens
                    }
                },
                timeout=120  # 2 minutes timeout
            )
            
            if response.status_code == 200:
                result = response.json()
                enhanced_text = result.get('response', '').strip()
                print(f"Enhancement complete: {len(enhanced_text)} characters")
                return enhanced_text
            else:
                print(f"Error: Ollama API returned status {response.status_code}")
                return None
                
        except requests.exceptions.Timeout:
            print("Error: Request to Ollama timed out")
            return None
        except Exception as e:
            print(f"Error enhancing content: {e}")
            return None
    
    def _clean_html_content(self, content: str) -> str:
        """
        Clean HTML content and convert to readable markdown.
        
        Args:
            content: Content that may contain HTML
            
        Returns:
            Cleaned content
        """
        try:
            # Parse HTML
            soup = BeautifulSoup(content, 'html.parser')
            
            # Extract text from HTML tables and convert to markdown
            for table in soup.find_all('table'):
                # Convert table to markdown format
                markdown_table = self._html_table_to_markdown(table)
                table.replace_with(markdown_table)
            
            # Remove base64 images (they're too large for LLM)
            for img in soup.find_all('img'):
                src = img.get('src', '')
                if src.startswith('data:image'):
                    img.replace_with('[Image]')
            
            # Get clean text
            text = soup.get_text()
            
            # Clean up excessive whitespace
            text = re.sub(r'\n\s*\n\s*\n+', '\n\n', text)
            text = re.sub(r' +', ' ', text)
            
            return text.strip()
            
        except Exception as e:
            print(f"Warning: Error cleaning HTML: {e}")
            # Fall back to simple HTML tag removal
            text = re.sub(r'<[^>]+>', '', content)
            text = re.sub(r'\n\s*\n\s*\n+', '\n\n', text)
            return text.strip()
    
    def _html_table_to_markdown(self, table) -> str:
        """
        Convert HTML table to markdown table.
        
        Args:
            table: BeautifulSoup table element
            
        Returns:
            Markdown formatted table
        """
        rows = []
        for tr in table.find_all('tr'):
            cells = [cell.get_text(strip=True) for cell in tr.find_all(['td', 'th'])]
            if cells:
                rows.append('| ' + ' | '.join(cells) + ' |')
        
        if len(rows) > 0:
            # Add separator after header
            if len(rows) > 1:
                num_cols = len(rows[0].split('|')) - 2
                separator = '| ' + ' | '.join(['---'] * num_cols) + ' |'
                rows.insert(1, separator)
            
            return '\n' + '\n'.join(rows) + '\n'
        
        return ''
    
    def _create_enhancement_prompt(self, content: str) -> str:
        """
        Create the prompt for content enhancement.
        
        Args:
            content: Original content
            
        Returns:
            Formatted prompt
        """
        # Clean HTML content first
        cleaned_content = self._clean_html_content(content)
        
        prompt = f"""You are a knowledge management assistant. Transform these daily notes into a well-structured knowledge document.

CRITICAL RULES:
1. PRESERVE ALL IMAGE LINKS EXACTLY AS THEY ARE - Do not modify any ![...](file://...) markdown image syntax
2. PRESERVE ALL ABSOLUTE FILE PATHS - Keep all file:// URLs unchanged
3. Images and plots are already embedded with correct paths - keep them intact

IMPORTANT: Focus on the ACTUAL CONTENT (voice transcriptions, OCR text, tables, user notes), NOT the processing metadata.

Your task:
1. Write a brief executive summary of the ACTUAL CONTENT (what the user said/wrote, not what was processed)
2. Organize the user's content with clear hierarchical headings
3. Include ALL voice transcriptions and OCR text in appropriate sections
4. Keep ALL image references with their EXACT file:// paths
5. Keep the data table and ALL plot image references
6. Expand abbreviations and add context where helpful
7. Extract action items if any exist
8. Maintain all technical details and specific information
9. Format output in clean Markdown

IGNORE: "Processing Summary" section - this is metadata, not content

REMEMBER: Do NOT change any image paths or ![...](file://...) syntax!

Original notes:
---
{cleaned_content}
---

Enhanced knowledge document (preserve all image links):"""
        
        return prompt
    
    def summarize_content(self, content: str) -> Optional[str]:
        """
        Create a summary of the content.
        
        Args:
            content: Content to summarize
            
        Returns:
            Summary or None if failed
        """
        if not self.check_ollama_status():
            print("Error: Ollama service is not running")
            return None
        
        prompt = f"""Summarize the following content in 2-3 concise sentences. Focus on the key points and main takeaways.

Content:
---
{content}
---

Summary:"""
        
        try:
            response = requests.post(
                f"{self.endpoint}/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.5,
                        "num_predict": 200
                    }
                },
                timeout=60
            )
            
            if response.status_code == 200:
                result = response.json()
                return result.get('response', '').strip()
            else:
                return None
                
        except Exception as e:
            print(f"Error creating summary: {e}")
            return None


def test_enhancer():
    """Test function for LLM enhancer."""
    config = {
        'llm': {
            'model': 'llama3.2',
            'endpoint': 'http://localhost:11434',
            'temperature': 0.7,
            'max_tokens': 4000
        }
    }
    
    enhancer = LLMEnhancer(config)
    
    # Check status
    if enhancer.check_ollama_status():
        print("Ollama is running")
        
        # Test with sample content
        sample_content = """
        Meeting notes 2024-01-15
        - Discussed Q1 roadmap
        - Need to prioritize feature X
        - John will send specs by EOW
        - Budget approved for new hires
        """
        
        enhanced = enhancer.enhance_content(sample_content)
        if enhanced:
            print("\nEnhanced content:")
            print(enhanced)
    else:
        print("Ollama is not running. Please start it with: ollama serve")


if __name__ == "__main__":
    test_enhancer()
