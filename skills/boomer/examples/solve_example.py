"""Run the bundled two-mapping example and verify its hand-derived alternatives."""

from itertools import product
from math import isclose, prod
from pathlib import Path

from boomer.io import load_kb
from boomer.model import KB, SearchConfig
from boomer.reasoners import get_reasoner
from boomer.search import solve


def main() -> None:
    kb = load_kb(Path(__file__).with_name("competing-mappings.yaml"))
    config = SearchConfig(
        timeout_seconds=60,
        max_candidate_solutions=0,
        partition_initial_threshold=len(kb.pfacts),
        max_pfacts_per_clique=None,
    )
    reasoner = get_reasoner(config.reasoner_class)
    assert reasoner.reason(KB(facts=kb.facts), []).satisfiable

    # This is deliberately limited to the two-pfact fixture: four assignments.
    # Both equivalences together collapse the strict sensor/device distinction.
    assert len(kb.pfacts) == 2
    worlds: dict[tuple[bool, ...], float] = {}
    for values in product((False, True), repeat=2):
        consistent = reasoner.reason(kb, list(enumerate(values))).satisfiable
        assert consistent == (values != (True, True))
        if consistent:
            worlds[values] = prod(
                pf.prob if value else 1 - pf.prob
                for pf, value in zip(kb.pfacts, values)
            )

    ranked = sorted(worlds, key=lambda values: worlds[values], reverse=True)
    total = sum(worlds.values())
    for values in ranked:
        print(f"assignment={values}, weight={worlds[values]:.2f}")

    solution = solve(kb, config=config)
    assert not solution.timed_out
    assert not solution.sub_solutions
    assert solution.number_of_satisfiable_combinations == len(worlds) == 3
    assert tuple(sp.truth_value for sp in solution.solved_pfacts) == ranked[0]
    assert isclose(solution.prior_prob, worlds[ranked[0]])
    assert isclose(solution.posterior_prob, worlds[ranked[0]] / total)
    assert isclose(
        solution.confidence,
        worlds[ranked[0]] / (worlds[ranked[0]] + worlds[ranked[1]]),
    )
    for index, sp in enumerate(solution.solved_pfacts):
        marginal = sum(weight for values, weight in worlds.items() if values[index])
        assert isclose(sp.posterior_prob, marginal / total)
    print(f"posterior={solution.posterior_prob:.6f}")
    print(f"confidence={solution.confidence:.6f}")
    print(
        "Verified all four assignments, three consistent alternatives, and marginals."
    )


if __name__ == "__main__":
    main()
