from __future__ import annotations

from dataclasses import dataclass

from src.pipelines.agents.profiles import DEFAULT_AGENT_NAME, list_sql_agent_profiles


def _comparison_label_for_agent(name: str) -> str:
    labels = {
        "sql_agent_starter": "Agent (Starter)",
    }
    return labels.get(name, name)


@dataclass(frozen=True)
class BenchmarkSystemSpec:
    name: str
    kind: str
    description: str
    comparison_label: str
    agent_name: str | None = None


def _build_registry() -> dict[str, BenchmarkSystemSpec]:
    systems: dict[str, BenchmarkSystemSpec] = {
        "baseline_v1": BenchmarkSystemSpec(
            name="baseline_v1",
            kind="baseline",
            description="Single-LLM baseline with schema markdown pre-injected into the prompt.",
            comparison_label="Baseline",
        ),
    }
    for profile in list_sql_agent_profiles():
        systems[profile.name] = BenchmarkSystemSpec(
            name=profile.name,
            kind="agent",
            description=profile.description,
            comparison_label=_comparison_label_for_agent(profile.name),
            agent_name=profile.name,
        )
    return systems


BENCHMARK_SYSTEMS = _build_registry()
DEFAULT_BENCHMARK_SYSTEMS = (DEFAULT_AGENT_NAME, "baseline_v1")


def list_benchmark_systems() -> list[BenchmarkSystemSpec]:
    return list(BENCHMARK_SYSTEMS.values())


def get_benchmark_system(name: str) -> BenchmarkSystemSpec:
    try:
        return BENCHMARK_SYSTEMS[name]
    except KeyError as exc:
        available = ", ".join(BENCHMARK_SYSTEMS)
        raise ValueError(f"Unknown benchmark system '{name}'. Available: {available}") from exc


def resolve_benchmark_systems(value: str | None) -> list[BenchmarkSystemSpec]:
    if value is None or value.strip() == "":
        names = list(DEFAULT_BENCHMARK_SYSTEMS)
    else:
        lowered = value.strip().lower()
        if lowered == "all":
            names = list(BENCHMARK_SYSTEMS)
        else:
            names = [part.strip() for part in value.split(",") if part.strip()]

    ordered_names: list[str] = []
    seen: set[str] = set()
    for name in names:
        if name not in seen:
            ordered_names.append(name)
            seen.add(name)

    return [get_benchmark_system(name) for name in ordered_names]
