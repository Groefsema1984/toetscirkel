# -*- coding: utf-8 -*-
"""Vraagkwaliteit over alle toetsen heen.

Gangbare grenzen uit de toetsanalyse (Cito, CvTE):
- P-waarde (deel van de punten dat de klas haalde): onder 0,30 te moeilijk, boven 0,90 te makkelijk.
- Rir (samenhang van de vraag met de rest van de toets): onder 0,20 onderscheidt de vraag slecht,
  onder 0 is er iets mis (sterke leerlingen scoren lager dan zwakke: check het correctievoorschrift).
- Bij minder dan 5 leerlingen zijn Rit en Rir niet te berekenen; dan alleen de P-waarde.
Het oordeel is een signaal voor de docent, geen besluit: jij kijkt of de vraag moet blijven.
"""
from __future__ import annotations

TE_MOEILIJK, TE_MAKKELIJK, RIR_ZWAK = 0.30, 0.90, 0.20


def oordeel(v: dict) -> list[str]:
    uit = []
    p, rir = v.get("p"), v.get("rir")
    if p is not None and p < TE_MOEILIJK:
        uit.append("te moeilijk")
    if p is not None and p > TE_MAKKELIJK:
        uit.append("te makkelijk")
    if rir is not None and rir < 0:
        uit.append("negatieve Rir: check het correctievoorschrift")
    elif rir is not None and rir < RIR_ZWAK:
        uit.append("onderscheidt slecht")
    return uit


def overzicht(stats: list[tuple[dict, dict]]) -> dict:
    """stats: lijst van (toets, statistiek). Geeft per toets de vragen met een signaal en totalen."""
    toetsen, totaal, met_signaal = [], 0, 0
    for toets, stat in stats:
        vragen = []
        for v in stat["vragen"]:
            totaal += 1
            o = oordeel(v)
            if o:
                met_signaal += 1
                vragen.append({**v, "oordeel": o})
        toetsen.append({"toets_id": toets["toets_id"], "datum": toets.get("datum") or "",
                        "n": stat.get("n"), "aantal": len(stat["vragen"]), "vragen": vragen})
    return {"toetsen": toetsen, "totaal": totaal, "met_signaal": met_signaal}
