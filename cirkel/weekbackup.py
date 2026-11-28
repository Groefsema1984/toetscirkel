# -*- coding: utf-8 -*-
"""Wekelijkse back-up zolang ToetsCirkel draait.

Elke 6 uur kijkt dit of de nieuwste back-up in ToetsCirkel_data/backups ouder is dan 7 dagen.
Zo ja, dan maakt het een nieuwe (zelfde inhoud als scripts/backup.py) en ruimt het oude op.
Geen leerlinggegevens verlaten de Mac: de back-up blijft in de datamap.
"""
from __future__ import annotations

import logging
import sys
import threading
import time
from datetime import datetime, timedelta
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))
import backup  # noqa: E402
import paden  # noqa: E402

INTERVAL = timedelta(days=7)
CONTROLE_SEC = 6 * 3600
log = logging.getLogger("toetscirkel.backup")


def laatste(basis: Path) -> datetime | None:
    if not basis.exists():
        return None
    tijden = []
    for p in basis.iterdir():
        if p.is_dir() and p.name[:8].isdigit():
            try:
                tijden.append(datetime.strptime(p.name[:15], "%Y%m%d_%H%M%S"))
            except ValueError:
                pass
    return max(tijden) if tijden else None


def nodig(basis: Path, nu: datetime | None = None) -> bool:
    l = laatste(basis)
    return l is None or (nu or datetime.now()) - l >= INTERVAL


def controleer(basis: Path | None = None) -> Path | None:
    basis = basis or paden.DATA / "backups"
    if not nodig(basis):
        return None
    basis.mkdir(parents=True, exist_ok=True)
    doel = backup.maak_backup(basis)
    weg = backup.ruim_op(basis, backup.BEWAAR)
    log.info("wekelijkse back-up gemaakt: %s%s", doel.name, f" ({len(weg)} oude opgeruimd)" if weg else "")
    return doel


def start() -> None:
    def lus():
        time.sleep(120)                         # eerst rustig opstarten
        while True:
            try:
                controleer()
            except Exception as fout:           # een mislukte back-up mag de app nooit stoppen
                log.warning("wekelijkse back-up mislukt: %s", fout)
            time.sleep(CONTROLE_SEC)
    threading.Thread(target=lus, name="weekbackup", daemon=True).start()
