#!/bin/bash
FILE_TARGET="grades.csv"
FOLDER_NAME="archive"
HISTORY_LOG="organizer.log"

if [ ! -f "$FILE_TARGET" ]; then
    echo "Error: grades.csv not found."
    exit 1
fi

if [ ! -d "$FOLDER_NAME" ]; then
    mkdir -p "$FOLDER_NAME"
    echo "Info: Created archive directory."
else
    echo "Info: Archive directory already exists."
fi

STAMP=$(date +"%Y%m%d-%H%M%S")
BACKUP_FILE="grades_${STAMP}.csv"
ARCHIVE_PATH="$FOLDER_NAME/$BACKUP_FILE"

mv "$FILE_TARGET" "$ARCHIVE_PATH"
touch "$FILE_TARGET"
echo "Info: Archived grades.csv -> $ARCHIVE_PATH"
echo "Info: Fresh empty grades.csv created."

echo "--------------------------------------------------" >> "$HISTORY_LOG"
echo "Timestamp     : $STAMP" >> "$HISTORY_LOG"
echo "Original file : $FILE_TARGET" >> "$HISTORY_LOG"
echo "Archived as   : $ARCHIVE_PATH" >> "$HISTORY_LOG"
echo "--------------------------------------------------" >> "$HISTORY_LOG"

echo "Done: Archiving complete."
