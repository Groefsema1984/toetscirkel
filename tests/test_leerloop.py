"""Proeftest van de leerloop met echte code (zonder Claude):
toets -> oefenplan -> gescande oefentoets -> P/Rit terug in de itembank -> hertoets alleen voor wie nog niet alles beheerst.
"""
import json
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_fase0 import maak_db  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]

LOOP = textwrap.dedent(r'''
    import json, sqlite3, sys
    sys.path.insert(0, sys.argv[1] + "/apps/Oefentool")
    from oefentool import opdracht as opd, leerloop, opslag, te
    from oefentool.instellingen import TOETSEVALUATIE
    opslag.maak()
    opd.start_plan = lambda oid, feedback="": None                 # geen Claude
    uit = {}
    t = "AT5.11_SE_5H_Economie"
    ll = ["900001", "900002", "900003", "900004"]
    oid = opd.maak("Economie", [t], "groep", [], ll, ["ECO-TEST-01", "ECO-TEST-02"], {})
    o = opd.lees(oid)
    uit["ronde_1"] = o["leerloop"]["ronde"]
    uit["leerlingen_1"] = o["leerling_ids"]
    # twee opgaven in de itembank, samen een oefenexamen voor groep A
    with opslag.db() as con:
        basis = {"vak": o["vak"], "sector": o["sector"], "niveau": o["niveau"]}
        uids = [opslag.nieuw_item(con, oid, dict(basis, leerdoel_code=c), {"vraag": "v"})["uid"]
                for c in ("ECO-TEST-01", "ECO-TEST-02")]
        for nr, u in enumerate(uids, 1):
            con.execute("INSERT INTO item_gebruik VALUES (?, ?, 'examen:A', NULL, ?)", (u, oid, nr))
    with opd.bewerk(oid) as o2:
        o2["uitvoer"] = {"oefenexamens": [{"code": "OEF1A", "groep": "A", "items": uids}]}
    # de oefentoets is gescand en nagekeken: alleen 900004 heeft ECO-TEST-02 nog niet
    oe = "OEF1A_OE_5H_Economie"
    con = sqlite3.connect(TOETSEVALUATIE / "toetsevaluatie.db")
    con.execute("INSERT INTO toetsen VALUES (?, 'Economie', '2099-01-01')", (oe,))
    for nr, (mx, code) in enumerate(((2, "ECO-TEST-01"), (1, "ECO-TEST-02")), 1):
        con.execute("INSERT INTO toetsmatrijs (item_id, toets_id, vraagnummer, domein_eindterm, bloom_niveau, max_score,"
                    " leerdoel_code, koppel_status) VALUES (?, ?, ?, 'D1', 'Toepassen', ?, ?, 'bevestigd')",
                    (100 + nr, oe, nr, mx, code))
    for lid, s in {"900001": (2, 1), "900002": (2, 1), "900003": (2, 1), "900004": (2, 0)}.items():
        for nr, sc in enumerate(s, 1):
            con.execute("INSERT INTO evaluatieresultaten VALUES (?, ?, ?, NULL, '')", (lid, 100 + nr, sc))
    con.commit(); con.close()
    o = opd.lees(oid)
    uit["gescand"] = [e["gescand"] for e in leerloop.gescande_oefentoetsen(o)]
    uit["terug"] = leerloop.resultaten_terug(o)
    uit["items"] = {u: (i["p_waarde"], i["n_resultaten"]) for u, i in opslag.items_van(uids).items()}
    with opslag.db() as c2:
        uit["gebruik_toets"] = sorted({r[0] for r in c2.execute("SELECT toets_id FROM item_gebruik WHERE opdracht_id = ?", (oid,))})
    st = leerloop.stand(o)
    uit["nieuwe_toetsen"] = st["nieuwe_toetsen"]
    uit["open"] = {r["leerling_id"]: r["open"] for r in st["rijen"]}
    uit["soort"] = st["rijen"][0]["cellen"]["ECO-TEST-01"]["soort"]
    nieuw = leerloop.volgende_ronde(oid)
    n = opd.lees(nieuw)
    uit["ronde_2"] = (n["leerloop"], n["leerling_ids"], [d["code"] for d in n["doelen"]])
    # en als iedereen alles beheerst, is de leerloop rond
    con = sqlite3.connect(TOETSEVALUATIE / "toetsevaluatie.db")
    con.execute("UPDATE evaluatieresultaten SET behaalde_score = 1 WHERE leerling_id = '900004' AND item_id = 102")
    con.commit(); con.close()
    try:
        leerloop.volgende_ronde(oid)
        uit["rond"] = None
    except opd.Stop as e:
        uit["rond"] = str(e)
    print("UITKOMST" + json.dumps(uit))
''')


