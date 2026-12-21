import copy
import json
import unittest
from generate import ROOT, evaluate, proof_graph, review_graph

class OpinionsTest(unittest.TestCase):
    def setUp(self):
        self.model = json.loads((ROOT / "tochen_alter_rebbe.json").read_text())
    def test_504_1_drafts(self):
        m = copy.deepcopy(self.model)
        m["reviews"] = {}
        rows = evaluate(m)
        self.assertEqual(len(rows), 128)
        self.assertTrue(all(r["status"] == "partial" and not r["results"] for r in rows))
        expected = {("major",None):("Без шинуя","Без шинуя"),
                    ("taste","yes"):("Без шинуя","С шинуем"),
                    ("taste","no"):("Без шинуя","Без шинуя"),
                    ("none",None):("С шинуем","С шинуем")}
        for row in rows:
            key = (row["case"]["loss"],row["case"]["known"])
            self.assertEqual(tuple(row["opinions"][o]["candidates"][0]["result"] for o in ("first","second")),expected[key])
            self.assertIsNone(row["adopted_opinion"])
    def test_approval_does_not_expand_scope(self):
        m = copy.deepcopy(self.model)
        nodes,_ = proof_graph(m)
        hashes,_ = review_graph(m,nodes)
        m["reviews"] = {k:{"status":"approved","fingerprint":v,"reviewer":"test fixture","confirmation":"synthetic test only"} for k,v in hashes.items()}
        rows = evaluate(m)
        self.assertTrue(all(r["status"] == "partial" and r["adopted_opinion"] == "second" and not r["results"] for r in rows))
        self.assertTrue(all(r["opinions"]["second"]["approved_scoped"] for r in rows))
        m["rules"][2]["reasoning"] += " changed"
        _, states = review_graph(m,proof_graph(m)[0])
        self.assertEqual(states["AR-003"],"stale")
        self.assertEqual(states["AR-007"],"stale")

if __name__ == "__main__":
    unittest.main()
