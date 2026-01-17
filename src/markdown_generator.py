"""
Markdown Generator Module

This module handles generating markdown files from processed content.
"""

import os
import re
from pathlib import Path
from datetime import datetime
from typing import Dict, Optional
from bs4 import BeautifulSoup


class MarkdownGenerator:
    """Generate markdown files from processed content."""
    
    def __init__(self, config: dict):
        """
        Initialize the markdown generator.
        
        Args:
            config: Configuration dictionary
        """
        self.temp_dir = Path(config['paths']['temp_dir'])
        self.output_dir = Path(config['paths']['output_dir'])
        
        # Create directories
        self.temp_dir.mkdir(parents=True, exist_ok=True)
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def generate_temp_markdown(self, content: str, date: datetime, metadata: Dict) -> str:
        """
        Generate temporary markdown file for user review.
        
        Args:
            content: Processed content
            date: Date of the note
            metadata: Processing metadata
            
        Returns:
            Path to temporary markdown file
        """
        # Use MMDDYYYY format for filename
        date_folder = date.strftime("%m%d%Y")
        filename = f"temp_{date_folder}.md"
        filepath = self.temp_dir / filename
        
        # Create markdown content with metadata
        date_str = date.strftime("%Y-%m-%d")
        markdown_content = self._format_markdown(content, date_str, metadata)
        
        # Write to file
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(markdown_content)
        
        print(f"\nTemporary markdown file created: {filepath}")
        return str(filepath)
    
    def generate_final_markdown(self, content: str, date: datetime) -> str:
        """
        Generate final markdown file after LLM enhancement.
        
        Args:
            content: Enhanced content
            date: Date of the note
            
        Returns:
            Path to final markdown file
        """
        # Use MMDDYYYY format for filename
        date_folder = date.strftime("%m%d%Y")
        filename = f"{date_folder}_knowledge.md"
        filepath = self.output_dir / filename
        
        # Add final formatting
        date_str = date.strftime("%Y-%m-%d")
        final_content = self._format_final_markdown(content, date_str)
        
        # Write to file
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(final_content)
        
        print(f"\nFinal markdown file created: {filepath}")
        return str(filepath)
    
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
            
            # Convert HTML tables to markdown
            for table in soup.find_all('table'):
                markdown_table = self._html_table_to_markdown(table)
                table.replace_with(markdown_table)
            
            # Remove base64 images but keep reference
            for img in soup.find_all('img'):
                src = img.get('src', '')
                if src.startswith('data:image'):
                    img.replace_with('\n\n[Image embedded]\n\n')
            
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
            
            return '\n\n' + '\n'.join(rows) + '\n\n'
        
        return ''
    
    def _format_markdown(self, content: str, date: str, metadata: Dict) -> str:
        """
        Format content as markdown with metadata.
        
        Args:
            content: Content to format
            date: Date string
            metadata: Processing metadata
            
        Returns:
            Formatted markdown string
        """
        # Clean HTML content for better readability
        cleaned_content = self._clean_html_content(content)
        
        markdown = f"""---
title: Daily Notes - {date}
date: {date}
processed: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
---

# Daily Notes - {date}

"""
        
        # Add processing summary if metadata exists
        if metadata:
            markdown += "## Processing Summary\n\n"
            
            if metadata.get('voice_transcriptions'):
                markdown += f"- Voice memos transcribed: {len(metadata['voice_transcriptions'])}\n"
            
            if metadata.get('ocr_extractions'):
                markdown += f"- Images processed (OCR): {len(metadata['ocr_extractions'])}\n"
            
            if metadata.get('generated_plots'):
                markdown += f"- Plots generated: {len(metadata['generated_plots'])}\n"
            
            markdown += "\n---\n\n"
        
        # Add cleaned content
        markdown += cleaned_content
        
        # Add footer
        markdown += f"\n\n---\n*Processed by Daily Notes Processor on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*\n"
        
        return markdown
    
    def _format_final_markdown(self, content: str, date: str) -> str:
        """
        Format final enhanced content.
        
        Args:
            content: Enhanced content
            date: Date string
            
        Returns:
            Formatted markdown string
        """
        markdown = f"""---
title: {date} - Work Knowledge
date: {date}
created: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
tags: [daily-notes, knowledge-base]
---

"""
        
        # Add enhanced content
        markdown += content
        
        return markdown
    
    def read_markdown(self, filepath: str) -> Optional[str]:
        """
        Read markdown file content.
        
        Args:
            filepath: Path to markdown file
            
        Returns:
            File content or None if failed
        """
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            print(f"Error reading markdown file: {e}")
            return None


def test_generator():
    """Test function for markdown generator."""
    config = {
        'paths': {
            'temp_dir': './temp',
            'output_dir': './output'
        }
    }
    
    generator = MarkdownGenerator(config)
    
    # Test content
    sample_content = """## Meeting Notes

Discussed Q1 roadmap with the team.

### Key Points
- Feature X is priority
- Budget approved
- Timeline: 3 months

### Action Items
- [ ] John to send specs
- [ ] Review budget allocation
- [ ] Schedule follow-up meeting
"""
    
    metadata = {
        'voice_transcriptions': [{'file': 'audio1.m4a', 'text': 'Sample transcription'}],
        'ocr_extractions': [],
        'generated_plots': [{'table_index': 0, 'plot_path': './temp/plots/plot1.png'}]
    }
    
    # Generate temp file
    temp_file = generator.generate_temp_markdown(
        sample_content,
        datetime.now(),
        metadata
    )
    
    print(f"\nTemp file created: {temp_file}")
    
    # Generate final file
    final_file = generator.generate_final_markdown(
        sample_content,
        datetime.now()
    )
    
    print(f"Final file created: {final_file}")


if __name__ == "__main__":
    test_generator()
