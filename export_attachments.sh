#!/bin/bash

# Manual Attachment Export Helper
# This script helps you manually export attachments from Apple Notes
# NOTE: This is the OLD manual method. Use ./quick_export.sh instead!

# Calculate date-based folder path
DATE_FOLDER=$(date +"%m%d%Y")
ATTACHMENTS_DIR="$HOME/Documents/Work_Knowledge/$DATE_FOLDER/Original/Attachments"

echo "=============================================="
echo "Apple Notes Attachment Export Helper"
echo "=============================================="
echo ""
echo "⚠️  RECOMMENDED: Use ./quick_export.sh instead for easier export!"
echo ""
echo "Due to AppleScript limitations, attachments need to be exported manually."
echo ""
echo "Steps to export attachments:"
echo ""
echo "1. Open Apple Notes"
echo "2. Find your note titled with today's date (e.g., 2026-01-15)"
echo "3. For each attachment (voice memo, image, etc.):"
echo "   - Right-click on the attachment"
echo "   - Select 'Save Attachment...'"
echo "   - Save to: $ATTACHMENTS_DIR"
echo ""
echo "4. Name the files clearly (e.g., voice_memo_1.m4a, screenshot_1.jpeg)"
echo ""
echo "5. After exporting all attachments, run ./run.sh again"
echo ""
echo "Current attachments directory:"
ls -lh "$ATTACHMENTS_DIR" 2>/dev/null || echo "  (directory is empty or doesn't exist)"
echo ""
echo "Press Enter when you've finished exporting attachments..."
read

echo ""
echo "Checking for attachments..."
if [ -d "$ATTACHMENTS_DIR" ]; then
    count=$(ls -1 "$ATTACHMENTS_DIR" 2>/dev/null | wc -l)
    if [ $count -gt 0 ]; then
        echo "✓ Found $count file(s) in attachments directory"
        echo ""
        echo "Files:"
        ls -lh "$ATTACHMENTS_DIR"
    else
        echo "⚠ No files found in attachments directory"
    fi
else
    echo "Creating attachments directory..."
    mkdir -p "$ATTACHMENTS_DIR"
fi

echo ""
echo "Ready to process! Run: ./run.sh"
