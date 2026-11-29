"""Startpagina: eerst wat op de docent wacht, dan per toets waar hij in de cirkel staat."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from cirkel import portaal  # noqa: E402


class NepWacht:
    def tijdlijn(self):
        return [{"toets_id": "AT5.11_SE_5H_Economie", "klas": "5H", "status": "review", "oid": "", "fout": "",
                 "volgende": "Definitief",
                 "stappen": [("Gescand", True), ("Nagekeken", True), ("Definitief", False), ("Oefenplan", False),
                             ("Oefenstof klaar", False), ("Hertoets", False)]}]

    def wacht_op_docent(self):
        return [{"toets_id": "AT5.11_SE_5H_Economie", "status": "review", "open": {"totaal": 3}, "fout": ""}]

    def oefenplannen_klaar(self):
        return []


class Startpagina(unittest.TestCase):
    def test_volgorde_en_tijdlijn(self):
        app = portaal.maak_portaal({}, {"scans": {"actief": False}, "_scanwacht": NepWacht()})
        html = app.test_client().get("/").get_data(as_text=True)
        self.assertLess(html.index("Wacht op jou"), html.index('class="tegels"'))
        self.assertIn("Waar staat elke toets?", html)
        self.assertIn('href="/evalueren/review?toets=AT5.11_SE_5H_Economie">Definitief</a>', html)
        self.assertEqual(html.count("●</td>"), 2)

    def test_zonder_scanwacht(self):
        html = portaal.maak_portaal({}, {}).test_client().get("/").get_data(as_text=True)
        self.assertNotIn("Waar staat elke toets?", html)


if __name__ == "__main__":
    unittest.main()
