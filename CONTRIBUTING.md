# Contributing to `qubiton`

Thank you for your interest in contributing to `qubiton`!

## Development Setup

```bash
git clone https://github.com/sivapinnasi/Qubiton.git
cd Qubiton
pip install -e ".[dev]"
```

## Running Checks

```bash
ruff check --select E,F,W src tests
mypy src
pytest -v
```

To run the live Planck 2 hardware tests, set `OJANVU_API_KEY`:

```bash
export OJANVU_API_KEY="oj_live_your_key_here"
pytest -v
```

## Pull Requests

1. Keep lines under 100 characters (`ruff` `E501`).
2. Add type annotations for new public functions (`mypy src`).
3. Include unit tests in `tests/test_qubiton.py`.
