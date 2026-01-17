#!/usr/bin/env python3
"""Test HTML cleaning functionality."""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from bs4 import BeautifulSoup
import re

def clean_html_content(content: str) -> str:
    """Clean HTML content and convert to readable markdown."""
    try:
        # Parse HTML
        soup = BeautifulSoup(content, 'html.parser')
        
        # Extract text from HTML tables and convert to markdown
        for table in soup.find_all('table'):
            # Convert table to markdown format
            markdown_table = html_table_to_markdown(table)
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

def html_table_to_markdown(table) -> str:
    """Convert HTML table to markdown table."""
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

# Test with sample HTML
test_html = '''
<div><b><h1>2026-01-15</h1></b></div>
<div>This is my first note for daily knowledge</div>
<div><br></div>
<div>Today's stock trend</div>
<div><object><table cellspacing="0" cellpadding="0">
<tbody>
<tr><td>x</td><td>Y</td></tr>
<tr><td>1</td><td>10</td></tr>
<tr><td>2</td><td>20</td></tr>
<tr><td>3</td><td>30</td></tr>
<tr><td>4</td><td>40</td></tr>
</tbody>
</table></object></div>
'''

print('=== Original HTML ===')
print(test_html)
print()

cleaned = clean_html_content(test_html)
print('=== Cleaned Content ===')
print(cleaned)
print()

print('=== Stats ===')
print(f'Original: {len(test_html)} chars')
print(f'Cleaned: {len(cleaned)} chars')
print(f'Reduction: {100 - (len(cleaned) * 100 / len(test_html)):.1f}%')
