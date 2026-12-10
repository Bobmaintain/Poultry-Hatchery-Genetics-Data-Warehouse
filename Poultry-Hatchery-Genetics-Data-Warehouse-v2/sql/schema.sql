PRAGMA foreign_keys = ON;
CREATE TABLE IF NOT EXISTS dim_breed (
  breed_id INTEGER PRIMARY KEY, genetic_line TEXT NOT NULL UNIQUE,
  species TEXT NOT NULL DEFAULT 'Chicken'
);
CREATE TABLE IF NOT EXISTS dim_barn (
  barn_id INTEGER PRIMARY KEY, barn_code TEXT NOT NULL UNIQUE,
  capacity INTEGER NOT NULL CHECK(capacity > 0), location TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS dim_flock (
  flock_id INTEGER PRIMARY KEY, flock_code TEXT NOT NULL UNIQUE,
  breed_id INTEGER NOT NULL REFERENCES dim_breed(breed_id),
  barn_id INTEGER NOT NULL REFERENCES dim_barn(barn_id),
  placement_date TEXT NOT NULL, initial_birds INTEGER NOT NULL CHECK(initial_birds > 0)
);
CREATE TABLE IF NOT EXISTS dim_bird (
  bird_id TEXT PRIMARY KEY, flock_id INTEGER NOT NULL REFERENCES dim_flock(flock_id),
  sex TEXT NOT NULL CHECK(sex IN ('F','M','U')),
  hatch_date TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS bridge_pedigree (
  bird_id TEXT NOT NULL REFERENCES dim_bird(bird_id),
  parent_bird_id TEXT NOT NULL REFERENCES dim_bird(bird_id),
  relationship TEXT NOT NULL CHECK(relationship IN ('SIRE','DAM')),
  PRIMARY KEY(bird_id,parent_bird_id), CHECK(bird_id <> parent_bird_id)
);
CREATE TABLE IF NOT EXISTS fact_production_observation (
  observation_id INTEGER PRIMARY KEY, flock_id INTEGER NOT NULL REFERENCES dim_flock(flock_id),
  observation_date TEXT NOT NULL, age_days INTEGER NOT NULL CHECK(age_days >= 0),
  cumulative_feed_kg REAL NOT NULL CHECK(cumulative_feed_kg >= 0),
  live_biomass_kg REAL NOT NULL CHECK(live_biomass_kg >= 0),
  mortality_count INTEGER NOT NULL CHECK(mortality_count >= 0),
  UNIQUE(flock_id, observation_date)
);
CREATE TABLE IF NOT EXISTS fact_egg_production (
  egg_record_id INTEGER PRIMARY KEY, flock_id INTEGER NOT NULL REFERENCES dim_flock(flock_id),
  collection_date TEXT NOT NULL, eggs_collected INTEGER NOT NULL CHECK(eggs_collected >= 0),
  cracked_eggs INTEGER NOT NULL CHECK(cracked_eggs >= 0 AND cracked_eggs <= eggs_collected),
  UNIQUE(flock_id, collection_date)
);
CREATE TABLE IF NOT EXISTS fact_incubation_batch (
  batch_id INTEGER PRIMARY KEY, batch_code TEXT NOT NULL UNIQUE,
  breed_id INTEGER NOT NULL REFERENCES dim_breed(breed_id), set_date TEXT NOT NULL,
  eggs_set INTEGER NOT NULL CHECK(eggs_set > 0), fertile_eggs INTEGER NOT NULL CHECK(fertile_eggs >= 0 AND fertile_eggs <= eggs_set),
  chicks_hatched INTEGER NOT NULL CHECK(chicks_hatched >= 0 AND chicks_hatched <= fertile_eggs)
);
CREATE TABLE IF NOT EXISTS fact_environmental_telemetry (
  telemetry_id INTEGER PRIMARY KEY, barn_id INTEGER NOT NULL REFERENCES dim_barn(barn_id),
  recorded_at TEXT NOT NULL, temperature_c REAL NOT NULL CHECK(temperature_c BETWEEN -10 AND 60),
  humidity_pct REAL NOT NULL CHECK(humidity_pct BETWEEN 0 AND 100),
  UNIQUE(barn_id, recorded_at)
);
CREATE INDEX IF NOT EXISTS idx_flock_breed ON dim_flock(breed_id);
CREATE INDEX IF NOT EXISTS idx_flock_barn ON dim_flock(barn_id);
CREATE INDEX IF NOT EXISTS idx_production_flock_date ON fact_production_observation(flock_id, observation_date);
CREATE INDEX IF NOT EXISTS idx_eggs_flock_date ON fact_egg_production(flock_id, collection_date);
CREATE INDEX IF NOT EXISTS idx_telemetry_barn_time ON fact_environmental_telemetry(barn_id, recorded_at);
