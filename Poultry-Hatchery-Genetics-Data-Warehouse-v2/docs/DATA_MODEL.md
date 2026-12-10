# Data model and table grain

| Table | Type | Grain |
|---|---|---|
| `dim_breed` | Dimension | One row per genetic line |
| `dim_barn` | Dimension | One row per barn |
| `dim_flock` | Dimension | One row per flock placement |
| `dim_bird` | Dimension | One row per individually tracked bird |
| `bridge_pedigree` | Bridge | One bird-parent relationship |
| `fact_production_observation` | Fact | One flock at one observation date; feed and biomass are cumulative snapshots |
| `fact_egg_production` | Fact | One flock on one egg-collection date |
| `fact_incubation_batch` | Fact | One incubation batch |
| `fact_environmental_telemetry` | Fact | One barn at one timestamp |

Surrogate keys identify dimensions and facts; natural keys are protected with uniqueness constraints. Fact tables reference dimensions through foreign keys. Production FCR uses `LAG` to derive interval deltas rather than summing cumulative snapshots.
