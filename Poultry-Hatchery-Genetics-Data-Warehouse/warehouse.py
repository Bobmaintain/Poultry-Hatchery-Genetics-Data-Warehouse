"""Core ETL, validation and reporting for the poultry data warehouse."""
import csv 
import sqlite3
from __future__ import annotations
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
SCHEMA = ROOT / "sql" / "schema.sql"
ALIASES = {"ROSS 308,": "Ross 308", "ROSS308": "Ross 308", "COBB500": "Cobb 500"}

TABLE_FILES = {
 "dim_breed": ("breeds.csv", ["breed_id","genetic_line","species"]),
 "dim_barn": ("barns.csv", ["barn_id","barn_code","capacity","location"]),
 "dim_flock": ("flocks.csv", ["flock_id","flock_code","breed_id","barn_id","placement_date","initial_birds"]),
 "dim_bird": ("birds.csv", ["bird_id","flock_id","sex","hatch_date"]),
 "bridge_pedigree": ("pedigree.csv", ["bird_id","parent_bird_id","relationship"]),
 "fact_production_observation": ("production_observations.csv", ["observation_id","flock_id","observation_date","age_days","cumulative_feed_kg","live_biomass_kg","mortality_count"]),
 "fact_egg_production": ("egg_production.csv", ["egg_record_id","flock_id","collection_date","eggs_collected","cracked_eggs"]),
 "fact_incubation_batch": ("incubation_batches.csv", ["batch_id","batch_code","breed_id","set_date","eggs_set","fertile_eggs","chicks_hatched"]),
 "fact_environmental_telemetry": ("environmental_telemetry.csv", ["telemetry_id","barn_id","recorded_at","temperature_c","humidity_pct"]),
}

REPORTS = {
"genetic_performance": """WITH flock_mortality AS (
 SELECT f.flock_id, f.breed_id, f.initial_birds, COALESCE(SUM(p.mortality_count),0) AS mortality_count
 FROM dim_flock f LEFT JOIN fact_production_observation p ON p.flock_id=f.flock_id
 GROUP BY f.flock_id)
 SELECT b.genetic_line, COUNT(*) AS flock_count, SUM(m.initial_birds) AS birds_placed,
 SUM(m.mortality_count) AS recorded_mortality,
 ROUND(100.0*SUM(m.mortality_count)/SUM(m.initial_birds),2) AS mortality_pct_of_placement
 FROM flock_mortality m JOIN dim_breed b ON b.breed_id=m.breed_id
 GROUP BY b.breed_id ORDER BY b.genetic_line""",
 
 "production_fcr": """WITH intervals AS (
 SELECT f.flock_code,b.genetic_line,p.observation_date,p.age_days,p.cumulative_feed_kg,p.live_biomass_kg,
 LAG(p.cumulative_feed_kg) OVER(PARTITION BY p.flock_id ORDER BY p.observation_date) AS prior_feed,
 LAG(p.live_biomass_kg) OVER(PARTITION BY p.flock_id ORDER BY p.observation_date) AS prior_biomass
 FROM fact_production_observation p JOIN dim_flock f ON f.flock_id=p.flock_id
 JOIN dim_breed b ON b.breed_id=f.breed_id)
 SELECT flock_code,genetic_line,observation_date,age_days,
 ROUND((cumulative_feed_kg-COALESCE(prior_feed,0))/NULLIF(live_biomass_kg-COALESCE(prior_biomass,0),0),3) AS interval_fcr
 FROM intervals ORDER BY flock_code,observation_date""",
 
 "hatchery_performance": """SELECT i.batch_code,b.genetic_line,i.eggs_set,i.fertile_eggs,i.chicks_hatched,
 ROUND(100.0*i.fertile_eggs/NULLIF(i.eggs_set,0),2) AS fertility_pct,
 ROUND(100.0*i.chicks_hatched/NULLIF(i.eggs_set,0),2) AS hatchability_of_eggs_set_pct,
 ROUND(100.0*i.chicks_hatched/NULLIF(i.fertile_eggs,0),2) AS hatch_of_fertile_pct
 FROM fact_incubation_batch i JOIN dim_breed b ON b.breed_id=i.breed_id ORDER BY i.batch_code""",
 
 "egg_summary": """SELECT f.flock_code,b.genetic_line,SUM(e.eggs_collected) AS eggs_collected,
 SUM(e.cracked_eggs) AS cracked_eggs,
 ROUND(100.0*(SUM(e.eggs_collected)-SUM(e.cracked_eggs))/NULLIF(SUM(e.eggs_collected),0),2) AS saleable_pct
 FROM fact_egg_production e JOIN dim_flock f ON f.flock_id=e.flock_id
 JOIN dim_breed b ON b.breed_id=f.breed_id GROUP BY f.flock_id ORDER BY f.flock_code""",
 
 "environment_summary": """SELECT b.barn_code,ROUND(AVG(t.temperature_c),2) AS avg_temperature_c,
 ROUND(AVG(t.humidity_pct),2) AS avg_humidity_pct,COUNT(*) AS readings
 FROM fact_environmental_telemetry t JOIN dim_barn b ON b.barn_id=t.barn_id
 GROUP BY b.barn_id ORDER BY b.barn_code"""
}

