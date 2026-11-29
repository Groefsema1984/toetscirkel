"""Controle vóór afname (bouw/controle.js): signalen voor leeslast, verraden antwoorden, keuzes en leerdoeldekking."""
import copy
import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

TC = Path(__file__).resolve().parents[1] / "apps" / "Toetsconstructie"
VOORBEELD = TC / "voorbeelden" / "economie_5havo_AT5.11"


@unittest.skipUnless(shutil.which("node"), "node ontbreekt")
class Toetscheck(unittest.TestCase):
    def check(self, C, map_=VOORBEELD):
        with tempfile.TemporaryDirectory() as t:
            for p in map_.glob("*.png"):
                shutil.copy(p, t)
            pad = Path(t) / "toets_A.json"
            pad.write_text(json.dumps(C, ensure_ascii=False), encoding="utf-8")
            r = subprocess.run(["node", str(TC / "bouw" / "controle.js"), str(pad)], capture_output=True, text=True)
            return json.loads(r.stdout)

    def test_goedgekeurde_voorbeelden_geven_geen_signaal(self):
        for p in (TC / "voorbeelden").glob("*/toets_A.json"):
            uit = self.check(json.loads(p.read_text(encoding="utf-8")), p.parent)
            self.assertTrue(uit["akkoord"], p)
            self.assertEqual(uit["let_op"], [], p)

    def test_signalen(self):
        C = copy.deepcopy(json.loads((VOORBEELD / "toets_A.json").read_text(encoding="utf-8")))
        qs = [i for o in C["opgaven"] for i in o["items"] if i["t"] == "q"]
        cv = [v for v in C["cv"] if v.get("nr")]
        cv[0]["bullets"][0][0] = "omzet = 125 × 100 = 12.500 (euro)"
        qs[3]["text"] += " Ga uit van een omzet van € 12.500."                    # verraadt het antwoord op vraag 1
        qs[4]["text"] += " woord" * 120                                              # te lange vraag
        qs[5]["extra"] = ["A ja", "B nee", "C misschien", "D dit is een veel te lange keuze die meteen opvalt tussen de rest"]
        C["matrijs"]["rijen"][0]["leerdoel_code"] = "ECO-TEST-01"
        lo = " | ".join(self.check(C)["let_op"])
        self.assertIn("vraag 4 noemt 12.500, een uitkomst van vraag 1", lo)
        self.assertIn("vraag 5: ", lo)
        self.assertIn("vraag 6: de keuzes verschillen veel in lengte", lo)
        self.assertIn("leerdoel ECO-TEST-01: 1 vraag", lo)


if __name__ == "__main__":
    unittest.main()
