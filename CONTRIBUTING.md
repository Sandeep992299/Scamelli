# Contributing to Scamelli

Welcome to the Scamelli Empire! Contributions are welcome—whether it's improving financial models, adding anomaly detectors, or sharpening Lolan Scamelli's executive roasts.

## Local Development Setup

```bash
git clone https://github.com/scamelli/scamelli.git
cd scamelli
python -m venv .venv
# Windows: .venv\Scripts\activate
# Unix/macOS: source .venv/bin/activate
pip install -e ".[all,dev]"
```

## Running Tests & Linting

```bash
pytest
ruff check src tests
```

## Engineering Guidelines

1. Keep underlying financial math strictly separated from Lolan's comedy layer.
2. Use `decimal.Decimal` and `Money` for monetary values—never mix currencies silently.
3. Never silently treat missing user data as zero; raise `InsufficientDataError` or return `None` with explicit labels.
4. Add unit tests for all new features and verify with `pytest`.
