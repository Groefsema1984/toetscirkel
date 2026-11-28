# -*- coding: utf-8 -*-
"""AI-nakijken ijken: hoe vaak geeft de AI dezelfde score als de docent?

De docent kijkt eerst zelf na; de AI leest die score en geeft daarnaast een eigen score. Per vraag
vergelijken we de AI-score met het oordeel van de docent (een besluit van de docent gaat voor, anders
de gelezen docentscore). Vragen zonder docentoordeel tellen niet mee.

Alles gebeurt lokaal, zonder Claude. Er komen geen namen in het overzicht.
"""
from __future__ import annotations

from collections import defaultdict

ZELFDE = 0.01         # verschil kleiner dan dit telt als 'eens'
DICHTBIJ = 0.5        # tot een halve punt verschil: 'bijna eens'
BETROUWBAAR = 0.90    # vanaf 90% eens: hier kun je de AI goed vertrouwen
WEINIG = 10           # minder vergelijkingen: nog geen oordeel


def docentoordeel(v: dict) -> float | None:
    if v.get("ontbreekt"):
        return None
    if v.get("besluit") and v.get("definitief") is not None:
        return float(v["definitief"])
    if v.get("docent") is not None:
        return float(v["docent"])
    return None


def paren(s: dict):
    """(vraag, ai, docent) voor elke vraag met een docentoordeel in één sessie."""
    for l in (s.get("leerlingen") or {}).values():
        for v in (l.get("vragen") or {}).values():
            d = docentoordeel(v)
            if d is not None and v.get("ai") is not None:
                yield v, float(v["ai"]), d


class Teller:
    def __init__(self):
        self.n = self.eens = self.dichtbij = 0
        self.hoger = self.lager = 0
        self.som_verschil = 0.0

    def tel(self, ai: float, docent: float) -> None:
        verschil = ai - docent
        self.n += 1
        self.som_verschil += abs(verschil)
        if abs(verschil) < ZELFDE:
            self.eens += 1
        elif verschil > 0:
            self.hoger += 1
        else:
            self.lager += 1
        if abs(verschil) <= DICHTBIJ + 1e-9:
            self.dichtbij += 1

    def uit(self, naam) -> dict:
        pct = round(100 * self.eens / self.n) if self.n else None
        oordeel = ("te weinig gegevens" if self.n < WEINIG else
                   "betrouwbaar" if self.eens / self.n >= BETROUWBAAR else
                   "redelijk" if self.eens / self.n >= 0.75 else "zelf nakijken")
        return {"naam": naam, "n": self.n, "eens_pct": pct,
                "dichtbij_pct": round(100 * self.dichtbij / self.n) if self.n else None,
                "ai_hoger": self.hoger, "ai_lager": self.lager,
                "gem_verschil": round(self.som_verschil / self.n, 2) if self.n else None, "oordeel": oordeel}


def overzicht(sessies: list[dict]) -> dict:
    totaal = Teller()
    groepen = {k: defaultdict(Teller) for k in ("toets", "bloom", "zekerheid", "max", "label")}
    per_vraag = defaultdict(Teller)
    for s in sessies:
        tid = s.get("toets_id", "")
        for v, ai, docent in paren(s):
            totaal.tel(ai, docent)
            groepen["toets"][tid].tel(ai, docent)
            groepen["bloom"][v.get("bloom") or "onbekend"].tel(ai, docent)
            groepen["zekerheid"][v.get("zekerheid") or "onbekend"].tel(ai, docent)
            groepen["max"][f"{v.get('max', 0):g} punt" + ("" if v.get("max") == 1 else "en")].tel(ai, docent)
            if v.get("label"):
                groepen["label"][v["label"]].tel(ai, docent)
            per_vraag[(tid, v.get("nr"))].tel(ai, docent)
    volgorde = {"zekerheid": ["hoog", "middel", "laag", "onbekend"]}

    def lijst(soort):
        rijen = [t.uit(k) for k, t in groepen[soort].items()]
        if soort in volgorde:
            rijen.sort(key=lambda r: volgorde[soort].index(r["naam"]) if r["naam"] in volgorde[soort] else 99)
        else:
            rijen.sort(key=lambda r: str(r["naam"]))
        return rijen
    lastig = sorted((dict(t.uit(f"{tid} vraag {nr}"), toets=tid, nr=nr) for (tid, nr), t in per_vraag.items()
                     if t.n >= 3 and t.eens / t.n < 0.6), key=lambda r: (r["eens_pct"], -r["n"]))
    return {"totaal": totaal.uit("alle vragen"), **{s: lijst(s) for s in groepen}, "lastig": lastig[:25]}
