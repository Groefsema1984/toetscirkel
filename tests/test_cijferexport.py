import sys
from pathlib import Path

import pytest

WEB = Path(__file__).resolve().parent.parent / "apps" / "Toetsevaluatie" / "webapp"


@pytest.fixture
def client(monkeypatch, tmp_path):
    monkeypatch.syspath_prepend(str(WEB))
    oud = sys.modules.get("app")
    if oud is not None and not str(getattr(oud, "__file__", "")).startswith(str(WEB)):
        monkeypatch.delitem(sys.modules, "app")
    try:
        import app as te
    except Exception as fout:  # pragma: no cover - omgeving zonder alle onderdelen
        pytest.skip(f"Toetsevaluatie laadt niet: {fout}")
    stat = {"leerlingen": [
        {"leerling_id": "123456", "naam": "Test B", "klas": "5H1", "cijfer": 6.44, "havo_cijfer": None},
        {"leerling_id": "123457", "naam": "Test A", "klas": "5H1", "cijfer": None, "havo_cijfer": None},
    ]}
    monkeypatch.setattr(te.rapport, "statistiek_voor", lambda t: stat if t == "T1" else None)
    return te.app.test_client()


def test_csv(client):
    r = client.get("/klassenrapportage/cijfers.csv?toets=T1")
    assert r.status_code == 200
    regels = r.get_data(as_text=True).lstrip("﻿").splitlines()
    assert regels[0] == "Leerlingnummer;Naam;Klas;Cijfer"
    assert regels[1] == "123457;Test A;5H1;"
    assert regels[2] == "123456;Test B;5H1;6,4"
    assert "attachment" in r.headers["Content-Disposition"]


def test_onbekende_toets(client):
    assert client.get("/klassenrapportage/cijfers.csv?toets=X").status_code == 404
