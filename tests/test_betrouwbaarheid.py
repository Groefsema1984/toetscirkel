"""Betrouwbaarheid: Cronbach's alfa per toets en 'onzeker' bij een te kleine meting van een leerdoel."""
import sys
import unittest
from pathlib import Path

WEBAPP = Path(__file__).resolve().parents[1] / "apps" / "Toetsevaluatie" / "webapp"
sys.path.insert(0, str(WEBAPP))

import analyse  # noqa: E402
import itemkwaliteit  # noqa: E402
import leerprofiel  # noqa: E402


class Alfa(unittest.TestCase):
    def test_perfecte_samenhang_en_te_weinig_data(self):
        self.assertEqual(analyse.cronbach_alfa([[i, i, i] for i in range(8)]), 1.0)
        self.assertIsNone(analyse.cronbach_alfa([[i, i] for i in range(7)]))     # minder dan 8 leerlingen
        self.assertIsNone(analyse.cronbach_alfa([[1]] * 9))                    # één vraag
        self.assertIsNone(analyse.cronbach_alfa([[1, 1]] * 9))                 # geen spreiding

    def test_bekend_voorbeeld(self):
        m = [[1, 1, 1], [1, 1, 0], [1, 0, 0], [0, 0, 0], [1, 1, 1], [0, 1, 0]] * 2
        # k/(k-1) * (1 - som var vragen / var totaal) met populatievarianties
        self.assertEqual(analyse.cronbach_alfa(m), 0.68)                     # 1,5 x (1 - 0,6667 / 1,4667)
        self.assertEqual([analyse.betrouwbaarheid(a) for a in (0.85, 0.7, 0.65, 0.3, None)],
                         ["goed", "voldoende", "matig", "laag", "niet te berekenen"])


class Onzeker(unittest.TestCase):
    def test_grenzen(self):
        self.assertTrue(leerprofiel._onzeker(2, 10))
        self.assertTrue(leerprofiel._onzeker(5, 3))
        self.assertFalse(leerprofiel._onzeker(3, 4))

    def test_kleine_leerdoelen_in_toets(self):
        vragen = [{"nr": 1, "leerdoel": "A", "max": 2}, {"nr": 2, "leerdoel": "A", "max": 1},
                  {"nr": 3, "leerdoel": "B", "max": 2}, {"nr": 4, "leerdoel": "B", "max": 2},
                  {"nr": 5, "leerdoel": "B", "max": 1}, {"nr": 6, "leerdoel": "", "max": 5}]
        self.assertEqual([(a["leerdoel"], a["vragen"]) for a in itemkwaliteit.kleine_leerdoelen(vragen)],
                         [("A", [1, 2])])


if __name__ == "__main__":
    unittest.main()
