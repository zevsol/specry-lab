import contextlib
import io
import json
from pathlib import Path
import sys
import unittest

_UNIT_INDEXING = Path(__file__).resolve().parents[1]
if str(_UNIT_INDEXING) not in sys.path:
    sys.path.insert(0, str(_UNIT_INDEXING))

import fixture  # noqa: E402
import runner  # noqa: E402


def make_unit(unit_id, display_name, scope="inbox", aliases=()):
    return fixture.MockUnit(
        id=unit_id,
        scenario="test",
        candidate_type="custom-type",
        display_name=display_name,
        scope=scope,
        aliases=aliases,
        related_ids=(),
    )


class ExperimentRunnerTests(unittest.TestCase):
    def test_each_scenario_runs_three_strategies_on_the_same_units(self):
        result = runner.run_experiment(size=8, seed=11)

        self.assertEqual(tuple(result["scenarios"]), fixture.SCENARIOS)
        for scenario in fixture.SCENARIOS:
            scenario_result = result["scenarios"][scenario]
            unit_ids = [f"{scenario}-{index:04d}" for index in range(1, 9)]
            self.assertEqual(scenario_result["unit_count"], 8)
            self.assertEqual(scenario_result["unit_ids"], unit_ids)
            self.assertEqual(
                tuple(scenario_result["strategies"]), runner.STRATEGY_NAMES
            )

            query_sets = []
            for strategy_result in scenario_result["strategies"].values():
                self.assertEqual(
                    [item["unit_id"] for item in strategy_result["assignments"]],
                    unit_ids,
                )
                self.assertEqual(
                    strategy_result["uniqueness"]["object_count"], len(unit_ids)
                )
                query_sets.append(
                    [item["query"] for item in strategy_result["queries"]]
                )
            self.assertEqual(query_sets[0], query_sets[1])
            self.assertEqual(query_sets[1], query_sets[2])

    def test_parameters_scale_and_candidate_types_are_configurable(self):
        result = runner.run_experiment(
            size=3,
            seed=5,
            scenarios=(fixture.SCENARIO_TEAM,),
            candidate_types=("custom-unit",),
        )

        self.assertEqual(
            result["parameters"],
            {
                "size": 3,
                "seed": 5,
                "scenarios": (fixture.SCENARIO_TEAM,),
                "candidate_types": ("custom-unit",),
            },
        )
        units = result["scenarios"][fixture.SCENARIO_TEAM]["units"]
        self.assertEqual(len(units), 3)
        self.assertEqual({unit["candidate_type"] for unit in units}, {"custom-unit"})

    def test_results_are_deterministic_and_render_as_stable_json(self):
        first = runner.run_experiment(size=4, seed=9)
        second = runner.run_experiment(size=4, seed=9)

        self.assertEqual(first, second)
        rendered = runner.render_json(first)
        self.assertEqual(rendered, runner.render_json(second))
        parsed = json.loads(rendered)
        self.assertEqual(parsed["parameters"]["size"], 4)
        self.assertEqual(
            parsed["parameters"]["scenarios"], list(fixture.SCENARIOS)
        )
        self.assertEqual(list(parsed["scenarios"]), sorted(fixture.SCENARIOS))
        self.assertTrue(rendered.endswith("\n"))

    def test_cli_emits_only_json_for_selected_scenario(self):
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            exit_code = runner.main(
                [
                    "--size",
                    "2",
                    "--seed",
                    "3",
                    "--scenario",
                    fixture.SCENARIO_PERSONAL,
                    "--candidate-type",
                    "custom-unit",
                ]
            )

        self.assertEqual(exit_code, 0)
        result = json.loads(stdout.getvalue())
        self.assertEqual(
            list(result["scenarios"]), [fixture.SCENARIO_PERSONAL]
        )
        self.assertEqual(result["parameters"]["size"], 2)
        self.assertEqual(result["parameters"]["candidate_types"], ["custom-unit"])


class StrategyRunTests(unittest.TestCase):
    def test_conflicts_misses_and_candidate_scans_are_itemized(self):
        units = (
            make_unit("first", "Ｓｅａｒｃｈ", aliases=("lookup",)),
            make_unit("second", "Ｓｅａｒｃｈ", aliases=("lookup",)),
        )

        result = runner.run_strategies(units)

        self.assertEqual(
            result["hierarchical"]["uniqueness"]["conflict_object_count"], 0
        )
        self.assertEqual(
            result["semantic_path"]["uniqueness"]["conflict_object_count"], 2
        )
        self.assertEqual(
            len(result["semantic_path"]["normalized_collisions"]), 1
        )
        self.assertEqual(
            result["opaque_alias"]["uniqueness"]["conflict_object_count"], 0
        )
        for strategy_result in result.values():
            self.assertEqual(strategy_result["retrieval"]["query_count"], 3)
            self.assertEqual(strategy_result["retrieval"]["miss_count"], 1)
            self.assertEqual(
                strategy_result["retrieval"]["ambiguous_query_count"], 2
            )
        self.assertEqual(
            result["hierarchical"]["retrieval"]["candidate_scan_count"], 6
        )
        self.assertEqual(
            result["semantic_path"]["retrieval"]["candidate_scan_count"], 6
        )
        self.assertEqual(
            result["opaque_alias"]["retrieval"]["candidate_scan_count"], 4
        )

    def test_rename_and_reorder_impact_is_preserved_per_strategy(self):
        units = (
            make_unit("first", "Alpha"),
            make_unit("second", "Beta"),
        )

        result = runner.run_strategies(units)

        hierarchical_impact = result["hierarchical"]["rename_impact"]
        self.assertEqual(len(hierarchical_impact["reassignments"]), 2)
        self.assertEqual(len(hierarchical_impact["reference_collisions"]), 2)
        self.assertEqual(
            result["semantic_path"]["rename_impact"]["unresolved_references"],
            ("inbox/Alpha",),
        )
        opaque_impact = result["opaque_alias"]["rename_impact"]
        self.assertEqual(opaque_impact["identifier_changes"], [])
        self.assertEqual(opaque_impact["unresolved_identifier_references"], [])
        self.assertEqual(opaque_impact["old_display_query"]["query"], "Alpha")
        self.assertEqual(opaque_impact["old_display_query"]["candidate_unit_ids"], ())

    def test_empty_units_still_report_a_deterministic_miss(self):
        result = runner.run_strategies(())

        for strategy_result in result.values():
            self.assertEqual(strategy_result["assignments"], [])
            self.assertEqual(strategy_result["uniqueness"]["object_count"], 0)
            self.assertEqual(strategy_result["uniqueness"]["conflict_rate"], 0.0)
            self.assertEqual(strategy_result["retrieval"]["query_count"], 1)
            self.assertEqual(strategy_result["retrieval"]["miss_count"], 1)
            self.assertEqual(
                strategy_result["queries"],
                [
                    {
                        "query": "__missing__",
                        "candidate_unit_ids": (),
                        "candidate_scans": 0,
                    }
                ],
            )


if __name__ == "__main__":
    unittest.main()
