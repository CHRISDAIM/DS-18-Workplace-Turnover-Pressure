# Workplace turnover pressure simulator

Support aggregate workforce capacity discussions by forecasting national quits and letting the reader stress-test explicit quit-pressure assumptions.

[Open the report source](docs/index.html) · [Read machine-readable results](docs/results.json)

## Reproduce

Using Python 3.11+, run:

```sh
python -m venv .venv
# Activate .venv (Windows PowerShell: .venv/Scripts/Activate.ps1)
pip install -r requirements.txt
python run.py
python -m unittest discover
python -m http.server 8000 --directory docs
```

Open http://127.0.0.1:8000 for the static interface. No server or dashboard hosting is implied. Data are downloaded locally, not committed; use `DATA_CACHE` to reuse an input snapshot. Digests and URLs are recorded with results. Upstream series can be revised, so output is only identical with the same input hashes.

## Data

[U.S. BLS JOLTS methodology](https://www.bls.gov/jlt/) · [FRED JTSQUL series](https://fred.stlouisfed.org/series/JTSQUL)

## Limitations

Monthly revised national series; pseudo-out-of-sample based on observation months, not original release vintages. National quits do not measure individual attrition or burnout. No overtime, compensation, tenure, or team evidence; do not use for individual employment actions.

## Monitoring plan

Log release vintages and revisions; compare last-six-month rolling MAE against persistence and escalate sustained deterioration. Do not infer employees’ burnout.

This is a portfolio research prototype, not a production decision system.
