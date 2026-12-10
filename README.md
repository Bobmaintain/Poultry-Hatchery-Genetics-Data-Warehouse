# Poultry Hatchery & Genetics Data Warehouse 

A reproducible, SQLite-based portfolio project for poultry production, hatchery operations, pedigree/genetic-line tracking, and environmental monitoring. Built with Python's standard library; no third-party packages are required.

## Requirements
- Python 3.10+
- SQLite (included with Python)

## Quick start
Run from this directory:

```bash
python poultry_warehouse.py all
```

This creates the database, loads the bundled synthetic CSV data, validates records, prints KPI summaries, and writes CSV reports into `output/`.

Individual commands:

```bash
python poultry_warehouse.py init
python poultry_warehouse.py load
python poultry_warehouse.py validate
python poultry_warehouse.py report
python poultry_warehouse.py export
```

Use a different database path with `--db /path/to/file.db`.

## Model contents
- Dimensions: breed/genetic line, barn, flock, bird.
- Bridge: bird-to-parent pedigree relationships.
- Facts: periodic flock production observations, daily egg production, incubation batches, and environmental telemetry.
- Constraints: primary keys, foreign keys, uniqueness, checks, and indexes.

## KPI definitions
- Fertility % = fertile eggs / eggs set × 100.
- Hatchability of eggs set % = chicks hatched / eggs set × 100.
- Hatch of fertile % = chicks hatched / fertile eggs × 100.
- Interval FCR = feed used during an observation interval / live biomass gain during that interval. Feed and biomass are cumulative snapshots; the first observation uses its cumulative values. FCR is NULL where biomass gain is zero or negative.
- Mortality count is recorded per observation interval and summed for reporting. Mortality percentage is cumulative mortality / initial placement × 100.

## Data quality and limitations
The sample data is synthetic and for demonstration only. The loader normalizes text and known genetic-line aliases, rejects duplicate natural keys and invalid values, and enables foreign-key enforcement. The warehouse is a local portfolio demonstration, not a production deployment. Production use would require governed source systems, authentication, orchestration, audit logging, monitoring, retention policies, and validated genetic evaluation methods.

See `docs/DATA_MODEL.md` and `docs/DATA_DICTIONARY.md` for design details.
