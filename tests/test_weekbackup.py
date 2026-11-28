from datetime import datetime, timedelta

from cirkel import weekbackup


def test_nodig_zonder_backups(tmp_path):
    assert weekbackup.nodig(tmp_path / "backups")


def test_nodig_na_een_week(tmp_path):
    nu = datetime(2026, 11, 28, 12, 0, 0)
    (tmp_path / (nu - timedelta(days=3)).strftime("%Y%m%d_%H%M%S")).mkdir()
    assert not weekbackup.nodig(tmp_path, nu)
    assert weekbackup.nodig(tmp_path, nu + timedelta(days=5))


def test_controleer_maakt_backup(tmp_path, monkeypatch):
    monkeypatch.setattr(weekbackup.paden, "DATABASES", {})
    monkeypatch.setattr(weekbackup.paden, "LEERBESTANDEN", {})
    doel = weekbackup.controleer(tmp_path)
    assert doel and (doel / "VERSLAG.txt").exists()
    assert weekbackup.controleer(tmp_path) is None
