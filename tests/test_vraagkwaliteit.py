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


def test_oordeel(te):
    import itemkwaliteit as kwaliteit
    assert kwaliteit.oordeel({"p": 0.2, "rir": 0.4}) == ["te moeilijk"]
    assert kwaliteit.oordeel({"p": 0.95, "rir": 0.1}) == ["te makkelijk", "onderscheidt slecht"]
    assert kwaliteit.oordeel({"p": 0.6, "rir": -0.1})[0].startswith("negatieve Rir")
    assert kwaliteit.oordeel({"p": 0.6, "rir": None}) == []


def test_pagina(te, monkeypatch):
    monkeypatch.setattr(te.database, "toetsen", lambda: [{"toets_id": "PW1_5H", "datum": "2026-10-01", "aantal": 20}])
    stat = {"n": 20, "vragen": [{"nr": 1, "p": 0.95, "rir": 0.35, "leerdoel": "Elasticiteit", "onderwerp": "", "domein": ""},
                                {"nr": 2, "p": 0.6, "rir": 0.4, "leerdoel": "", "onderwerp": "", "domein": ""}]}
    monkeypatch.setattr(te.rapport, "statistiek_voor", lambda t: stat)
    html = te.app.test_client().get("/vraagkwaliteit").get_data(as_text=True)
    assert "1 van de 2 vragen" in html and "te makkelijk" in html and "Elasticiteit" in html


def test_nakijkijking_pagina(te, monkeypatch):
    v = {"nr": 1, "ai": 2.0, "docent": 1.0, "besluit": None, "definitief": None, "zekerheid": "hoog",
         "bloom": "T", "max": 2, "label": None}
    s = {"toets_id": "PW1_SE_5H_Economie", "leerlingen": {str(i): {"vragen": {"1": v}} for i in range(4)}}
    monkeypatch.setattr(te.sessie, "alle", lambda: [{"toets_id": "PW1_SE_5H_Economie"}])
    monkeypatch.setattr(te.sessie, "lees", lambda t: s)
    html = te.app.test_client().get("/nakijkijking").get_data(as_text=True)
    assert "Over 4 vragen" in html and "Vragen waar jullie het vaak oneens zijn" in html
    monkeypatch.setattr(te.sessie, "alle", lambda: [])
    assert "nog geen nagekeken" in te.app.test_client().get("/nakijkijking").get_data(as_text=True)
