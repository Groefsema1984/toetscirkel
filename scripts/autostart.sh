#!/bin/bash
# ToetsCirkel onzichtbaar laten starten bij het inloggen (eenmalig uitvoeren, ook voor collega's).
# - Zet ToetsCirkel.app in ~/Applications (dan kun je hem ook in het Dock zetten).
# - Maakt ~/Library/LaunchAgents/nl.toetscirkel.plist: bij het inloggen start de app stil, zonder venster of browser.
# De eerste keer vraagt macOS of ToetsCirkel bij de map Documenten mag: kies "Sta toe".
# Uitzetten: launchctl bootout gui/$(id -u)/nl.toetscirkel
set -euo pipefail
HIER="$(cd "$(dirname "$0")" && pwd)"
APP="$HOME/Applications/ToetsCirkel.app"
PLIST="$HOME/Library/LaunchAgents/nl.toetscirkel.plist"
mkdir -p "$HOME/Applications" "$HOME/Library/LaunchAgents" "$HOME/Library/Logs/ToetsCirkel"

if [ "$(cd "$APP" 2>/dev/null && pwd -P)" != "$(cd "$HIER/ToetsCirkel.app" && pwd -P)" ]; then
  /usr/bin/ditto "$HIER/ToetsCirkel.app" "$APP"
fi
[ -f "$PLIST" ] && cp -p "$PLIST" "$PLIST.bak-$(date +%Y%m%d%H%M%S)"
cat > "$PLIST" <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key><string>nl.toetscirkel</string>
  <key>ProgramArguments</key>
  <array>
    <string>/usr/bin/open</string><string>-g</string><string>-j</string><string>-a</string>
    <string>$APP</string><string>--args</string><string>--achtergrond</string>
  </array>
  <key>RunAtLoad</key><true/>
  <key>StandardOutPath</key><string>$HOME/Library/Logs/ToetsCirkel/launchagent.log</string>
  <key>StandardErrorPath</key><string>$HOME/Library/Logs/ToetsCirkel/launchagent.log</string>
</dict>
</plist>
PLIST
launchctl bootout "gui/$(id -u)/nl.toetscirkel" 2>/dev/null || true
launchctl bootstrap "gui/$(id -u)" "$PLIST"
echo "Klaar: ToetsCirkel start voortaan onzichtbaar bij het inloggen. Klik op het icoon om de app te openen."
