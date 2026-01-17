#!/bin/bash

# Configuration Wizard for Daily Notes Processor
# This script helps users configure the project for first-time use

set -e

echo "=============================================="
echo "Daily Notes Processor - Configuration Wizard"
echo "=============================================="
echo ""

# Function to detect Apple Notes accounts
detect_apple_accounts() {
    echo "Detecting your Apple Notes accounts..."
    
    accounts=$(osascript -e 'tell application "Notes"
        set accountList to {}
        repeat with acc in accounts
            set end of accountList to name of acc
        end repeat
        return accountList
    end tell' 2>/dev/null)
    
    if [ -z "$accounts" ]; then
        echo "Could not detect Apple Notes accounts automatically."
        return 1
    fi
    
    echo "$accounts"
    return 0
}

# Function to list folders in an account
list_folders() {
    local account_name="$1"
    
    folders=$(osascript -e "tell application \"Notes\"
        set folderList to {}
        try
            set myAccount to account \"$account_name\"
            repeat with fld in folders of myAccount
                set end of folderList to name of fld
            end repeat
        end try
        return folderList
    end tell" 2>/dev/null)
    
    echo "$folders"
}

echo "Step 1: Apple Notes Account"
echo "----------------------------"

# Try to detect accounts
if accounts=$(detect_apple_accounts); then
    echo "Found Apple Notes accounts:"
    echo "$accounts" | tr ',' '\n' | nl
    echo ""
    read -p "Enter the number of your account (or press Enter for first one): " account_choice
    
    if [ -z "$account_choice" ]; then
        account_choice=1
    fi
    
    # Extract the chosen account
    APPLE_ACCOUNT=$(echo "$accounts" | tr ',' '\n' | sed -n "${account_choice}p" | xargs)
else
    echo "Please enter your Apple Notes account email:"
    read -p "Account: " APPLE_ACCOUNT
fi

echo "Selected account: $APPLE_ACCOUNT"
echo ""

echo "Step 2: Apple Notes Folder"
echo "--------------------------"
echo "Detecting folders in your account..."

if folders=$(list_folders "$APPLE_ACCOUNT"); then
    echo "Found folders:"
    echo "$folders" | tr ',' '\n' | nl
    echo ""
    read -p "Enter folder number (or type a new folder name): " folder_choice
    
    if [[ "$folder_choice" =~ ^[0-9]+$ ]]; then
        APPLE_FOLDER=$(echo "$folders" | tr ',' '\n' | sed -n "${folder_choice}p" | xargs)
    else
        APPLE_FOLDER="$folder_choice"
    fi
else
    echo "Could not detect folders. Please enter folder name:"
    read -p "Folder: " APPLE_FOLDER
fi

echo "Selected folder: $APPLE_FOLDER"
echo ""

echo "Step 3: Output Location"
echo "-----------------------"
echo "Where should processed notes be saved?"
echo "Default: ~/Documents/Work_Knowledge"
echo ""
read -p "Output directory (press Enter for default): " output_dir

if [ -z "$output_dir" ]; then
    OUTPUT_DIR="~/Documents/Work_Knowledge"
else
    OUTPUT_DIR="$output_dir"
fi

echo "Output directory: $OUTPUT_DIR"
echo ""

echo "Step 4: LLM Model"
echo "-----------------"
echo "Which Ollama model would you like to use?"
echo "Common options: llama3.2, llama3.1:8b, mistral, qwen2.5"
echo ""
read -p "Model name (press Enter for llama3.2): " llm_model

if [ -z "$llm_model" ]; then
    LLM_MODEL="llama3.2"
else
    LLM_MODEL="$llm_model"
fi

echo "LLM model: $LLM_MODEL"
echo ""

# Update config.yaml
echo "Updating configuration..."

cat > config.yaml << EOF
# Apple Notes Configuration
apple_notes:
  account: "$APPLE_ACCOUNT"
  folder: "$APPLE_FOLDER"
  date_format: "%Y-%m-%d"  # e.g., 2026-01-15

# Media Processing
media:
  voice_model: "base"  # Whisper model: tiny, base, small, medium, large
  ocr_languages: ["en", "ch_sim"]  # EasyOCR languages (en=English, ch_sim=Simplified Chinese)
  plot_style: "seaborn"  # matplotlib style
  plot_dpi: 300
  supported_audio_formats: [".m4a", ".mp3", ".wav", ".aac"]
  supported_image_formats: [".png", ".jpg", ".jpeg", ".heic"]

# LLM Configuration
llm:
  provider: "ollama"
  model: "$LLM_MODEL"
  endpoint: "http://localhost:11434"
  temperature: 0.7
  max_tokens: 4000

# Paths
# Structure: $OUTPUT_DIR/MMDDYYYY/
#   - Original/ (temp markdown file)
#   - Original/Attachments/ (voice memos, images)
#   - Original/Plots/ (generated charts)
#   - MMDDYYYY_knowledge.md (final processed file)
paths:
  base_dir: "$OUTPUT_DIR"
  date_folder_format: "%m%d%Y"  # e.g., "01162026"
EOF

echo "✓ Configuration saved to config.yaml"
echo ""

# Create output directory
expanded_dir=$(eval echo "$OUTPUT_DIR")
mkdir -p "$expanded_dir"
echo "✓ Created output directory: $expanded_dir"
echo ""

echo "=============================================="
echo "Configuration Complete!"
echo "=============================================="
echo ""
echo "Summary:"
echo "  Apple Account: $APPLE_ACCOUNT"
echo "  Apple Folder: $APPLE_FOLDER"
echo "  Output Directory: $OUTPUT_DIR"
echo "  LLM Model: $LLM_MODEL"
echo ""
echo "Next steps:"
echo "1. Make sure Ollama is installed and running:"
echo "   ollama serve"
echo ""
echo "2. Pull the LLM model if you haven't:"
echo "   ollama pull $LLM_MODEL"
echo ""
echo "3. Run the processor:"
echo "   ./run.sh"
echo ""
echo "You can reconfigure anytime by running:"
echo "   ./configure.sh"
echo ""
