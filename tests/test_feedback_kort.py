"""Korte feedbackstrook: twee tops, één volgende stap, zelfinschatting vóór de uitslag."""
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


def test_korte_strook(te, monkeypatch):
    import rapport
    f = {"leerling_id": "900001", "naam": "", "klas": "5Ha", "vak": "Economie", "titel": "AT5.11 SE 5H Economie",
         "datum": "2026-10-20", "heeft_leerdoelen": True, "totaal_pct": 64,
         "leerdoelen": [{"leerdoel": "Ik kan elasticiteit berekenen", "status": "ja"},
                        {"leerdoel": "Ik kan marktvormen herkennen", "status": "nee"}],
         "domeinen": [{"naam": "Markt", "pct": 80}, {"naam": "Overheid", "pct": 40}],
         "actieplan": [{"stap": "Oefen rekenen met tussenstappen.", "hoe": "Begin met vraag 3."}]}
    k = rapport.kort(f)
    assert k["goed"] == ["Ik kan elasticiteit berekenen", "Markt"] and k["stap"]["hoe"] == "Begin met vraag 3."
    monkeypatch.setattr(te.database, "rijen", lambda t: [{"leerling_id": "900001"}])
    monkeypatch.setattr(te.rapport, "feedback", lambda t, lid: f)
    html = te.app.test_client().get("/feedback?toets=AT5.11_SE_5H_Economie&kort=1").get_data(as_text=True)
    assert "Eerst zelf" in html and "64%" in html and "Oefen rekenen" in html
