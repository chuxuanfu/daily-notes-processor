#!/usr/bin/osascript

-- Automated Attachment Export Assistant for Apple Notes
-- Simplified version to avoid type conversion errors

on run
    set noteTitle to do shell script "date '+%Y-%m-%d'"
    set accountName to "chuxuan_fu@apple.com"
    set folderName to "Work Knowledge"
    set exportPath to (do shell script "echo $HOME") & "/daily-notes-processor/temp/attachments/"
    
    -- Ensure export directory exists
    do shell script "mkdir -p " & quoted form of exportPath
    
    tell application "Notes"
        activate
        delay 0.5
        
        try
            -- Get the account and folder
            set myAccount to account accountName
            set myFolder to folder folderName of myAccount
            
            -- Get all notes in the folder
            set allNotes to every note of myFolder
            
            -- Find the note with matching title
            set targetNote to missing value
            repeat with eachNote in allNotes
                try
                    set noteName to name of eachNote
                    if noteName = noteTitle then
                        set targetNote to eachNote
                        exit repeat
                    end if
                end try
            end repeat
            
            -- Check if note was found
            if targetNote is missing value then
                display dialog "Note '" & noteTitle & "' not found in folder '" & folderName & "'." & return & return & "Please create a note with today's date as the title." buttons {"OK"} default button 1 with icon stop
                return
            end if
            
            -- Show the note
            show targetNote
            delay 1
            
            -- Get attachments
            set noteAttachments to attachments of targetNote
            set numAttachments to count of noteAttachments
            
            -- Check if there are attachments
            if numAttachments = 0 then
                display dialog "No attachments found in this note." & return & return & "Add voice memos, images, or other files to your note first." buttons {"OK"} default button 1 with icon note
                return
            end if
            
            -- Build list of attachment names
            set attachmentNames to ""
            repeat with i from 1 to numAttachments
                try
                    set currentAttachment to item i of noteAttachments
                    set attachmentName to name of currentAttachment
                    set attachmentNames to attachmentNames & "• " & attachmentName & return
                end try
            end repeat
            
            -- Show instructions
            set instructionText to "Found " & numAttachments & " attachment(s):" & return & return
            set instructionText to instructionText & attachmentNames & return
            set instructionText to instructionText & "INSTRUCTIONS:" & return
            set instructionText to instructionText & "1. Right-click each attachment" & return
            set instructionText to instructionText & "2. Select 'Save Attachment...'" & return
            set instructionText to instructionText & "3. Save to the folder that will open" & return & return
            set instructionText to instructionText & "Click 'Open Folder' to begin."
            
            set userResponse to button returned of (display dialog instructionText buttons {"Cancel", "Open Folder"} default button 2 with icon note)
            
            if userResponse = "Open Folder" then
                -- Open the export folder
                do shell script "open " & quoted form of exportPath
                
                -- Show completion dialog
                delay 1
                display dialog "Export folder is now open." & return & return & "Save all " & numAttachments & " attachment(s) to this folder, then click 'Done'." buttons {"Done"} default button 1 with icon note
                
                -- Check how many files were exported
                set exportedCount to do shell script "ls -1 " & quoted form of exportPath & " 2>/dev/null | wc -l | tr -d ' '"
                
                if exportedCount > "0" then
                    display dialog "✓ Success!" & return & return & "Found " & exportedCount & " file(s) in export folder." & return & return & "You can now run ./run.sh to process your notes." buttons {"OK"} default button 1 with icon note
                else
                    display dialog "⚠ No files found yet." & return & return & "Make sure you saved the attachments to:" & return & exportPath buttons {"OK"} default button 1 with icon caution
                end if
            end if
            
        on error errMsg number errNum
            display dialog "Error: " & errMsg & return & "Error number: " & errNum buttons {"OK"} default button 1 with icon stop
        end try
    end tell
end run
