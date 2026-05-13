from __future__ import annotations

from dataclasses import dataclass

from src.pipelines.agents.config import MODEL_NAME, TEMPERATURE
from src.pipelines.agents.prompts.analysis import ANALYSIS_SYSTEM_PROMPT
from src.pipelines.agents.prompts.brainstorm import BRAINSTORM_SYSTEM_PROMPT
from src.pipelines.agents.prompts.schema_advisor import SCHEMA_ADVISOR_SYSTEM_PROMPT
from src.pipelines.agents.prompts.starter import STARTER_SYSTEM_PROMPT


@dataclass(frozen=True)
class SQLAgentProfile:
    name: str
    description: str
    prompt: str
    model: str = MODEL_NAME
    temperature: float = TEMPERATURE


DEFAULT_AGENT_NAME = "sql_agent_starter"


_SQL_AGENT_PROFILES: tuple[SQLAgentProfile, ...] = (
    SQLAgentProfile(
        name="sql_agent_starter",
        description="Neutral starter SQL agent scaffold. Use this as the base profile for new agent variants.",
        prompt=STARTER_SYSTEM_PROMPT,
    ),
    SQLAgentProfile(
        name="sql_agent_with_retry",
        description="SQL agent wrapped in an explicit self-correction loop that re-invokes the agent up to 3 times when execute_sql fails.",
        prompt=STARTER_SYSTEM_PROMPT,
    ),
    SQLAgentProfile(
        name="analysis_agent",
        description="Interprets query results: trends, comparisons, anomalies, drivers.",
        prompt=ANALYSIS_SYSTEM_PROMPT,
        temperature=0.3,
    ),
    SQLAgentProfile(
        name="schema_advisor_agent",
        description="Reviews schema design and recommends PK/FK/index/normalization changes.",
        prompt=SCHEMA_ADVISOR_SYSTEM_PROMPT,
        temperature=0.2,
    ),
    SQLAgentProfile(
        name="brainstorm_agent",
        description="Generates follow-up questions grouped by analytical category.",
        prompt=BRAINSTORM_SYSTEM_PROMPT,
        temperature=0.6,
    ),
)


SQL_AGENT_PROFILES = {profile.name: profile for profile in _SQL_AGENT_PROFILES}


def list_sql_agent_profiles() -> list[SQLAgentProfile]:
    return list(_SQL_AGENT_PROFILES)


def get_sql_agent_profile(name: str) -> SQLAgentProfile:
    try:
        return SQL_AGENT_PROFILES[name]
    except KeyError as exc:
        available = ", ".join(SQL_AGENT_PROFILES)
        raise ValueError(f"Unknown SQL agent profile '{name}'. Available: {available}") from exc
