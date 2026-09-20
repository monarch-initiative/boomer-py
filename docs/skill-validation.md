# BOOMER skill validation

Validated locally on 2026-09-20 against boomer-py
`ccaa0d680933f6b1d3883f51a489ca33b804551c` plus this skill/documentation change.
The initial worktree was clean. Repository instructions resolve through
`AGENTS.md` → `CLAUDE.md` → `CBORG-CODE.md`; all were read. Local branch/history
inspection and the repository's open/recent PRs showed no overlapping skill or
marketplace implementation. No solver code, notebooks, or dependency files were
changed.

## Sources and design

- Reviewed the body, actual three-file diff, and review discussion of
  [DisMech PR #11771](https://github.com/monarch-initiative/dismech/pull/11771),
  head `c228d690eddca7b9043b4e71c00e0971429a7b42`. Reused the methodology of
  source provenance, explicit mapping scope, competing assignments, distinct
  probability quantities, scoped regeneration, and separation of source evidence,
  solver findings, and curation judgment. Its reviews highlighted forward
  references to unmerged tooling; this skill references only bundled resources
  and commands checked in BOOMER itself. No DisMech paths, schemas, recipes,
  proxy-merge policy, or downstream patches are required.
- Inspected `pyproject.toml`, CLI options, models, loaders, converters, search,
  partitioning/aggregation, renderers, datasets, and relevant tests. Existing
  issues on converter direction/strictness, reasoner support, and bounded search
  informed the limitations in the references; pending fixes were not assumed.
- Checked the current [skills CLI documentation](https://github.com/vercel-labs/skills),
  including source formats, `add --list`, project installation, agent selection,
  and standard `skills/` discovery. The documentation revision inspected was
  `7407f3893ad4dceab546ac002c3ef806e4000c73`.
- Checked Claude's [marketplace schema](https://code.claude.com/docs/en/plugin-marketplaces),
  [plugin reference](https://code.claude.com/docs/en/plugins-reference), and
  [skill namespacing](https://code.claude.com/docs/en/plugins). A repository-root
  plugin exposes the same `skills/boomer/` directory used by npx. The marketplace
  points to `./`; neither an npm package nor a second copy of the skill is needed.

## Environment and checks

Observed versions: Python 3.12.9, uv 0.6.4, Node.js 26.8.2, npm 11.19.1,
skills CLI 1.7.0, Claude Code 2.1.273. These are the tools used for validation,
not minimum versions or a proposed package release. `uv sync --frozen` installed
the local checkout into `.venv`; imported `boomer` resolves to this checkout.

| Check | Result |
| --- | --- |
| `npx --yes skills add . --list` | Exit 0; exactly one skill, `boomer`, discovered |
| `claude plugin validate .claude-plugin/plugin.json --json` | Valid; optional version warning described below |
| `claude plugin validate .claude-plugin/marketplace.json --json` | Valid; resolves the local plugin; same version warning |
| skill-creator `quick_validate.py skills/boomer` | Valid frontmatter and skill name |
| JSON/YAML and relative-link checks | Both manifests parse; source/name match; bundled links remain inside the skill and resolve; README links resolve |
| `uv run --frozen python skills/boomer/examples/solve_example.py` | All four Boolean assignments checked against the hand-derived consistency table; all solver comparisons pass |
| CLI solve of the YAML fixture with `--timeout 60 -O json -o ...` | Three distinct consistent assignments, no timeout or partitioning; parsed result matches expected assignment, confidence, posterior, and marginals |
| CLI YAML-to-JSON conversion | Reloaded KB equals the input KB |
| CLI solve of `boomer.datasets.animals` with `--timeout 60` | Completed; structured result parses and reports 34 distinct consistent assignments |
| README Python example and both modeling-reference snippets | Executed successfully |
| Copied skill in a temporary consumer directory | API example runs from a different working directory using only its bundled fixture and the installed runtime |
| `ruff check skills/boomer/examples` and `ruff format --check skills/boomer/examples` | Passed |
| `pytest tests/test_unique_solutions.py tests/test_cli.py tests/test_io.py tests/test_loaders.py -q` | 58 passed |
| `git diff --check` | Passed |

The synthetic example yields consistent weights 0.32, 0.12, and 0.08. The best
assignment accepts `A:device ≡ B:device` and rejects `A:device ≡ B:sensor`.
Its whole-solution posterior is `8/13 ≈ 0.615385`; its confidence is
`8/11 ≈ 0.727273`; the mapping marginals are `8/13` and `3/13`.

Caches, captured outputs, and copied validation bundles were kept under ignored
`tmp/`; the Python environment is the ignored worktree-local `.venv`. npm used
a worktree-local cache with `DISABLE_TELEMETRY=1`, and Claude validation used a
worktree-local `CLAUDE_CONFIG_DIR`. The skills CLI prints a generic
“installing non-interactively” banner when it detects an agent, even for
`--list`. Its inspected `--list` branch exits before installation; no project
agent directory or skill lockfile was created. No user-profile skill/plugin
installation or marketplace registration was performed.

## Limits

- Plugin `version` is intentionally omitted: no release number was assigned.
  Claude accepts this and emits “No version specified.” Therefore ordinary
  manifest validation succeeds; warning-free `--strict` validation is not
  claimed. The optional marketplace description is supplied.
- Claude validation checked manifests, not an interactive skill invocation.
  Its JSON report contained no content-validation entries; frontmatter and
  resource links were checked separately. The skill was exercised directly
  through its documented commands, not by launching a second agent.
- Remote default-branch discovery and end-to-end installation were not performed.
  README remote commands apply once the packaging is available on the default
  branch; local-path discovery is verified now.
- No PyPI release, global install, full ontology conversion, large/partitioned
  search, or general solver completeness was validated. The small example and
  selected regressions establish the documented workflow for this checkout.
  The full test suite and notebooks were not run for this documentation/skill
  change. Known solver/converter limitations are documented in the skill.
