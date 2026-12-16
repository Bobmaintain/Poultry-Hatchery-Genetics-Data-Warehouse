import tempfile, unittest
from pathlib import Path
from warehouse import load_data, validate, report, connect

class WarehouseTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.db=Path(self.tmp.name)/"test.db"
        load_data(self.db)
        
    def tearDown(self): 
        self.tmp.cleanup()
    
    def test_integrity_and_foreign_keys(self):
        result=validate(self.db)
        self.assertEqual(result["integrity"],"ok")
        self.assertEqual(result["rows"]["dim_flock"],3)
        
    def test_hatchery_metrics(self):
        rows=report(self.db)["hatchery_performance"]
        self.assertEqual(len(rows),2)
        ross = next(row for row in rows if row["batch_code"] == "INC-R308-001")
        self.assertAlmostEqual(ross["fertility_pct"],92.0)
        self.assertAlmostEqual(ross["hatchability_of_eggs_set_pct"],86.0)
        
    def test_interval_fcr_has_rows(self):
        rows=report(self.db)["production_fcr"]
        self.assertEqual(len(rows),10)
        self.assertIsNotNone(rows[1]["interval_fcr"])
        
    def test_pedigree_and_telemetry(self):
        with connect(self.db) as c:
            self.assertEqual(c.execute("SELECT COUNT(*) FROM bridge_pedigree").fetchone()[0],2)
        self.assertEqual(len(report(self.db)["environment_summary"]),3)
        
    def test_schema_constraints(self):
        with connect(self.db) as c:
            with self.assertRaises(Exception):
                c.execute("INSERT INTO fact_incubation_batch(batch_code,breed_id,set_date,eggs_set,fertile_eggs,chicks_hatched) VALUES('BAD',1,'2026-01-01',10,11,1)")

if __name__=="__main__": 
    unittest.main()
