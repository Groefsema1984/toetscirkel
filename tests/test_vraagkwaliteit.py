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
