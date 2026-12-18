"""JSON persistence for Planck 2 hardware Receipts."""
from __future__ import annotations

import json
from pathlib import Path

from .solvers import Receipt


def save_receipt(receipt: Receipt, path: str | Path) -> Path:
    """Save a Receipt to a JSON file."""
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "backend": receipt.backend,
        "job_ids": receipt.job_ids,
        "verify_urls": receipt.verify_urls,
        "n_vars": receipt.n_vars,
        "qubo_energy": receipt.qubo_energy,
        "elapsed": receipt.elapsed,
        "meta": receipt.meta,
    }
    p.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return p


def load_receipt(path: str | Path) -> Receipt:
    """Load a Receipt from a JSON file."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return Receipt(**data)
