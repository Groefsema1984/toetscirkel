#!/bin/bash
# Dubbelklik één keer om ToetsCirkel blijvend aan je Claude-abonnement te koppelen.
# Waarom: ToetsCirkel start onzichtbaar bij het inloggen. Zo'n achtergrondproces kan de gewone Claude-inlog
# (in de macOS-sleutelhanger) vaak niet lezen, en dan staat er "Claude Code: niet ingelogd".
# Dit script maakt met 'claude setup-token' een sleutel die een jaar geldig is en via je abonnement loopt
# (geen betaald API-tegoed). De sleutel komt in een bestand dat alleen jij kunt lezen.
export PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:$PATH"
MAP="$HOME/Library/Application Support/ToetsCirkel"
BESTAND="$MAP/claude-token"
herstart() {
  # ToetsCirkel opnieuw starten, zodat hij de (nieuwe of verwijderde) sleutel gebruikt.
  PIDS=$(lsof -ti tcp:5050 -sTCP:LISTEN 2>/dev/null)
  [ -z "$PIDS" ] && return
  kill $PIDS; sleep 2
  if [ -d "$HOME/Applications/ToetsCirkel.app" ]; then open -g -a "$HOME/Applications/ToetsCirkel.app"
  else echo "Start ToetsCirkel opnieuw met het icoon."; fi
}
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
echo "3. Plak de sleutel hier (Cmd+V). Druk daarna TWEE keer op Enter."
echo "   (De sleutel staat soms over twee regels; dat is goed, alles wordt aan elkaar geplakt.)"
TOKEN=""
while IFS= read -r REGEL; do
  REGEL="$(printf '%s' "$REGEL" | tr -d '[:space:]')"
  [ -z "$REGEL" ] && [ -n "$TOKEN" ] && break
  TOKEN="$TOKEN$REGEL"
done
case "$TOKEN" in
  sk-ant-*) ;;
  *) klaar "Dat lijkt geen goede sleutel (hij moet beginnen met sk-ant-). Er is niets veranderd. Probeer het opnieuw." 1 ;;
esac

mkdir -p "$MAP"
( umask 077; printf '%s\n' "$TOKEN" > "$BESTAND" )
chmod 600 "$BESTAND"
echo
# Echt proberen (een heel kort vraagje via je abonnement): alleen zo blijkt of de sleutel klopt.
echo "Even controleren of de sleutel werkt ..."
if env -u ANTHROPIC_API_KEY -u ANTHROPIC_AUTH_TOKEN CLAUDE_CODE_OAUTH_TOKEN="$TOKEN" claude -p "Antwoord alleen met: ok" >/dev/null 2>&1; then
  echo "Gelukt: de sleutel werkt."
else
  rm -f "$BESTAND"; herstart
  klaar "De sleutel werkt niet (misschien is hij niet helemaal gekopieerd). Hij is weer verwijderd. Draai dit bestand opnieuw en kopieer de hele sleutel." 1
fi

herstart
klaar "Klaar. Na ongeveer een jaar vraagt ToetsCirkel opnieuw om dit script te draaien."
