import sys
from pathlib import Path

import pytest

WEB = Path(__file__).resolve().parent.parent / "apps" / "Toetsevaluatie" / "webapp"


@pytest.fixture
def te(monkeypatch):
    monkeypatch.syspath_prepend(str(WEB))
    oud = sys.modules.get("app")
    if oud is not None and not str(getattr(oud, "__file__", "")).startswith(str(WEB)):
        monkeypatch.delitem(sys.modules, "app")
    try:
        import app as te
    except Exception as fout:  # pragma: no cover
        pytest.skip(f"Toetsevaluatie laadt niet: {fout}")
    return te


def test_leerlingen_pagina(te, monkeypatch):
    monkeypatch.setattr(te.database, "toetsen", lambda: [{"toets_id": "T1", "aantal": 1}])
    monkeypatch.setattr(te.leerprofiel, "rijen", lambda ids: [])
    meting = {"toets_id": "PW1_5H", "datum": "2026-10-01", "pct": 0.4}
    profiel = {"111": {
        "leerling_id": "111", "klas": "5H1", "niveau": "havo", "prioriteit": ["ECO-01"],
        "samenvatting": {"beheerst": 0, "bijna": 0, "nog_niet": 1, "wisselend": 0, "teruggevallen": 0},
        "leerdoelen": [{"code": "ECO-01", "gekoppeld": True, "leerling_zin": "Ik kan elasticiteit berekenen",
                        "omschrijving": "", "status": "nog_niet", "laatste_pct": 0.4, "wisselend": False,
                        "teruggevallen": False, "metingen": [meting]}]}}
    monkeypatch.setattr(te.leerprofiel, "profielen", lambda r: profiel)
    monkeypatch.setattr(te.rapport, "naam_van", lambda t, l: "Test Leerling")
    c = te.app.test_client()
    html = c.get("/leerlingen").get_data(as_text=True)
    assert "Test Leerling" in html and "ECO-01" in html
    html = c.get("/leerlingen?klas=5H1&leerling=111").get_data(as_text=True)
    assert "Ik kan elasticiteit berekenen" in html and "nog niet" in html and "40%" in html
