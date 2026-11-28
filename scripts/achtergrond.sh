#!/bin/bash
# ToetsCirkel zonder venster starten (bij het inloggen, via ~/Library/LaunchAgents/nl.toetscirkel.plist).
# Geen browser, geen vragen. Draait ToetsCirkel al, dan doet dit niets. Logboek: ToetsCirkel_data/logs/.
cd "$(dirname "$0")/.." || exit 1
DOCS="$HOME/Documents"
export PATH="$DOCS/Toetsconstructie/.node/bin:$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:$PATH"
if curl -s -o /dev/null --max-time 2 "http://127.0.0.1:5050/api/toetscirkel"; then exit 0; fi
PY=""
for KANDIDAAT in "$DOCS/Oefentool/.venv/bin/python" "$DOCS/Toetsevaluatie/.venv/bin/python" "$DOCS/Toetsconstructie/.venv/bin/python" ".venv/bin/python"; do
  if [ -x "$KANDIDAAT" ]; then PY="$KANDIDAAT"; break; fi
done
[ -n "$PY" ] || { echo "Geen Python-omgeving gevonden; start één keer 'Start ToetsCirkel.command'."; exit 1; }
if [ -z "$ANTHROPIC_API_KEY" ]; then
  ANTHROPIC_API_KEY=$(security find-generic-password -a "$USER" -s "toetsevaluatie-anthropic" -w 2>/dev/null)
  [ -n "$ANTHROPIC_API_KEY" ] && export ANTHROPIC_API_KEY
fi
exec "$PY" -m cirkel.server
