# Quick Start Guide

Get started with Daily Notes Processor in 5 minutes!

## Prerequisites Check

Before starting, make sure you have:
- ✅ macOS computer
- ✅ Apple Notes with notes you want to process
- ✅ Quip account with API access
- ✅ Internet connection (for initial setup)

## Step-by-Step Setup

### 1. Run Setup Script (5 minutes)

```bash
cd daily-notes-processor
./setup.sh
```

This will:
- Check for required software
- Install Ollama and ffmpeg if needed
- Create Python virtual environment
- Install all dependencies
- Create configuration files

### 2. Configure Quip API Token (1 minute)

Get your Quip API token:
1. Go to https://quip.com
2. Click your profile → Settings → Developer
3. Generate a new API token
4. Copy the token

Add it to your `.env` file:
```bash
nano .env
```

Replace `your_quip_api_token_here` with your actual token, then save (Ctrl+O, Enter, Ctrl+X).

### 3. Start Ollama (30 seconds)

Open a new terminal window and run:
```bash
ollama serve
```

In another terminal, pull the model (first time only):
```bash
ollama pull llama3.2
```

Keep the `ollama serve` terminal running.

### 4. Create a Test Note (1 minute)

In Apple Notes:
1. Create a new note
2. Title it with today's date: `2026-01-16` (format: YYYY-MM-DD)
3. Move it to the "Work Knowledge" folder
4. Add some content:

```
Team Meeting Notes

Discussed Q1 goals and priorities.

Key Points:
- Launch new feature by March
- Hire 2 engineers
- Budget approved

Action Items:
- Schedule follow-up
- Review designs
```

### 5. Run the Processor (2 minutes)

```bash
./run.sh
```

The processor will:
1. Import your note from Apple Notes
2. Process any media (voice, images, tables)
3. Create a temporary markdown file
4. Open it for your review
5. Wait for your confirmation (type `yes`)
6. Enhance with AI
7. Upload to Quip

### 6. Check Quip

Go to your Quip workspace and look in the "Work Knowledge" folder. You should see your processed note!

## Daily Usage

Once set up, your daily workflow is:

1. **Morning**: Create a note in Apple Notes with today's date
2. **Throughout the day**: Add quick notes, voice memos, screenshots
3. **End of day**: Run `./run.sh`
4. **Review**: Check the temporary file, make edits if needed
5. **Confirm**: Type `yes` to process and upload
6. **Done**: Your knowledge is organized in Quip!

## Common Issues

### "Note not found"
- Check the note title is exactly today's date: `YYYY-MM-DD`
- Verify it's in the "Work Knowledge" folder
- Make sure the account in `config.yaml` matches your Apple Notes account

### "Ollama service is not running"
- Open a terminal and run: `ollama serve`
- Keep it running in the background

### "Permission denied"
- Go to System Preferences → Security & Privacy → Privacy → Automation
- Allow Terminal to control Apple Notes

### Quip upload fails
- Verify your API token in `.env`
- Check that "Work Knowledge" folder exists in Quip
- Your processed file is still saved locally in `output/`

## Tips

- **Voice Memos**: Just attach them to your note - they'll be transcribed automatically
- **Screenshots**: Add them to your note - text will be extracted
- **Tables**: Use tab-separated format for best results
- **Editing**: You can edit the temporary file before final processing
- **Backup**: All files are saved locally in `output/` directory

## Next Steps

- Read the full [README.md](README.md) for advanced features
- Customize settings in [config.yaml](config.yaml)
- Set up automated daily runs with cron
- Explore batch processing for multiple days

## Need Help?

1. Check [README.md](README.md) troubleshooting section
2. Review [plans/daily-notes-processor-plan.md](plans/daily-notes-processor-plan.md)
3. Test individual components to isolate issues

---

**You're all set! Happy note-taking! 📝✨**
