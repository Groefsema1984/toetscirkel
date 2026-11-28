"""AI-nakijken ijken: AI-score naast het oordeel van de docent."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "apps" / "Toetsevaluatie" / "webapp"))
import ijking  # noqa: E402


def v(nr, ai, docent=None, besluit=None, definitief=None, zekerheid="hoog", bloom="T", mx=2):
    return {"nr": nr, "ai": ai, "docent": docent, "besluit": besluit, "definitief": definitief,
            "zekerheid": zekerheid, "bloom": bloom, "max": mx, "label": None}


class Ijking(unittest.TestCase):
    def test_docentoordeel(self):
        self.assertEqual(ijking.docentoordeel(v(1, 1, docent=2)), 2)
        self.assertEqual(ijking.docentoordeel(v(1, 1, docent=2, besluit="aangepast", definitief=1.5)), 1.5)
        self.assertIsNone(ijking.docentoordeel(v(1, 1)))                          # geen docentscore: telt niet
        self.assertIsNone(ijking.docentoordeel(dict(v(1, 1, docent=2), ontbreekt=True)))

    def test_overzicht(self):
        vragen = {"1": v(1, 2, docent=2), "2": v(2, 1, docent=2, zekerheid="laag"),
                  "3": v(3, 2, docent=1, zekerheid="laag", bloom="O"), "4": v(4, 1)}
        s = {"toets_id": "AT1_SE_5H_Economie", "leerlingen": {"1": {"vragen": vragen}, "2": {"vragen": vragen},
                                                             "3": {"vragen": vragen}}}
        o = ijking.overzicht([s])
        t = o["totaal"]
        self.assertEqual((t["n"], t["eens_pct"], t["ai_hoger"], t["ai_lager"], t["gem_verschil"]), (9, 33, 3, 3, 0.67))
        self.assertEqual(t["oordeel"], "te weinig gegevens")
        self.assertEqual([(r["naam"], r["n"], r["eens_pct"]) for r in o["zekerheid"]], [("hoog", 3, 100), ("laag", 6, 0)])
        self.assertEqual([(r["toets"], r["nr"]) for r in o["lastig"]], [("AT1_SE_5H_Economie", 2), ("AT1_SE_5H_Economie", 3)])

    def test_oordeel(self):
        t = ijking.Teller()
        for _ in range(9):
            t.tel(2, 2)
        t.tel(1, 2)
        self.assertEqual(t.uit("x")["oordeel"], "betrouwbaar")
        t.tel(0, 2)
        t.tel(0, 2)
        self.assertEqual(t.uit("x")["oordeel"], "redelijk")


if __name__ == "__main__":
    unittest.main()
