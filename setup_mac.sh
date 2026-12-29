#!/bin/bash
# Sets the match saver to run every 3 hours on this Mac (and once right now).
DIR="$(cd "$(dirname "$0")" && pwd)"
PLIST="$HOME/Library/LaunchAgents/com.fc27.matchsaver.plist"
PY="$(command -v python3)"
if [ -z "$PY" ]; then echo "Python 3 not found. Run: xcode-select --install   then try again."; exit 1; fi
mkdir -p "$HOME/Library/LaunchAgents"
cat > "$PLIST" <<P
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
<key>Label</key><string>com.fc27.matchsaver</string>
<key>ProgramArguments</key><array><string>$PY</string><string>$DIR/fc27_sync.py</string></array>
<key>StartInterval</key><integer>10800</integer>
<key>RunAtLoad</key><true/>
<key>WorkingDirectory</key><string>$DIR</string>
</dict></plist>
P
launchctl unload "$PLIST" 2>/dev/null
launchctl load "$PLIST"
echo "Done! Matches will save to: $DIR/fc27_matches.csv (checks every 3 hours)."
echo "To stop it later:  launchctl unload \"$PLIST\""
