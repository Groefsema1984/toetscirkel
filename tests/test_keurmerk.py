"""Vragenbank: keurmerk voor goede vragen, herschrijven met reden voor zwakke."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "apps" / "Toetsconstructie" / "bouw"))
import vragenbank as vb  # noqa: E402


def v(p, rit, n=20):
    return {"id": "x", "afnames": [{"p": p, "rit": rit, "n": n}]}


class Keurmerk(unittest.TestCase):
    def test_oordeel(self):
        self.assertEqual(vb.oordeel(v(0.6, 0.45))[0], "keurmerk")
        self.assertEqual(vb.oordeel(v(0.6, 0.45, n=6)), ("", ""))                  # te weinig leerlingen
        self.assertEqual(vb.oordeel(v(0.6, 0.2)), ("", ""))                         # niet slecht, geen keurmerk
        self.assertIn("te moeilijk", vb.oordeel(v(0.2, 0.4))[1])
        self.assertIn("te makkelijk", vb.oordeel(v(0.95, 0.1))[1])
        self.assertIn("negatieve rit", vb.oordeel(v(0.5, -0.2))[1])
        self.assertEqual(vb.oordeel({"id": "x"}), ("", ""))

    def test_zoek_zet_keurmerk_eerst(self):
        bank = [dict(v(0.2, 0.4), id="a", vak="Economie"), dict(v(0.5, 0.1, n=3), id="b", vak="Economie"),
                dict(v(0.6, 0.5), id="c", vak="Economie")]
        oud = vb.laad
        vb.laad = lambda: bank
        try:
            self.assertEqual([x["id"] for x in vb.filter_bank("Economie")], ["c", "b", "a"])
            self.assertEqual([x["id"] for x in vb.filter_bank("Economie", keurmerk=True)], ["c"])
            self.assertIn("KEURMERK", vb.regel(bank[2]))
            self.assertIn("HERSCHRIJVEN: te moeilijk", vb.regel(bank[0]))
        finally:
            vb.laad = oud


if __name__ == "__main__":
    unittest.main()
