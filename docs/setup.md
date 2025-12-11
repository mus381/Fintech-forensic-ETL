# FinTech Forensic ETL — Setup Guide

## Prerequisites
- Docker 20.10+
- Docker Compose 1.29+
- Make (GNU Make)

## Quick Start
```bash
make build   # Build image
make up      # Start container
make run     # Test hello script
make test    # Run pytest suite
make down    # Stop container
```

## Directory Structure
- `src/` — Python ETL scripts
- `tests/` — Pytest test files
- `data/raw/` — Input data (CSV, JSON, etc.)
- `data/staging/` — Temporary processing area
- `data/clean/` — Validated, transformed output
- `data/quarantine/` — Rejected/malformed records

## Workflow
1. Drop raw files into `data/raw/`
2. Run ETL script: `make run`
3. Check output in `data/clean/`
4. Review quarantined records in `data/quarantine/`
5. Run tests: `make test`

## Extending the Pipeline
- Add new scripts to `src/`
- Add corresponding tests to `tests/`
- Update Makefile targets as needed
