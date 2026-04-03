# Energetech Technical Screening Submission

This repository contains both parts of the screening task:

- `part1/`: end-to-end deal memo processing, including structured extraction, deterministic validation checks, and local credit rule evaluation.
- `docs/architecture.md`: 4-week design proposal for pre-confirmation real-time credit risk alerting.

## Flow

Part 1 processing flow:

`Deal memo input -> structured extraction -> deterministic validation -> credit rule evaluation -> final response payload`

Part 2 target operating flow:

`Incoming deal -> extraction -> exposure and limit checks -> alert decision -> desk notification + audit log`

## Running Part 1

1. Create an environment: `python3 -m venv .venv`
2. Activate it: `source .venv/bin/activate`
3. Install dependencies: `pip install -r requirements.txt`
4. Add credentials in `.env`: `OPENAI_API_KEY=...`
5. Run: `python -m part1`

## Working assumptions

- Credit check is performed against the buyer counterparty.
- `total_value_usd` is validated against `volume_mmbtu * price_usd_per_mmbtu`.
- If extraction fails, the script returns a safe fallback payload with explicit validation flags.

## What I would improve with more time

I would add unit coverage for boundary and malformed memo cases, introduce counterparty master-data normalization before risk checks, add retry and timeout policies around external calls, and provide a small CLI interface for processing memo files in batch mode.
