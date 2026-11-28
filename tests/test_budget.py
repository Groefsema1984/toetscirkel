# -*- coding: utf-8 -*-
"""Tests voor het budget voor Claude op de achtergrond.  Draaien: python3 -m unittest tests.test_budget -v"""
from __future__ import annotations

import json
import os
import sys
import tempfile
import unittest
from datetime import date, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_fase0 import maak_db  # noqa: E402
from cirkel.kern import budget  # noqa: E402
import paden  # noqa: E402


class Budget(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = Path(self.tmp.name) / "toetsevaluatie.db"
        maak_db(self.db, {"900001": [1]})
        self.oud = paden.DATA
        paden.DATA = Path(self.tmp.name)
        (paden.DATA / "instellingen.json").write_text(json.dumps({"claude_per_dag": 2, "claude_per_week": 3,
                                                                   "nacht_van": 23, "nacht_tot": 5}))

    def tearDown(self):
        paden.DATA = self.oud
        self.tmp.cleanup()

    def test_dag_en_week(self):
        vraag = budget.begrensd(lambda *a: "ok", pad=self.db)
        self.assertEqual([vraag(), vraag()], ["ok", "ok"])
        with self.assertRaises(budget.BudgetOp):
            vraag()
        self.assertEqual(budget.begrensd(lambda *a: "ok", pad=self.db, blokkeer=False)(), "ok")   # scan: telt, stopt niet
        g = budget.gebruikt(self.db)
        self.assertEqual((g["dag"], g["week"]), (3, 3))
        morgen = date.fromordinal(date.today().toordinal() + 1)
        self.assertFalse(budget.ruimte(self.db, vandaag=morgen))          # nieuwe dag, maar de week is op
        over_een_week = date.fromordinal(date.today().toordinal() + 7)
        self.assertTrue(budget.ruimte(self.db, vandaag=over_een_week))

    def test_nacht_over_middernacht(self):
        self.assertTrue(budget.is_nacht(datetime(2026, 1, 1, 23, 30)))
        self.assertTrue(budget.is_nacht(datetime(2026, 1, 1, 4, 0)))
        self.assertFalse(budget.is_nacht(datetime(2026, 1, 1, 12, 0)))


if __name__ == "__main__":
    unittest.main()
