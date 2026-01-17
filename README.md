# Daily Notes Processor

A Python automation tool that processes daily quick notes from Apple Notes, enhances them with AI, and uploads them to Quip for knowledge management.

## 📦 Project Overview

This complete implementation includes:

### Core Python Modules (9 files)
- [`src/main.py`](src/main.py) - Main orchestrator with 8-step workflow
- [`src/apple_notes_importer.py`](src/apple_notes_importer.py) - Imports notes from Apple Notes via AppleScript
- [`src/voice_to_text.py`](src/voice_to_text.py) - Converts voice memos using OpenAI Whisper
- [`src/ocr_processor.py`](src/ocr_processor.py) - Extracts text from images using EasyOCR
- [`src/table_plotter.py`](src/table_plotter.py) - Detects tables and generates plots
- [`src/media_processor.py`](src/media_processor.py) - Orchestrates all media processing
- [`src/markdown_generator.py`](src/markdown_generator.py) - Creates markdown files
- [`src/llm_enhancer.py`](src/llm_enhancer.py) - Enhances content with Ollama LLM
- [`src/quip_uploader.py`](src/quip_uploader.py) - Uploads to Quip via API

### Configuration & Scripts
- [`config.yaml`](config.yaml) - Main configuration (account, models, paths)
- [`.env.example`](.env.example) - Template for API tokens
- [`requirements.txt`](requirements.txt) - Python dependencies
- [`setup.sh`](setup.sh) - Automated setup script (executable)
- [`run.sh`](run.sh) - Run script with pre-flight checks (executable)
- [`.gitignore`](.gitignore) - Git ignore rules

### Documentation
- [`QUICKSTART.md`](QUICKSTART.md) - 5-minute quick start guide
- [`plans/daily-notes-processor-plan.md`](plans/daily-notes-processor-plan.md) - Detailed technical plan

## Features

- 📝 **Apple Notes Integration** - Automatically imports notes by date
- 🎤 **Voice-to-Text** - Converts voice memos to text using OpenAI Whisper
- 🖼️ **OCR Processing** - Extracts text from screenshots and images
- 📊 **Auto-Plotting** - Detects tables and generates appropriate visualizations
- 🤖 **AI Enhancement** - Uses Ollama LLM to summarize, polish, and organize content
- ☁️ **Quip Upload** - Automatically uploads to your Quip workspace
- ✏️ **Manual Review** - Allows you to review and edit before final processing

## Workflow

```
Apple Notes → Process Media → Generate Temp File → User Review → 
LLM Enhancement → Upload to Quip
```

## Prerequisites

- **macOS** (for Apple Notes access)
- **Python 3.9+**
- **Ollama** (for LLM enhancement)
- **ffmpeg** (for audio conversion)
- **Quip account** with API access

## 🚀 Quick Start

For a fast setup, see [`QUICKSTART.md`](QUICKSTART.md) or run:

```bash
cd daily-notes-processor
./setup.sh    # Automated setup
./run.sh      # Run the processor
```

## Installation

### 1. Install System Dependencies

```bash
# Install Homebrew (if not already installed)
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install Ollama
brew install ollama

# Install ffmpeg
brew install ffmpeg
```

### 2. Set Up Ollama

```bash
# Start Ollama service
ollama serve

# In a new terminal, pull the model
ollama pull llama3.2
# or
ollama pull llama3.1
```

### 3. Clone/Download the Project

```bash
cd ~/Desktop
# If you have the project files, navigate to the directory
cd daily-notes-processor
```

### 4. Create Python Virtual Environment

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate
```

### 5. Install Python Dependencies

```bash
pip install -r requirements.txt
```

**Note:** Installing Whisper and EasyOCR may take several minutes as they download model files.

### 6. Configure the Application

#### a. Set Up Quip API Token

1. Log in to your Quip account
2. Go to Account Settings → Developer
3. Generate a new API token
4. Copy the token

#### b. Create Environment File

```bash
# Copy the example file
cp .env.example .env

# Edit the file and add your Quip API token
nano .env
```

Add your token:
```
QUIP_API_TOKEN=your_actual_token_here
```

#### c. Configure Settings (Optional)

Edit [`config.yaml`](config.yaml) to customize:
- Apple Notes account and folder
- Whisper model size (tiny, base, small, medium, large)
- OCR languages
- LLM model and parameters
- Output directories

### 7. Grant Permissions

macOS will prompt you to grant permissions:
- **Automation**: Allow Terminal/Python to control Apple Notes
- **Files and Folders**: Allow access to Desktop and Documents

Go to: **System Preferences → Security & Privacy → Privacy → Automation**

## Usage

### Basic Usage

1. Create a note in Apple Notes with today's date as the title (format: `YYYY-MM-DD`, e.g., `2026-01-16`)
2. Place the note in your configured folder (default: "Work Knowledge")
3. Add your content: text, voice memos, screenshots, tables
4. Run the processor:

```bash
# Make sure you're in the project directory and virtual environment is activated
cd daily-notes-processor
source venv/bin/activate

# Run the processor
python src/main.py
```

### What Happens

1. **Import** - Fetches today's note from Apple Notes
2. **Process** - Converts voice to text, extracts text from images, generates plots
3. **Review** - Opens a temporary markdown file for your review
4. **Confirm** - Type `yes` when satisfied with the content
5. **Enhance** - LLM polishes and organizes the content
6. **Upload** - Uploads final document to Quip

### Example Note Structure

In Apple Notes, create a note titled `2026-01-16` with content like:

```
Meeting with Product Team

Discussed Q1 roadmap and priorities.