def connect(db_path=ROOT/"poultry_genetics_dw.db"):
    conn = sqlite3.connect(str(db_path)); 
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    return conn

def initialize(db_path=ROOT/"poultry_genetics_dw.db"):
    with connect(db_path) as c: 
        c.executescript(SCHEMA.read_text(encoding="utf-8"))

def _normalize(table,row):
    row = {k:(v.strip() if isinstance(v, str) else v) for k, v in row.items()}
    
    if table == "dim_breed":
        key = row["genetic_line"].upper().replace(" ","")
        row["genetic_line"]=ALIASES.get(key,row["genetic_line"])
        
    if table == "dim_barn": 
        row["barn_code"]=" ".join(row["barn_code"].split())
    return row

def load_data(db_path=ROOT/"poultry_genetics_dw.db"):
    initialize(db_path)
    
    with connect(db_path) as c:
        for table, (filename, columns) in TABLE_FILES.items():
            rows = []
            
            with (DATA/filename).open(newline="", encoding="utf-8") as f:
                for raw in csv.DictReader(f):
                    row=_normalize(table, raw)
                    
                    vals = []
                    for col in columns:
                        value = row[col]
                        if col in {"breed_id", "barn_id", "flock_id", "capacity", "initial_birds", "age_days", "mortality_count", "eggs_collected", "cracked_eggs", "eggs_set", "fertile_eggs", "chicks_hatched", "observation_id", "egg_record_id", "batch_id", "telemetry_id"}: value = int(value)
                        elif col in {"cumulative_feed_kg", "live_biomass_kg", "temperature_c", "humidity_pct"}: value = float(value)
                        vals.append(value)
                    rows.append(tuple(vals))
                    
            placeholders = ",".join("?" for _ in columns)
            
            c.executemany(f"INSERT OR REPLACE INTO {table} ({','.join(columns)}) VALUES ({placeholders})", rows)

def validate(db_path=ROOT/"poultry_genetics_dw.db"):
    with connect(db_path) as c:
        violations = c.execute("PRAGMA foreign_key_check").fetchall()
        integrity = c.execute("PRAGMA integrity_check").fetchone()[0]
        
        if violations: 
            raise ValueError(f"Foreign-key violations: {violations}")
        
        if integrity!="ok": 
            raise ValueError(f"Database integrity: {integrity}")
        
        checks = {t: c.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in TABLE_FILES}
        # Pedigree references must not cross-link a bird as its own parent (also constrained in schema).
        cycle = c.execute("SELECT COUNT(*) FROM bridge_pedigree WHERE bird_id=parent_bird_id").fetchone()[0]
        
        if cycle: 
            raise ValueError("Self-parent pedigree relationship found")
        return {"integrity":integrity, "rows":checks}

def report(db_path=ROOT/"poultry_genetics_dw.db"):
    with connect(db_path) as c:
        result = {name: [dict(r) for r in c.execute(sql)] for name, sql in REPORTS.items()}
    return result

def export_reports(db_path=ROOT/"poultry_genetics_dw.db", output_dir=ROOT/"output"):
    output_dir = Path(output_dir) 
    output_dir.mkdir(parents=True, exist_ok=True)
    
    results = report(db_path)
    for name, rows in results.items():
        path = output_dir/f"{name}.csv"
        headers = list(rows[0]) if rows else []
        
        with path.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=headers) 
            w.writeheader() 
            w.writerows(rows)
    return results