class Leerloop(unittest.TestCase):
    def test_oefentoets_tot_hertoets(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            shutil.copytree(ROOT / "apps" / "Toetsevaluatie", t / "Toetsevaluatie",
                            ignore=shutil.ignore_patterns("*.db", "__pycache__"))
            (t / "Oefentool").mkdir()
            # 900004 en 900002 missen in de toets punten op beide leerdoelen
            maak_db(t / "Toetsevaluatie" / "toetsevaluatie.db",
                    {"900001": [2, 3, 1], "900002": [1, 1, 0], "900003": [2, 2, 1], "900004": [0, 1, 0]})
            con = sqlite3.connect(t / "Toetsevaluatie" / "toetsevaluatie.db")
            for kolom in ("leerdoel", "leerdoel_leerling", "onderwerp", "koppel_status"):  # zoals de echte database
                con.execute(f"ALTER TABLE toetsmatrijs ADD COLUMN {kolom} TEXT")
            con.execute("UPDATE toetsmatrijs SET koppel_status = 'bevestigd'")
            con.execute("CREATE TABLE leerdoelen_register (code TEXT PRIMARY KEY, vak TEXT NOT NULL, sector TEXT NOT NULL,"
                        " thema TEXT, omschrijving TEXT NOT NULL, leerling_zin TEXT, status TEXT NOT NULL DEFAULT 'actief',"
                        " aangemaakt TEXT, gewijzigd TEXT)")
            con.executemany("INSERT INTO leerdoelen_register (code, vak, sector, thema, omschrijving) VALUES (?, ?, ?, ?, ?)",
                            [("ECO-TEST-01", "Economie", "havo-vwo", "Test", "Leerdoel een"),
                             ("ECO-TEST-02", "Economie", "havo-vwo", "Test", "Leerdoel twee")])
            con.commit()
            con.close()
            sqlite3.connect(t / "Oefentool" / "oefentool.db").close()
            env = dict(os.environ, TOETSEVALUATIE_MAP=str(t / "Toetsevaluatie"), OEFENTOOL_MAP=str(t / "Oefentool"),
                       TOETSCONSTRUCTIE_MAP=str(ROOT / "apps" / "Toetsconstructie"), TOETSCIRKEL_DATA=str(t / "data"),
                       HOME=str(t), TOETSCIRKEL_GEEN_CLAUDE="1")
            env.pop("ANTHROPIC_API_KEY", None)
            r = subprocess.run([sys.executable, "-c", LOOP, str(ROOT)], cwd=t, env=env, capture_output=True,
                               text=True, timeout=120)
            regel = [x for x in r.stdout.splitlines() if x.startswith("UITKOMST")]
            self.assertTrue(regel, r.stdout[-2000:] + r.stderr[-4000:])
            uit = json.loads(regel[0][8:])
        self.assertEqual(uit["ronde_1"], 1)
        self.assertEqual(uit["gescand"], ["OEF1A_OE_5H_Economie"])
        self.assertEqual(uit["terug"], 2)
        self.assertEqual(sorted(uit["items"].values()), [[0.75, 4], [1.0, 4]])
        self.assertEqual(uit["gebruik_toets"], ["OEF1A_OE_5H_Economie"])
        self.assertEqual(uit["nieuwe_toetsen"], ["OEF1A_OE_5H_Economie"])
        self.assertEqual(uit["soort"], "oefen")
        self.assertEqual({k: v for k, v in uit["open"].items() if v}, {"900004": ["ECO-TEST-02"]})
        vorige, leerlingen, codes = uit["ronde_2"]
        self.assertEqual((vorige["ronde"], leerlingen, codes), (2, ["900004"], ["ECO-TEST-02"]))
        self.assertIn("rond", uit["rond"] or "")


if __name__ == "__main__":
    unittest.main()
