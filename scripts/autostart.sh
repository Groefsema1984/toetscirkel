#!/bin/bash
# ToetsCirkel onzichtbaar laten starten bij het inloggen (eenmalig uitvoeren, ook voor collega's).
# - Bouwt ~/Applications/ToetsCirkel.app als echte Mac-app (AppleScript-applet). Alleen zo vraagt macOS
#   één keer "ToetsCirkel wil toegang tot je map Documenten"; een los script krijgt die vraag niet.
# - Maakt ~/Library/LaunchAgents/nl.toetscirkel.plist: bij het inloggen start de app stil, zonder venster of browser.
# Klik op het icoon om ToetsCirkel te openen. Uitzetten: launchctl bootout gui/$(id -u)/nl.toetscirkel
set -euo pipefail
HIER="$(cd "$(dirname "$0")" && pwd)"
APP="$HOME/Applications/ToetsCirkel.app"
PLIST="$HOME/Library/LaunchAgents/nl.toetscirkel.plist"
VLAG="$HOME/Library/Caches/ToetsCirkel/achtergrond"
mkdir -p "$HOME/Applications" "$HOME/Library/LaunchAgents" "$HOME/Library/Logs/ToetsCirkel" "$(dirname "$VLAG")"

# 1. De app bouwen. Het eigenlijke werk doet starter.sh (hetzelfde script als in scripts/ToetsCirkel.app).
if [ -e "$APP" ]; then
  BAK="$HOME/Library/Application Support/ToetsCirkel/oude_app_$(date +%Y%m%d%H%M%S).app"
  mkdir -p "$(dirname "$BAK")"; mv "$APP" "$BAK"; echo "Vorige app bewaard in $BAK"
fi
TMP="$(mktemp -d)"
cat > "$TMP/ToetsCirkel.applescript" <<'AS'
set starter to quoted form of (POSIX path of (path to resource "starter.sh"))
set vlag to quoted form of ((POSIX path of (path to home folder)) & "Library/Caches/ToetsCirkel/achtergrond")
set modus to "klik"
try
	do shell script "test -f " & vlag & " && rm -f " & vlag
	set modus to "--achtergrond"
end try
do shell script "/bin/bash " & starter & " " & modus & " >/dev/null 2>&1 || true"
AS
/usr/bin/osacompile -o "$APP" "$TMP/ToetsCirkel.applescript"
cp "$HIER/ToetsCirkel.app/Contents/MacOS/ToetsCirkel" "$APP/Contents/Resources/starter.sh"
chmod 755 "$APP/Contents/Resources/starter.sh"
cp "$HIER/ToetsCirkel.app/Contents/Resources/AppIcon.icns" "$APP/Contents/Resources/applet.icns"
/usr/libexec/PlistBuddy -c "Set :CFBundleIdentifier nl.toetscirkel.app" "$APP/Contents/Info.plist" 2>/dev/null \
  || /usr/libexec/PlistBuddy -c "Add :CFBundleIdentifier string nl.toetscirkel.app" "$APP/Contents/Info.plist"
/usr/libexec/PlistBuddy -c "Add :LSUIElement bool true" "$APP/Contents/Info.plist" 2>/dev/null || true
/usr/bin/codesign --force --deep --sign - "$APP"
rm -rf "$TMP"

# 2. De LaunchAgent: zet een vlag (= stil starten, geen browser) en open de app op de achtergrond.
[ -f "$PLIST" ] && cp -p "$PLIST" "$PLIST.bak-$(date +%Y%m%d%H%M%S)"
cat > "$PLIST" <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key><string>nl.toetscirkel</string>
  <key>ProgramArguments</key>
  <array>
    <string>/bin/sh</string><string>-c</string>
    <string>/usr/bin/touch "$VLAG" &amp;&amp; /usr/bin/open -g -j -a "$APP"</string>
  </array>
  <key>RunAtLoad</key><true/>
  <key>StandardOutPath</key><string>$HOME/Library/Logs/ToetsCirkel/launchagent.log</string>
  <key>StandardErrorPath</key><string>$HOME/Library/Logs/ToetsCirkel/launchagent.log</string>
</dict>
</plist>
PLIST
launchctl bootout "gui/$(id -u)/nl.toetscirkel" 2>/dev/null || true
launchctl bootstrap "gui/$(id -u)" "$PLIST"
echo "Klaar. macOS vraagt nu (of bij de eerste start) of ToetsCirkel bij je map Documenten mag: kies 'Sta toe'."
echo "Daarna start ToetsCirkel voortaan onzichtbaar bij het inloggen. Klik op het icoon in Apps om hem te openen."
