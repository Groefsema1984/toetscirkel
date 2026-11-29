# -*- coding: utf-8 -*-
"""Het standaardpakket van Construeren: per vak, niveau en leerjaar vanzelf de vaste bestanden.

Draaien:  python3 -m unittest tests.test_standaardpakket -v
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "apps" / "Toetsconstructie"))
import app  # noqa: E402


def b(pad, niveau=""):
    return {"pad": pad, "naam": pad.rsplit("/", 1)[-1], "map": pad.split("/")[0], "niveau": niveau}


BRONNEN = [b("kennisbank/algemeen/00_toetsconstructie_richtlijnen_v9_9.txt"), b("kennisbank/algemeen/00_toetsconstructie_richtlijnen_v9_12.txt"),
           b("kennisbank/algemeen/00_VOORBLAD_EN_LAYOUT_CE_STIJL.txt"),
           b("kennisbank/economie/havo/01_EINDTERMEN_SYLLABUS_ECO_HAVO_2027.txt", "havo"),
           b("kennisbank/economie/havo/01_PTA_ECO_HAVO_COHORT_2026-2028.txt", "havo"),
           b("kennisbank/economie/havo/01_KERNDOELEN_ONDERBOUW_ECO_HAVO.txt", "havo"),
           b("kennisbank/economie/havo/01_PTO_ECO_HAVO_LEERJAAR_3.txt", "havo"),
           b("kennisbank/economie/vwo/01_EINDTERMEN_SYLLABUS_ECO_VWO_2027.txt", "vwo"),
           b("kennisbank/economie/mavo/vmbo_bk/01_PTO_ECO_VMBO_BK_LEERJAAR_2.txt", "mavo"),
           b("kennisbank/economie/02_EXAMENCONTEXT_HAVO_ECO_EXAMENANALYSE_DOMEIN_D.txt", "havo"),
           b("kennisbank/economie/02_EXAMENCONTEXT_HAVO_ECO_2024_TIJDVAK_1_OPGAVEN.pdf", "havo"),
           b("kennisbank/bedrijfseconomie/havo/01_EINDTERMEN_SYLLABUS_BECO_HAVO_2027.txt", "havo"),
           b("bronnen/economie/havo/Werkbundel_conjunctuur_havo5.pdf", "havo")]


class Standaardpakket(unittest.TestCase):
    def namen(self, *a):
        return {p.rsplit("/", 1)[-1] for p in app.standaardpakket(*a, bronnen=BRONNEN)}

    def test_bovenbouw_havo(self):
        self.assertEqual(self.namen("Economie", "Havo", "5H"), {
            "00_toetsconstructie_richtlijnen_v9_12.txt", "00_VOORBLAD_EN_LAYOUT_CE_STIJL.txt",
            "01_EINDTERMEN_SYLLABUS_ECO_HAVO_2027.txt", "01_PTA_ECO_HAVO_COHORT_2026-2028.txt",
            "02_EXAMENCONTEXT_HAVO_ECO_EXAMENANALYSE_DOMEIN_D.txt"})

    def test_onderbouw_havo_krijgt_kerndoelen_en_pto_maar_geen_pta(self):
        n = self.namen("Economie", "Havo", "3H")
        self.assertIn("01_KERNDOELEN_ONDERBOUW_ECO_HAVO.txt", n)
        self.assertIn("01_PTO_ECO_HAVO_LEERJAAR_3.txt", n)
        self.assertNotIn("01_PTA_ECO_HAVO_COHORT_2026-2028.txt", n)

    def test_geen_ander_vak_niveau_of_losse_examens(self):
        n = self.namen("Economie", "Vwo", "5V")
        self.assertIn("01_EINDTERMEN_SYLLABUS_ECO_VWO_2027.txt", n)
        self.assertFalse({x for x in n if "HAVO" in x or "BECO" in x or "OPGAVEN" in x or "Werkbundel" in x})
        self.assertNotIn("01_PTO_ECO_VMBO_BK_LEERJAAR_2.txt", self.namen("Economie", "Mavo", "2M"))


class Eindexamens(unittest.TestCase):
    def test_alleen_examens_van_vak_en_niveau_uit_bronnen(self):
        def e(pad, vak, niveau, soort="examen"):
            return {"pad": pad, "naam": pad.rsplit("/", 1)[-1], "map": pad.split("/")[0], "vak": vak, "niveau": niveau, "soort": soort}
        lijst = [e("bronnen/eco/ECO_HAVO_2024_TV1_OPGAVEN.pdf", "economie", "havo"),
                 e("bronnen/eco/ECO_HAVO_2024_TV1_CV.pdf", "economie", "havo"),
                 e("bronnen/eco/ECO_VWO_2024_TV1_OPGAVEN.pdf", "economie", "vwo"),
                 e("bronnen/beco/BECO_HAVO_2024_TV1_OPGAVEN.pdf", "bedrijfseconomie", "havo"),
                 e("bronnen/eco/Werkbundel_havo.pdf", "economie", "havo", "methode"),
                 e("kennisbank/economie/02_ECO_HAVO_2024_TIJDVAK_1_OPGAVEN.pdf", "economie", "havo")]
        self.assertEqual(app.eindexamens("Economie", "Havo", lijst),
                         ["bronnen/eco/ECO_HAVO_2024_TV1_CV.pdf", "bronnen/eco/ECO_HAVO_2024_TV1_OPGAVEN.pdf"])


if __name__ == "__main__":
    unittest.main()
