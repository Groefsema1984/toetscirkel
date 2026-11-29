# -*- coding: utf-8 -*-
"""De huisstijl: logokleuren, één menubalk en de voetregel met de rechten."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from cirkel.huisstijl import EIGENAAR, voeg_in  # noqa: E402
from cirkel.koppeling import menubalk  # noqa: E402


class Huisstijl(unittest.TestCase):
    def test_pagina_krijgt_stijl_onderdeel_en_voetregel(self):
        html = voeg_in('<!doctype html><html lang="nl"><head><title>x</title></head><body><p>a</p></body></html>',
                       "evalueren")
        self.assertIn('<html data-tc="evalueren" lang="nl">', html)
        self.assertLess(html.index('id="toetscirkel-huisstijl"'), html.index("</head>"))
        self.assertLess(html.index('id="toetscirkel-voet"'), html.index("</body>"))
        self.assertIn(f"{EIGENAAR} · ToetsCirkel · Alle rechten voorbehouden.", html)

    def test_niet_dubbel(self):
        een = voeg_in("<html><head></head><body></body></html>", "oefenen")
        self.assertEqual(voeg_in(een, "oefenen"), een)

    def test_startpagina_zonder_appstijl(self):
        html = voeg_in("<html><head></head><body></body></html>", "start")
        self.assertNotIn("--balpen", html)
        self.assertIn("toetscirkel-voet", html)

    def test_menubalk_markeert_onderdeel(self):
        m = menubalk("/construeren")
        self.assertIn('href="/construeren/" class="tc-hier" aria-current="page"', m)
        self.assertEqual(m.count('class="tc-hier"'), 1)
        self.assertIn("<svg", m)


if __name__ == "__main__":
    unittest.main()
