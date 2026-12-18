"""Solver backend for Ojanvu Planck 2 via the official `ojanvu` SDK."""
from __future__ import annotations

import os
import time
from dataclasses import dataclass, field
from typing import Optional, Sequence

import numpy as np

DEFAULT_NATIVE_DENSE_LIMIT = 512
DEFAULT_VERIFY_BASE = "https://cloud.ojanvu.com/verify"

_CONFIG: dict = {
    "api_key": None,
    "shots": 400,
    "shots_per_block": 64,
    "block_size": 512,
    "sweeps": 2,
    "annealing_steps": 60,
    "native_dense_limit": DEFAULT_NATIVE_DENSE_LIMIT,
    "verify_base": DEFAULT_VERIFY_BASE,
}


def configure(
    api_key: Optional[str] = None,
    shots: Optional[int] = None,
    shots_per_block: Optional[int] = None,
    block_size: Optional[int] = None,
    sweeps: Optional[int] = None,
    annealing_steps: Optional[int] = None,
    native_dense_limit: Optional[int] = None,
    verify_base: Optional[str] = None,
) -> None:
    """Configure Ojanvu Planck 2 defaults."""
    if api_key is not None:
        _CONFIG["api_key"] = api_key
    if shots is not None:
        _CONFIG["shots"] = int(shots)
    if shots_per_block is not None:
        _CONFIG["shots_per_block"] = int(shots_per_block)
    if block_size is not None:
        _CONFIG["block_size"] = int(block_size)
    if sweeps is not None:
        _CONFIG["sweeps"] = int(sweeps)
    if annealing_steps is not None:
        _CONFIG["annealing_steps"] = int(annealing_steps)
    if native_dense_limit is not None:
        _CONFIG["native_dense_limit"] = int(native_dense_limit)
    if verify_base is not None:
        _CONFIG["verify_base"] = verify_base.rstrip("/")


@dataclass
class BackendResult:
    x: np.ndarray
    energy: float
    backend: str
    elapsed: float
    job_id: Optional[str] = None
    meta: dict = field(default_factory=dict)

    @property
    def verify_url(self) -> Optional[str]:
        base = _CONFIG["verify_base"]
        return f"{base}?job={self.job_id}" if self.job_id else None


class PlanckJob:
    """Non-blocking handle for a submitted Planck 2 QUBO/BQM job."""

    def __init__(self, job, Q: np.ndarray, route: str, shots: int, t0: float):
        self._job = job
        self._Q = Q
        self._route = route
        self._shots = shots
        self._t0 = t0

    @property
    def job_id(self) -> Optional[str]:
        return getattr(self._job, "job_id", None)

    @property
    def verify_url(self) -> Optional[str]:
        base = _CONFIG["verify_base"]
        return f"{base}?job={self.job_id}" if self.job_id else None

    def result(self, timeout_sec: Optional[float] = None) -> BackendResult:
        res = (
            self._job.result(timeout_sec=timeout_sec)
            if timeout_sec is not None
            else self._job.result()
        )
        x = PlanckBackend._bits(res, self._Q.shape[0])
        return BackendResult(
            x,
            _energy(self._Q, x),
            PlanckBackend.name,
            time.perf_counter() - self._t0,
            job_id=getattr(res, "job_id", None) or self.job_id,
            meta={"route": self._route, "shots": self._shots},
        )


def _energy(Q: np.ndarray, x: np.ndarray) -> float:
    x = np.asarray(x, dtype=float)
    return float(x @ Q @ x)


class PlanckBackend:
    """Ojanvu Planck 2 via the official `ojanvu` SDK.

    <= native_dense_limit (default 512) variables -> client.solve_qubo (native dense)
    >  native_dense_limit variables               -> client.solve_hybrid_qubo (sparse BQM)
    """

    name = "planck2"

    def __init__(
        self,
        api_key: Optional[str] = None,
        shots: Optional[int] = None,
        shots_per_block: Optional[int] = None,
        block_size: Optional[int] = None,
        sweeps: Optional[int] = None,
        annealing_steps: Optional[int] = None,
        native_dense_limit: Optional[int] = None,
        client=None,
    ):
        self.shots = int(shots if shots is not None else _CONFIG["shots"])
        self.shots_per_block = int(
            shots_per_block if shots_per_block is not None else _CONFIG["shots_per_block"]
        )
        self.block_size = int(
            block_size if block_size is not None else _CONFIG["block_size"]
        )
        self.sweeps = int(sweeps if sweeps is not None else _CONFIG["sweeps"])
        self.annealing_steps = int(
            annealing_steps if annealing_steps is not None else _CONFIG["annealing_steps"]
        )
        self.native_dense_limit = int(
            native_dense_limit if native_dense_limit is not None else _CONFIG["native_dense_limit"]
        )
        if client is None:
            try:
                from ojanvu import OjanvuClient
            except ImportError as e:
                raise ImportError("Planck backend requires `pip install ojanvu`") from e
            key = api_key or _CONFIG["api_key"] or os.environ.get("OJANVU_API_KEY")
            if not key:
                raise RuntimeError(
                    "No Ojanvu API key found: set OJANVU_API_KEY or call onx.configure(api_key=...)"
                )
            client = OjanvuClient(api_key=key)
        self.client = client

    @staticmethod
    def _bits(res, n: int) -> np.ndarray:
        b = getattr(res, "best_bitstring", None)
        if b is None:
            raise RuntimeError("SDK result has no best_bitstring")
        if isinstance(b, str):
            b = [int(c) for c in b.strip() if c in "01"]
        x = np.asarray(b, dtype=np.int8)
        if x.size != n:
            raise RuntimeError(f"Planck returned {x.size} bits for {n} variables")
        return x

    def submit(self, Q: np.ndarray, name: str = "ojanvu-nx") -> PlanckJob:
        """Submit a QUBO to Planck 2 and return a non-blocking PlanckJob handle."""
        t0 = time.perf_counter()
        n = Q.shape[0]
        if n <= self.native_dense_limit:
            job = self.client.solve_qubo(
                matrix=Q.tolist(), shots=self.shots, name=name
            )
            route = "native-dense"
        else:
            iu, ju = np.nonzero(np.triu(Q, k=1))
            edges = [[int(i), int(j), float(Q[i, j])] for i, j in zip(iu, ju)]
            job = self.client.solve_hybrid_qubo(
                n_vars=n,
                linear=np.diag(Q).tolist(),
                edges=edges,
                block_size=self.block_size,
                sweeps=self.sweeps,
                annealing_steps=self.annealing_steps,
                shots_per_block=self.shots_per_block,
                name=name,
            )
            route = "hybrid-bqm"
        return PlanckJob(job, Q, route, self.shots, t0)

    def solve(self, Q: np.ndarray, name: str = "ojanvu-nx", **_) -> BackendResult:
        return self.submit(Q, name=name).result()

    def solve_batch(
        self,
        matrices: Sequence[np.ndarray],
        names: Optional[Sequence[str]] = None,
        timeout_sec: Optional[float] = None,
    ) -> list[BackendResult]:
        """Submit a batch of QUBOs concurrently and collect their results."""
        job_names = names if names is not None else [f"ojanvu-nx-{i}" for i in range(len(matrices))]
        jobs = [self.submit(Q, name=nm) for Q, nm in zip(matrices, job_names)]
        return [j.result(timeout_sec=timeout_sec) for j in jobs]


def get_backend(backend: Optional[PlanckBackend] = None) -> PlanckBackend:
    if isinstance(backend, PlanckBackend):
        return backend
    return PlanckBackend()
