# -*- coding: utf-8 -*-
"""Zuinig met het Claude-abonnement.

ToetsCirkel kan niet zien hoeveel van je dag- of weeklimiet nog over is. Daarom begrenst het zelf wat het op de
achtergrond doet, zonder dat jij erom vroeg:
- klussen die niet dringend zijn (leerdoelcodes koppelen) draaien alleen 's nachts en hooguit een vast aantal
  Claude-vragen per dag en per week;
- het herkennen van een scan telt mee in de teller, maar wordt niet tegengehouden: jij zette die scan zelf neer;
- het nakijken zelf valt hierbuiten: dat start alleen als jij een scan neerzet.

Instellen in ToetsCirkel_data/instellingen.json (alles optioneel):
    {"claude_per_dag": 15, "claude_per_week": 60, "nacht_van": 1, "nacht_tot": 6}
"""
from __future__ import annotations

import json
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

from . import database

_SCRIPTS = Path(__file__).resolve().parent.parent.parent / "scripts"
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))
import paden  # noqa: E402

STANDAARD = {"claude_per_dag": 15, "claude_per_week": 60, "nacht_van": 1, "nacht_tot": 6}


class BudgetOp(Exception):
    """Het dag- of weekbudget voor Claude op de achtergrond is op; morgen (of volgende week) verder."""


def instellingen() -> dict:
    uit = dict(STANDAARD)
    try:
        uit.update({k: int(v) for k, v in json.loads((paden.DATA / "instellingen.json").read_text(encoding="utf-8")).items()
                    if k in STANDAARD})
    except (OSError, ValueError, TypeError):
        pass
    return uit


def _sleutel(dag: date) -> str:
    return f"claude_budget:{dag.isoformat()}"


def gebruikt(pad: Path | None = None, vandaag: date | None = None) -> dict:
    vandaag = vandaag or date.today()
    con = database.verbind(pad)
    try:
        dag = int(database.meta(con, _sleutel(vandaag)) or 0)
        week = sum(int(database.meta(con, _sleutel(vandaag - timedelta(days=i))) or 0) for i in range(7))
    finally:
        con.close()
    inst = instellingen()
    return {"dag": dag, "week": week, "max_dag": inst["claude_per_dag"], "max_week": inst["claude_per_week"]}


def tel(pad: Path | None = None, vandaag: date | None = None) -> None:
    vandaag = vandaag or date.today()
    con = database.verbind(pad)
    try:
        with con:
            database.zet_meta(con, _sleutel(vandaag), str(int(database.meta(con, _sleutel(vandaag)) or 0) + 1))
    finally:
        con.close()


def ruimte(pad: Path | None = None, vandaag: date | None = None) -> bool:
    g = gebruikt(pad, vandaag)
    return g["dag"] < g["max_dag"] and g["week"] < g["max_week"]


def is_nacht(nu: datetime | None = None) -> bool:
    inst, uur = instellingen(), (nu or datetime.now()).hour
    van, tot = inst["nacht_van"], inst["nacht_tot"]
    return van <= uur < tot if van <= tot else (uur >= van or uur < tot)


def begrensd(vraag_json, pad: Path | None = None, blokkeer: bool = True):
    """Wikkel vraag_json: elke vraag telt; met blokkeer=True stopt het (BudgetOp) als het budget op is."""
    def binnen(*a, **k):
        if blokkeer and not ruimte(pad):
            raise BudgetOp("Het budget voor Claude op de achtergrond is voor vandaag of deze week op.")
        tel(pad)
        return vraag_json(*a, **k)
    return binnen
