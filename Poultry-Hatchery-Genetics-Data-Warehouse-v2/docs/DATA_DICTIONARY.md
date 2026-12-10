# Data dictionary

- `genetic_line`: canonical commercial strain/line label.
- `initial_birds`: number of birds placed in a flock.
- `cumulative_feed_kg`: cumulative feed consumed by the flock through the observation date.
- `live_biomass_kg`: estimated total live weight of flock at observation date.
- `mortality_count`: mortality recorded for the observation interval.
- `eggs_collected`, `cracked_eggs`: daily collection and cracked-egg counts.
- `eggs_set`, `fertile_eggs`, `chicks_hatched`: hatchery batch counts.
- `temperature_c`, `humidity_pct`: environmental sensor readings.
- `relationship`: pedigree role of the parent relative to the offspring (`SIRE` or `DAM`).

All sample values are synthetic. Dates use ISO 8601 date or datetime strings.
