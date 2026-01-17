# Troubleshooting Guide

This guide addresses common issues you may encounter when using the Daily Notes Processor.

## Issue 1: Attachments Not Found

**Error:**
```
Error: Audio file not found: temp/attachments/attachment_1.m4a
Error: Image file not found: temp/attachments/attachment_2.jpeg
```

**Cause:** AppleScript cannot directly export attachments from Apple Notes (macOS limitation).

**Solution:**

### Option A: Manual Export (Recommended)

1. Run the export helper:
   ```bash
   cd ~/daily-notes-processor
   ./export_attachments.sh
   ```

2. Follow the on-screen instructions:
   - Open Apple Notes
   - Find your note (e.g., "2026-01-15")
   - Right-click each attachment → "Save Attachment..."
   - Save to: `~/daily-notes-processor/temp/attachments/`
   - Use clear names: `voice_memo_1.m4a`, `screenshot_1.jpeg`, etc.

3. Run the processor again:
   ```bash
   ./run.sh
   ```

### Option B: Drag and Drop

1. Create the attachments directory:
   ```bash
   mkdir -p ~/daily-notes-processor/temp/attachments/
   ```

2. Open Finder to that location:
   ```bash
   open ~/daily-notes-processor/temp/attachments/
   ```

3. In Apple Notes, drag attachments directly to the Finder window

4. Run the processor:
   ```bash
   ./run.sh
   ```

---

## Issue 2: Chinese Language Not Recognized

**Error:** Voice memos or images with Chinese text not being processed correctly.

**Solution:**

The config has been updated to support Chinese. Make sure you have:

1. **For Voice (Whisper):** Whisper automatically detects language, including Chinese. No changes needed.

2. **For OCR (EasyOCR):** Updated [`config.yaml`](config.yaml):
   ```yaml
   media:
     ocr_languages: ["en", "ch_sim"]  # English + Simplified Chinese
   ```

3. For Traditional Chinese, use:
   ```yaml
   media:
     ocr_languages: ["en", "ch_tra"]  # English + Traditional Chinese
   ```

4. For both:
   ```yaml
   media:
     ocr_languages: ["en", "ch_sim", "ch_tra"]
   ```

**Note:** First run with Chinese will download additional language models (~100MB).

---

## Issue 3: Ollama 404 Error

**Error:**
```
Error: Ollama API returned status 404
```

**Cause:** The model endpoint is incorrect or the model isn't pulled.

**Solution:**

1. Check if Ollama is running:
   ```bash
   curl http://localhost:11434/api/tags
   ```

2. If not running, start it:
   ```bash
   ollama serve
   ```

3. Pull the model (in a new terminal):
   ```bash
   ollama pull llama3.2
   ```

4. Verify the model is available:
   ```bash
   ollama list
   ```

5. If using a different model, update [`config.yaml`](config.yaml):
   ```yaml
   llm:
     model: "llama3.2"  # or llama3.1, mistral, etc.
   ```

---

## Issue 4: Quip 401 Error (Invalid Token)

**Error:**
```
Error creating document: 401
Response: {"error":"application_error","error_code":401,"error_description":"Invalid access_token"}
```

**Cause:** Invalid or missing Quip API token.

**Solution:**

1. Get a new Quip API token:
   - Go to https://quip.com
   - Click your profile → Settings → Developer
   - Click "Generate New Token"
   - Copy the token

2. Update your `.env` file:
   ```bash
   cd ~/daily-notes-processor
   nano .env
   ```

3. Replace the token:
   ```
   QUIP_API_TOKEN=your_actual_token_here
   ```

4. Save and exit (Ctrl+O, Enter, Ctrl+X)

5. Test the token:
   ```bash
   source venv/bin/activate
   python src/quip_uploader.py
   ```

---

## Issue 5: Quip Folder Not Found

**Error:**
```
Warning: Could not find folder 'Work Knowledge', creating document in root
```

**Cause:** The folder name in config doesn't match your Quip folder.

**Solution:**

1. Check your Quip folder name (exact spelling, case-sensitive)

2. Update [`config.yaml`](config.yaml):
   ```yaml
   quip:
     folder_name: "Your Exact Folder Name"
   ```

