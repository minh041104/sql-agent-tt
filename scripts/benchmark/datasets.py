from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from scripts.benchmark.experiment_manifest import ExperimentDatasetSpec


@dataclass(frozen=True)
class ResolvedDatasetTarget:
    kind: str
    db_id: str
    limit: int | None
    spider_root: Path

    @property
    def display_name(self) -> str:
        return f"{self.kind}:{self.db_id}"


def resolve_dataset_targets(dataset_specs: list[ExperimentDatasetSpec]) -> list[ResolvedDatasetTarget]:
    return [_resolve_dataset_target(spec) for spec in dataset_specs]


def _resolve_dataset_target(spec: ExperimentDatasetSpec) -> ResolvedDatasetTarget:
    kind = spec.kind.lower()
    if kind == "spider":
        return ResolvedDatasetTarget(
            kind="spider",
            db_id=spec.db_id,
            limit=spec.limit,
            spider_root=spec.spider_root,
        )
    raise ValueError(f"Unsupported dataset kind '{spec.kind}'. Add a dataset adapter in scripts/benchmark/datasets.py")