Key decisions:
- Feature X is top priority
- Budget approved for 2 new hires
- Launch target: March 15

Performance Data:
Week    Users    Revenue
Week 1  1000     5000
Week 2  1200     6000
Week 3  1500     7500

[Voice memo attached]
[Screenshot of dashboard attached]
```

The processor will:
- Transcribe the voice memo
- Extract text from the screenshot
- Generate a plot from the table
- Organize everything into a structured document
- Upload to Quip

## Configuration

### Apple Notes Settings

```yaml
apple_notes:
  account: "your_email@example.com"
  folder: "Work Knowledge"
  date_format: "%Y-%m-%d"
```

### Media Processing

```yaml
media:
  voice_model: "base"  # Whisper model size
  ocr_languages: ["en"]  # Languages for OCR
  plot_style: "seaborn"
  plot_dpi: 300
```

### LLM Settings

```yaml
llm:
  provider: "ollama"
  model: "llama3.2"
  endpoint: "http://localhost:11434"
  temperature: 0.7
  max_tokens: 4000
```

## Troubleshooting

### "Note not found" Error

- Verify the note title matches today's date in format `YYYY-MM-DD`
- Check that the note is in the correct folder
- Confirm the account name in [`config.yaml`](config.yaml) matches your Apple Notes account

### "Ollama service is not running"

```bash
# Start Ollama in a separate terminal
ollama serve
```

### "ffmpeg not found"

```bash
brew install ffmpeg
```

### Permission Denied Errors

- Go to **System Preferences → Security & Privacy → Privacy**
- Grant permissions for Automation and Files/Folders

### Quip Upload Fails

- Verify your API token in [`.env`](.env)
- Check that the folder "Work Knowledge" exists in your Quip account
- Test your token with:

```bash
python src/quip_uploader.py
```

## Project Structure

```
daily-notes-processor/
├── README.md
├── requirements.txt
├── config.yaml
├── .env
├── src/
│   ├── __init__.py
│   ├── main.py                    # Main orchestrator
│   ├── apple_notes_importer.py    # Apple Notes extraction
│   ├── media_processor.py         # Media orchestration
│   ├── voice_to_text.py           # Voice transcription
│   ├── ocr_processor.py           # Image OCR
│   ├── table_plotter.py           # Table detection & plotting
│   ├── markdown_generator.py      # Markdown file creation
│   ├── llm_enhancer.py            # Ollama LLM integration
│   └── quip_uploader.py           # Quip API integration
├── temp/                          # Temporary files
├── output/                        # Final markdown files
└── plans/                         # Project documentation
```

## Advanced Usage

### Custom Date Processing

Process a specific date instead of today:

```python
# Edit src/main.py, change this line:
today = datetime.now()
# To:
today = datetime(2026, 1, 15)  # Process Jan 15, 2026
```

### Batch Processing

Create a script to process multiple days:

```bash
# Create process_range.sh
for i in {1..7}; do
    # Modify main.py to process date minus $i days
    python src/main.py
done
```

### Testing Individual Components

Each module can be tested independently:

```bash
# Test Apple Notes import
python src/apple_notes_importer.py

# Test voice transcription
python src/voice_to_text.py

# Test OCR
python src/ocr_processor.py

# Test table plotting
python src/table_plotter.py

# Test LLM enhancement
python src/llm_enhancer.py

# Test Quip upload
python src/quip_uploader.py
```

## Performance Tips

1. **Whisper Model Size**: Use `tiny` or `base` for faster processing, `medium` or `large` for better accuracy
2. **GPU Acceleration**: EasyOCR will use GPU if available (CUDA/MPS)
3. **Ollama Model**: `llama3.2` is faster, `llama3.1` may provide better quality

## Known Limitations

1. **Apple Notes Attachments**: Direct attachment export via AppleScript is limited. The current implementation identifies attachments but may require manual export for some file types.
2. **Table Detection**: Works best with tab-separated or pipe-separated tables. Complex tables may need manual formatting.
3. **Voice Quality**: Transcription accuracy depends on audio quality and Whisper model size.
4. **LLM Context**: Very long notes (>4000 tokens) may be truncated by the LLM.

## Workarounds

### Manual Attachment Export

If automatic attachment export doesn't work:

1. Manually export attachments from Apple Notes
2. Place them in `temp/attachments/`
3. Run the processor - it will detect and process them

### Alternative: Export Note as PDF

```bash
# Export note from Apple Notes as PDF
# Then use a PDF-to-text tool
```

## Future Enhancements

- [ ] Multi-day batch processing
- [ ] Custom markdown templates
- [ ] Auto-tagging based on content
- [ ] Search integration for past notes
- [ ] Web interface for configuration
- [ ] Scheduled automatic runs (cron)
- [ ] Cloud backup integration
- [ ] iOS Shortcuts integration

## Security Notes

- API tokens are stored in `.env` (not committed to git)
- All processing happens locally except Quip upload
- Temporary files are stored in `temp/` directory
- Consider adding `temp/` and `.env` to `.gitignore`

## Support

For issues or questions:
1. Check the troubleshooting section above
2. Review the detailed plan in [`plans/daily-notes-processor-plan.md`](plans/daily-notes-processor-plan.md)
3. Test individual components to isolate issues

## License

This project is for personal use. Modify as needed for your workflow.

## Acknowledgments

- **OpenAI Whisper** - Voice transcription
- **EasyOCR** - Text extraction from images
- **Ollama** - Local LLM inference
- **Quip** - Knowledge management platform

---

**Happy note-taking! 📝✨**
