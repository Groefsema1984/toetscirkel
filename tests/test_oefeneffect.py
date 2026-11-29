"""Effect van oefenen per oefenvorm: welke soort opgave, welk leergat en welke opbouw leverden het meest op."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "apps" / "Oefentool"))
from oefentool import dashboard  # noqa: E402


def plan(*onderdelen):
    return {"plan": {"onderdelen": [{"leerdoel_code": c, "stappen": st} for c, st in onderdelen]}}


class Oefeneffect(unittest.TestCase):
    def test_vormen_van(self):
        o = plan(("ECO-1", [{"stap": 1, "soorten": ["open"], "leergat_focus": ["KD"]},
                            {"stap": 3, "soorten": ["berekening", "open"], "leergat_focus": []}]))
        self.assertEqual(dashboard.vormen_van(o), {"ECO-1": {"soorten": ["berekening", "open"], "leergaten": ["KD"],
                                                             "stappen": [1, 3]}})
        self.assertEqual(dashboard.vormen_van({"plan": None}), {})

    def test_wat_werkt_gewogen(self):
        e = [{"codes": [{"code": "A", "voor": 0.4, "na": 0.7, "n": 10}, {"code": "B", "voor": 0.5, "na": 0.5, "n": 4},
                        {"code": "C", "voor": None, "na": 0.9, "n": 3}],
              "vormen": {"A": {"soorten": ["redeneerketen"], "leergaten": ["RF"], "stappen": [1, 2]},
                         "B": {"soorten": ["open", "redeneerketen"], "leergaten": [], "stappen": [3]},
                         "C": {"soorten": ["invul"], "leergaten": [], "stappen": [1]}}}]
        ww = dashboard.wat_werkt(e)
        soort = {r["naam"]: (r["winst"], r["n"], r["oordeel"]) for r in ww["soort"]}
        self.assertEqual(soort, {"redeneerketen": (21.4, 14, True), "open": (0.0, 4, False)})
        self.assertEqual([(r["naam"], r["winst"]) for r in ww["leergat"]], [("RF", 30.0)])
        self.assertEqual([r["naam"] for r in ww["stappen"]], ["stap 1+2", "stap 3"])


if __name__ == "__main__":
    unittest.main()
