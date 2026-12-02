"""可替换的最小单元 Mock 数据；所有值仅用于本地索引实验。"""

from dataclasses import dataclass
import random
from typing import Sequence, Tuple

SCENARIO_PERSONAL = "personal"
SCENARIO_TEAM = "team"
SCENARIO_JAPAN_REGULATED = "japan-regulated"
SCENARIOS = (SCENARIO_PERSONAL, SCENARIO_TEAM, SCENARIO_JAPAN_REGULATED)

CANDIDATE_FEATURE_SLICE = "feature-slice"
CANDIDATE_STATE_NODE = "state-node"
CANDIDATE_SKILL_ID = "skill-id"
CANDIDATE_INTERFACE_CONTRACT = "interface-contract"
DEFAULT_CANDIDATE_TYPES = (
    CANDIDATE_FEATURE_SLICE,
    CANDIDATE_STATE_NODE,
    CANDIDATE_SKILL_ID,
    CANDIDATE_INTERFACE_CONTRACT,
)


@dataclass(frozen=True)
class MockUnit:
    id: str
    scenario: str
    candidate_type: str
    display_name: str
    scope: str
    aliases: Tuple[str, ...]
    related_ids: Tuple[str, ...]


_NAME_FIXTURES = (
    ("Search", ("search", "搜索", "検索")),
    ("Checkout", ("checkout", "结算", "精算")),
    ("审批", ("approval", "承認")),
    ("状態遷移", ("state transition", "状态迁移")),
)
_SCOPES = ("inbox", "catalog/search", "workflow/approval", "contracts/public")


def generate_units(
    size: int,
    scenario: str = SCENARIO_PERSONAL,
    candidate_types: Sequence[str] = DEFAULT_CANDIDATE_TYPES,
    seed: int = 0,
) -> Tuple[MockUnit, ...]:
    if size < 0:
        raise ValueError("size must be non-negative")
    if not scenario:
        raise ValueError("scenario must not be empty")

    types = tuple(candidate_types)
    if not types:
        raise ValueError("candidate_types must not be empty")
    if any(not candidate_type for candidate_type in types):
        raise ValueError("candidate types must not be empty")

    rng = random.Random(seed)
    units = []
    for index in range(size):
        unit_id = f"{scenario}-{index + 1:04d}"
        display_name, aliases = rng.choice(_NAME_FIXTURES)
        related_ids = ()
        if size > 1:
            related_ids = (f"{scenario}-{(index + 1) % size + 1:04d}",)
        units.append(
            MockUnit(
                id=unit_id,
                scenario=scenario,
                candidate_type=types[index % len(types)],
                display_name=display_name,
                scope=rng.choice(_SCOPES),
                aliases=aliases,
                related_ids=related_ids,
            )
        )
    return tuple(units)


def boundary_units() -> Tuple[MockUnit, ...]:
    return (
        MockUnit(
            id="edge-search-personal",
            scenario=SCENARIO_PERSONAL,
            candidate_type=CANDIDATE_FEATURE_SLICE,
            display_name="Search",
            scope="personal/inbox",
            aliases=("search", "搜索"),
            related_ids=("edge-search-team",),
        ),
        MockUnit(
            id="edge-search-team",
            scenario=SCENARIO_TEAM,
            candidate_type=CANDIDATE_INTERFACE_CONTRACT,
            display_name="Search",
            scope="team/catalog",
            aliases=("search", "検索"),
            related_ids=("edge-search-personal",),
        ),
        MockUnit(
            id="edge-search-japan-node",
            scenario=SCENARIO_JAPAN_REGULATED,
            candidate_type=CANDIDATE_STATE_NODE,
            display_name="検索",
            scope="japan/workflow",
            aliases=("Search", "搜索"),
            related_ids=("edge-search-japan-contract",),
        ),
        MockUnit(
            id="edge-search-japan-contract",
            scenario=SCENARIO_JAPAN_REGULATED,
            candidate_type=CANDIDATE_INTERFACE_CONTRACT,
            display_name="検索",
            scope="japan/workflow",
            aliases=("search", "けんさく"),
            related_ids=("edge-search-japan-node",),
        ),
        MockUnit(
            id="edge-search-chinese",
            scenario=SCENARIO_PERSONAL,
            candidate_type=CANDIDATE_FEATURE_SLICE,
            display_name="搜索",
            scope="personal/inbox",
            aliases=("Search", "検索"),
            related_ids=("edge-search-personal",),
        ),
    )
