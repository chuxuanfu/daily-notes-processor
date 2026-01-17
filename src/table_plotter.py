"""
Table Plotter Module

This module handles detecting tables in text and generating appropriate plots.
"""

import re
import io
from pathlib import Path
from typing import Optional, Tuple, List
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from bs4 import BeautifulSoup


class TablePlotter:
    """Detect tables and generate plots."""
    
    def __init__(self, config: dict):
        """
        Initialize the table plotter.
        
        Args:
            config: Configuration dictionary containing media settings
        """
        self.plot_style = config['media']['plot_style']
        self.plot_dpi = config['media']['plot_dpi']
        # Use plots_dir if available, otherwise fall back to temp_dir/plots
        if 'plots_dir' in config['paths']:
            self.output_dir = Path(config['paths']['plots_dir'])
        else:
            self.output_dir = Path(config['paths']['temp_dir']) / 'plots'
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Set matplotlib style
        if self.plot_style == 'seaborn':
            sns.set_theme()
        else:
            plt.style.use(self.plot_style)
    
    def detect_tables(self, text: str) -> List[Tuple[str, int, int]]:
        """
        Detect tables in text content.
        
        Args:
            text: Text content to search
            
        Returns:
            List of tuples (table_text, start_pos, end_pos)
        """
        tables = []
        
        # Pattern 1: HTML tables
        html_tables = self._extract_html_tables(text)
        tables.extend(html_tables)
        
        # Pattern 2: Tab-separated or pipe-separated tables
        # Look for multiple lines with consistent separators
        lines = text.split('\n')
        
        i = 0
        while i < len(lines):
            line = lines[i].strip()
            
            # Check if line looks like a table row
            if self._is_table_row(line):
                # Collect consecutive table rows
                table_lines = [line]
                j = i + 1
                
                while j < len(lines) and self._is_table_row(lines[j].strip()):
                    table_lines.append(lines[j].strip())
                    j += 1
                
                # Need at least 2 rows to be a table
                if len(table_lines) >= 2:
                    table_text = '\n'.join(table_lines)
                    tables.append((table_text, i, j))
                    i = j
                    continue
            
            i += 1
        
        return tables
    
    def _extract_html_tables(self, text: str) -> List[Tuple[str, int, int]]:
        """
        Extract HTML tables from text.
        
        Args:
            text: Text content that may contain HTML tables
            
        Returns:
            List of tuples (table_csv_text, start_pos, end_pos)
        """
        tables = []
        
        try:
            soup = BeautifulSoup(text, 'html.parser')
            html_tables = soup.find_all('table')
            
            for idx, table in enumerate(html_tables):
                # Convert HTML table to CSV format
                rows = []
                for tr in table.find_all('tr'):
                    cells = []
                    for cell in tr.find_all(['td', 'th']):
                        # Get text and clean it
                        cell_text = cell.get_text(strip=True)
                        cells.append(cell_text)
                    if cells:
                        rows.append('\t'.join(cells))
                
                if len(rows) >= 2:  # At least header + 1 data row
                    table_text = '\n'.join(rows)
                    tables.append((table_text, idx, idx + 1))
                    print(f"  Found HTML table with {len(rows)} rows")
        
        except Exception as e:
            print(f"  Error extracting HTML tables: {e}")
        
        return tables
    
    def _is_table_row(self, line: str) -> bool:
        """
        Check if a line looks like a table row.
        
        Args:
            line: Line of text
            
        Returns:
            True if looks like table row
        """
        if not line:
            return False
        
        # Check for tab-separated values
        if '\t' in line and len(line.split('\t')) >= 2:
            return True
        
        # Check for pipe-separated values
        if '|' in line and len(line.split('|')) >= 2:
            return True
        
        # Check for comma-separated values (CSV)
        if ',' in line and len(line.split(',')) >= 2:
            # Make sure it's not just a sentence with commas
            parts = line.split(',')
            if len(parts) >= 3:  # At least 3 columns
                return True
        
        return False
    
    def parse_table(self, table_text: str) -> Optional[pd.DataFrame]:
        """
        Parse table text into a pandas DataFrame.
        
        Args:
            table_text: Text containing table data
            
        Returns:
            DataFrame or None if parsing failed
        """
        try:
            # Try different separators
            separators = ['\t', '|', ',']
            
            for sep in separators:
                if sep in table_text:
                    # Use StringIO to read as CSV
                    df = pd.read_csv(io.StringIO(table_text), sep=sep)
                    
                    # Clean up column names
                    df.columns = df.columns.str.strip()
                    
                    # Remove empty columns
                    df = df.loc[:, ~df.columns.str.match('Unnamed')]
                    
                    if not df.empty and len(df.columns) >= 2:
                        return df
            
            return None
            
        except Exception as e:
            print(f"Error parsing table: {e}")
            return None
    
    def generate_plot(self, df: pd.DataFrame, plot_name: str) -> Optional[str]:
        """
        Generate an appropriate plot for the data.
        
        Args:
            df: DataFrame containing the data
            plot_name: Name for the output plot file
            
        Returns:
            Path to saved plot or None if failed
        """
        if df is None or df.empty:
            return None
        
        try:
            # Determine best plot type
            plot_type = self._determine_plot_type(df)
            
            print(f"Generating {plot_type} plot for table data")
            
            # Create figure
            fig, ax = plt.subplots(figsize=(10, 6))
            
            if plot_type == 'line':
                self._create_line_plot(df, ax)
            elif plot_type == 'bar':
                self._create_bar_plot(df, ax)
            elif plot_type == 'scatter':
                self._create_scatter_plot(df, ax)
            elif plot_type == 'heatmap':
                self._create_heatmap(df, ax)
            else:
                # Default to bar plot
                self._create_bar_plot(df, ax)
            
            # Save plot
            output_path = self.output_dir / f"{plot_name}.png"
            plt.tight_layout()
            plt.savefig(output_path, dpi=self.plot_dpi, bbox_inches='tight')
            plt.close()
            
            print(f"  Plot saved to: {output_path}")
            return str(output_path)
            
        except Exception as e:
            print(f"Error generating plot: {e}")
            plt.close()
            return None
    
    def _determine_plot_type(self, df: pd.DataFrame) -> str:
        """
        Determine the best plot type for the data.
        
        Args:
            df: DataFrame to analyze
            
        Returns:
            Plot type: 'line', 'bar', 'scatter', or 'heatmap'
        """
        # Check if first column looks like dates/times
        first_col = df.iloc[:, 0]
        if self._is_temporal(first_col):
            return 'line'
        
        # Check if data is all numeric (good for heatmap)
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        if len(numeric_cols) == len(df.columns) and len(df) > 3 and len(df.columns) > 3:
            return 'heatmap'
        
        # Check if we have exactly 2 numeric columns (good for scatter)
        if len(numeric_cols) == 2:
            return 'scatter'
        
        # Default to bar plot
        return 'bar'
    
    def _is_temporal(self, series: pd.Series) -> bool:
        """Check if a series contains temporal data."""
        try:
            pd.to_datetime(series)
            return True
        except:
            return False
    
    def _create_line_plot(self, df: pd.DataFrame, ax):
        """Create a line plot."""
        x_col = df.columns[0]
        
        for col in df.columns[1:]:
            if pd.api.types.is_numeric_dtype(df[col]):
                ax.plot(df[x_col], df[col], marker='o', label=col)
        
        ax.set_xlabel(x_col)
        ax.set_ylabel('Value')
        ax.legend()
        ax.grid(True, alpha=0.3)
        plt.xticks(rotation=45)
    
    def _create_bar_plot(self, df: pd.DataFrame, ax):
        """Create a bar plot."""
        x_col = df.columns[0]
        
        # If multiple numeric columns, create grouped bar chart
        numeric_cols = [col for col in df.columns[1:] if pd.api.types.is_numeric_dtype(df[col])]
        
        if len(numeric_cols) == 1:
            ax.bar(df[x_col], df[numeric_cols[0]])
            ax.set_ylabel(numeric_cols[0])
        else:
            x = np.arange(len(df))
            width = 0.8 / len(numeric_cols)
            
            for i, col in enumerate(numeric_cols):
                offset = (i - len(numeric_cols)/2) * width + width/2
                ax.bar(x + offset, df[col], width, label=col)
            
            ax.set_xticks(x)
            ax.set_xticklabels(df[x_col])
            ax.legend()
        
        ax.set_xlabel(x_col)
        plt.xticks(rotation=45)
    
    def _create_scatter_plot(self, df: pd.DataFrame, ax):
        """Create a scatter plot."""
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        
        if len(numeric_cols) >= 2:
            ax.scatter(df[numeric_cols[0]], df[numeric_cols[1]], alpha=0.6)
            ax.set_xlabel(numeric_cols[0])
            ax.set_ylabel(numeric_cols[1])
            ax.grid(True, alpha=0.3)
    
    def _create_heatmap(self, df: pd.DataFrame, ax):
        """Create a heatmap."""
        numeric_df = df.select_dtypes(include=[np.number])
        sns.heatmap(numeric_df, annot=True, fmt='.2f', cmap='coolwarm', ax=ax)


def test_plotter():
    """Test function for table plotter."""
    config = {
        'media': {
            'plot_style': 'seaborn',
            'plot_dpi': 300
        },
        'paths': {
            'temp_dir': './temp'
        }
    }
    
    plotter = TablePlotter(config)
    
    # Test with sample table data
    sample_table = """Date\tValue1\tValue2
2024-01-01\t10\t20
2024-01-02\t15\t25
2024-01-03\t12\t22
2024-01-04\t18\t28"""
    
    df = plotter.parse_table(sample_table)
    if df is not None:
        print("Parsed DataFrame:")
        print(df)
        
        plot_path = plotter.generate_plot(df, "test_plot")
        print(f"\nPlot saved to: {plot_path}")
    else:
        print("Failed to parse table")


if __name__ == "__main__":
    test_plotter()