3. Or create the folder in Quip:
   - Go to Quip
   - Create a new folder named "Work Knowledge"

---

## Issue 6: Virtual Environment Not Activated

**Error:**
```
/bin/sh: python: command not found
```

**Cause:** Virtual environment not activated.

**Solution:**

Always use the `run.sh` script which handles activation:
```bash
./run.sh
```

Or manually activate:
```bash
source venv/bin/activate
python src/main.py
```

---

## Issue 7: Dependencies Not Installed

**Error:**
```
ModuleNotFoundError: No module named 'whisper'
```

**Cause:** Python dependencies not installed.

**Solution:**

1. Activate virtual environment:
   ```bash
   cd ~/daily-notes-processor
   source venv/bin/activate
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Or run setup again:
   ```bash
   ./setup.sh
   ```

---

## Issue 8: ffmpeg Not Found

**Error:**
```
Warning: ffmpeg not found. Please install ffmpeg to convert audio formats.
```

**Cause:** ffmpeg not installed.

**Solution:**

```bash
brew install ffmpeg
```

---

## Issue 9: Permission Denied

**Error:**
```
Permission denied when accessing Apple Notes
```

**Cause:** macOS hasn't granted automation permissions.

**Solution:**

1. Go to **System Preferences → Security & Privacy → Privacy**
2. Click **Automation** in the left sidebar
3. Find **Terminal** (or your terminal app)
4. Check the box next to **Notes**
5. Restart terminal and try again

---

## Issue 10: Note Not Found

**Error:**
```
Note '2026-01-15' not found in folder 'Work Knowledge'
```

**Cause:** Note doesn't exist or is in wrong folder/account.

**Solution:**

1. Verify note title matches date format exactly: `YYYY-MM-DD`
   - ✅ Correct: `2026-01-15`
   - ❌ Wrong: `Jan 15, 2026`, `2026/01/15`, `15-01-2026`

2. Check the note is in the correct folder:
   - Open Apple Notes
   - Verify folder name matches [`config.yaml`](config.yaml)

3. Check the account:
   - Verify account in [`config.yaml`](config.yaml) matches:
   ```yaml
   apple_notes:
     account: "your_email@apple.com"
     folder: "Work Knowledge"
   ```

---

## Complete Workflow Checklist

Use this checklist to ensure everything is set up correctly:

- [ ] Ollama is running (`ollama serve`)
- [ ] Model is pulled (`ollama pull llama3.2`)
- [ ] Virtual environment exists (`venv/` directory)
- [ ] Dependencies installed (`pip list | grep whisper`)
- [ ] `.env` file exists with valid Quip token
- [ ] Note exists in Apple Notes with today's date as title
- [ ] Note is in correct folder and account
- [ ] Attachments manually exported to `temp/attachments/`
- [ ] macOS permissions granted for automation

---

## Getting Help

If you're still having issues:

1. Check the main [README.md](README.md) for detailed setup instructions
2. Review the [QUICKSTART.md](QUICKSTART.md) guide
3. Test individual components:
   ```bash
   source venv/bin/activate
   python src/apple_notes_importer.py
   python src/voice_to_text.py
   python src/ocr_processor.py
   python src/llm_enhancer.py
   python src/quip_uploader.py
   ```

---

## Quick Fixes Summary

| Issue | Quick Fix |
|-------|-----------|
| Attachments not found | Run `./export_attachments.sh` and manually export |
| Chinese not recognized | Update `config.yaml` with `ch_sim` or `ch_tra` |
| Ollama 404 | Run `ollama serve` and `ollama pull llama3.2` |
| Quip 401 | Update `.env` with valid API token |
| Python not found | Use `./run.sh` instead of direct python command |
| Module not found | Run `pip install -r requirements.txt` |
| ffmpeg not found | Run `brew install ffmpeg` |
| Permission denied | Grant automation permissions in System Preferences |
| Note not found | Check date format is `YYYY-MM-DD` |

---

**Still stuck?** Review the detailed technical plan in [`plans/daily-notes-processor-plan.md`](plans/daily-notes-processor-plan.md)
