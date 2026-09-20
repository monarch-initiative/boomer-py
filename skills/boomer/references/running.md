# Execution and interpretation

## Locate the runtime and skill independently

The skill contains instructions and fixtures. Install BOOMER separately into
the target project's environment. A reproducible source-checkout setup is:

```bash
git clone https://github.com/monarch-initiative/boomer-py.git
cd boomer-py
uv sync --frozen
uv run --frozen python -m boomer.cli solve --help
```

This requires Git, uv, and Python 3.10+. Record the checkout revision with
`git rev-parse HEAD` and any local changes. For reproducing a prior analysis,
check out its recorded revision before syncing. The Python distribution and
import are named `boomer`; the repository is `boomer-py`. There is no required
DisMech checkout, ontology service, or prescribed data directory.

In an existing environment, verify what will actually run:

```bash
python -c 'import boomer; from importlib.metadata import version; print(boomer.__file__); print(version("boomer"))'
python -m boomer.cli solve --help
```

The following commands run in the BOOMER checkout. Set `BOOMER_SKILL_DIR` to
the directory containing this skill's `SKILL.md`; in this repository:

```bash
BOOMER_SKILL_DIR="$PWD/skills/boomer"
BOOMER_RUN_DIR="$(mktemp -d)"
```

For a skill copied into another project, use its actual installed location,
not a path relative to the user's current directory. The examples also run
with that project's `python` in place of `uv run --frozen python` when BOOMER is
already installed. `boomer-cli` and `pyboomer` are equivalent console entrypoints.

## Representative run

```bash
uv run --frozen python -m boomer.cli solve \
  "$BOOMER_SKILL_DIR/examples/competing-mappings.yaml" \
  --timeout 60 -O json -o "$BOOMER_RUN_DIR/solution.json"
uv run --frozen python "$BOOMER_SKILL_DIR/examples/solve_example.py"
```

The synthetic KB has a hard assertion that a sensor is strictly narrower than
a device. Its two uncertain equivalences cannot both hold. Priors 0.8 and 0.6
are chosen only to make the arithmetic transparent:

| A:device = B:device | A:device = B:sensor | Consistent? | Prior weight |
| --- | --- | --- | --- |
| True | True | No: collapses a strict subclass | 0.48, excluded |
| True | False | Yes, best | 0.32 |
| False | True | Yes, next | 0.12 |
| False | False | Yes | 0.08 |

Consistent mass is 0.52. The best assignment has prior weight 0.32,
whole-solution posterior `8/13`, and confidence `8/11`. The two mapping marginals
are `8/13` and `3/13`. The API example enumerates all four Boolean assignments
once, checks the hand-derived consistency table, and compares the solver's
assignment, scores, count, and marginals. This validates the tiny example,
not the reasoner's support for other constructs or the completeness of large
searches. Its configuration includes a timeout and avoids partitioning.

For another built-in example or serialization conversion:

```bash
uv run --frozen python -m boomer.cli solve boomer.datasets.animals \
  --timeout 60 -O json -o "$BOOMER_RUN_DIR/animals.json"
uv run --frozen python -m boomer.cli convert \
  "$BOOMER_SKILL_DIR/examples/competing-mappings.yaml" \
  -o "$BOOMER_RUN_DIR/kb.json"
```

`convert` and `merge` write KB JSON/YAML. For merging actual independent inputs,
inspect `python -m boomer.cli merge --help` and audit duplicates before solving.
Neither command converts a `Solution` back into its original KB.

## Search limits and artifacts

Inspect the installed `solve --help`; relevant controls in this checkout are:

| CLI | API `SearchConfig` field | Consequence |
| --- | --- | --- |
| `--timeout` | `timeout_seconds` | Search time limit; no timeout by default |
| `--max-iterations` | `max_iterations` | Iteration cap; default 1,000,000 |
| `--max-solutions` | `max_candidate_solutions` | Raw terminal-node budget; default 10,000, includes duplicate paths and unsatisfiable nodes |
| `--max-pfacts-per-clique` | `max_pfacts_per_clique` | May trigger partitioning and discard low-prior assertions; CLI default 100, API default 1,000 |

API `partition_initial_threshold` defaults to 200; it is not a solve CLI flag.
For a **small** KB, setting that threshold to at least the pfact count and
`max_pfacts_per_clique=None` disables automatic partitioning. Setting
`max_candidate_solutions=0` disables that cap but not the timeout/iteration cap.
Neither setting is a general guarantee of exhaustive search. Avoid treating
`--exhaustive-search-depth` as a top-k or proof-of-completeness option.

Use `-O json -o result.json` (or YAML) for machine-readable output. `--quiet`
suppresses CLI summaries but search still prints progress to stdout; redirecting
stdout to a JSON file can corrupt it. The explicit output file is clean.
`--threshold` filters console reporting, not the full structured result or the
search. `--output-dir` emits multiple renderings and component results, not a
ranked list of competing complete assignments.

Save the exact input and hash, source provenance, package revision/location,
effective configuration, command, exit status, logs, and structured result
together. BOOMER's result does not automatically record all of this. Keep
timeouts, capped attempts, stale inputs, and different revisions separate in
batch summaries. A labels-only change is not independent evidence about a
mapping; preserve the original run when enriching its display.

## Interpreting incomplete or partitioned results

Scores normalize over the distinct consistent assignments **found**. Caps or
timeouts may change rankings and marginals. Inspect
`number_of_satisfiable_combinations` before interpreting confidence: zero found
does not justify a mapping decision or prove unsatisfiability after a partial
search. A confidence of 1 can occur when only one candidate was found, and the
current implementation can also report it for a zero-mass unsatisfiable result.

`number_of_combinations` counts raw terminal nodes, not distinct solutions.
`proportion_of_combinations_explored` is an estimate affected by search-path
duplication; even 1.0 is not a completeness certificate. There is no reliable
explicit termination-reason field for every cap at this revision.

For partitioned results, the implementation multiplies component confidence,
prior, and posterior values, concatenates pfacts, and sums satisfiable counts.
Thus aggregate confidence is **not** a comparison of the globally best two
assignments, and the summed count is not a count of full joint assignments.
Check each `sub_solutions` entry, duplicated/omitted assertions, and the combined
assignment's consistency against the original KB before drawing conclusions.

The inspected checkout has known [partitioning](https://github.com/monarch-initiative/boomer-py/issues/15),
[search bookkeeping](https://github.com/monarch-initiative/boomer-py/issues/24),
and [search ordering](https://github.com/monarch-initiative/boomer-py/issues/23)
limitations. Distinct-solution probability aggregation is present (PR #39),
but it does not solve those other issues. Re-check code and issue status on
new revisions; avoid carrying downstream patches into an unrelated project.
