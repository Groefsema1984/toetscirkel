#!/bin/bash
# Dubbelklik om ToetsCirkel te stoppen (bijvoorbeeld na een update). Klik daarna op het icoon om hem weer te starten.
PIDS=$(lsof -ti tcp:5050 -sTCP:LISTEN 2>/dev/null)
if [ -n "$PIDS" ]; then kill $PIDS; echo "ToetsCirkel is gestopt."; else echo "ToetsCirkel draaide niet."; fi
sleep 2
