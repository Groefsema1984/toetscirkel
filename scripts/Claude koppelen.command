#!/bin/bash
# Dubbelklik één keer om ToetsCirkel blijvend aan je Claude-abonnement te koppelen.
# Waarom: ToetsCirkel start onzichtbaar bij het inloggen. Zo'n achtergrondproces kan de gewone Claude-inlog
# (in de macOS-sleutelhanger) vaak niet lezen, en dan staat er "Claude Code: niet ingelogd".
# Dit script maakt met 'claude setup-token' een sleutel die een jaar geldig is en via je abonnement loopt
# (geen betaald API-tegoed). De sleutel komt in een bestand dat alleen jij kunt lezen.
export PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:$PATH"
MAP="$HOME/Library/Application Support/ToetsCirkel"
BESTAND="$MAP/claude-token"
klaar() { echo; echo "$1"; echo; read -n 1 -s -r -p "Druk op een toets om dit venster te sluiten."; exit "${2:-0}"; }

command -v claude >/dev/null 2>&1 || klaar "Claude Code is niet gevonden. Start één keer Toetsconstructie om het te installeren." 1

echo "=== ToetsCirkel aan Claude koppelen ==="
echo
echo "1. Er opent zo een browser. Log in met je Claude-account en klik op 'Authorize'."
echo "2. Daarna staat hieronder een lange sleutel die begint met sk-ant-oat."
echo "   Selecteer die hele sleutel en kopieer hem (Cmd+C)."
echo
read -n 1 -s -r -p "Druk op een toets om te beginnen."
echo; echo
claude setup-token
echo
read -r -p "3. Plak de sleutel hier (Cmd+V) en druk op Enter: " TOKEN
TOKEN="$(printf '%s' "$TOKEN" | tr -d '[:space:]')"
case "$TOKEN" in
  sk-ant-*) ;;
  *) klaar "Dat lijkt geen goede sleutel (hij moet beginnen met sk-ant-). Er is niets veranderd. Probeer het opnieuw." 1 ;;
esac

mkdir -p "$MAP"
( umask 077; printf '%s\n' "$TOKEN" > "$BESTAND" )
chmod 600 "$BESTAND"
echo
if CLAUDE_CODE_OAUTH_TOKEN="$TOKEN" claude auth status --json 2>/dev/null | grep -q '"loggedIn": *true'; then
  echo "Gelukt: de sleutel werkt."
else
  echo "Opgeslagen. (Controleren lukte niet; kijk straks rechtsboven in Toetsconstructie.)"
fi

# ToetsCirkel opnieuw starten, zodat hij de sleutel gebruikt.
PIDS=$(lsof -ti tcp:5050 -sTCP:LISTEN 2>/dev/null)
if [ -n "$PIDS" ]; then
  kill $PIDS; sleep 2
  if [ -d "$HOME/Applications/ToetsCirkel.app" ]; then open -a "$HOME/Applications/ToetsCirkel.app"
  else echo "Start ToetsCirkel opnieuw met het icoon."; fi
fi
klaar "Klaar. Na ongeveer een jaar vraagt ToetsCirkel opnieuw om dit script te draaien."
