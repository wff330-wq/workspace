#!/bin/bash

# Novel chapter sender script
# Checks for new chapters and sends to Martin

NOVEL_DIR="/root/.openclaw/workspace/novel"
TELEGRAM_BOT_TOKEN="8792549209:AAGz1y3Lg-AfwFXRWAziC3Zzewtnkg_LCs0"
CHAT_ID="7094518607"

# Find the latest chapter file
LATEST_CHAPTER=$(ls -t $NOVEL_DIR/chapter_*.txt 2>/dev/null | head -1)

if [ -z "$LATEST_CHAPTER" ]; then
    exit 0
fi

# Get the chapter number
CHAPTER_NUM=$(basename "$LATEST_CHAPTER" | sed 's/chapter_//' | sed 's/.txt//')

# Check if this chapter was already sent
SENT_FILE="$NOVEL_DIR/.sent_chapters"

if ! grep -q "$CHAPTER_NUM" "$SENT_FILE" 2>/dev/null; then
    # Send the chapter
    curl -s -X POST "https://api.telegram.org/bot$TELEGRAM_BOT_TOKEN/sendDocument" \
        -F "chat_id=$CHAT_ID" \
        -F "document=@$LATEST_CHAPTER" \
        -F "caption=🦞 Chapter $CHAPTER_NUM 已送到！"
    
    # Mark as sent
    echo "$CHAPTER_NUM" >> "$SENT_FILE"
fi
