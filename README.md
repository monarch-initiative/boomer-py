# BOOMER-PY

BOOMER-PY (Bayesian OWL Ontology MErgER in Python) is a probabilistic reasoning system for knowledge representation and ontological reasoning with uncertainty.

## Overview

BOOMER-PY enables reasoning over probabilistic facts and taxonomic relationships, finding the most likely consistent interpretation of potentially conflicting assertions. It uses a combination of graph-based reasoning and Bayesian probabilistic inference.

Key features:
- Represent probabilistic ontological statements
- Reason over class subsumption hierarchies
- Evaluate class equivalence relationships
- Detect and resolve logical inconsistencies
- Calculate posterior probabilities for each assertion

## Core Concepts

- **Knowledge Base (KB)**: Collection of facts and probabilistic facts (PFacts)
- **Facts**: Logical assertions about entity relationships
  - SubClassOf: A is a subclass of B
  - ProperSubClassOf: A is a proper subclass of B (A � B)
  - EquivalentTo: A is equivalent to B
  - NotInSubsumptionWith: A is not in a subsumption relationship with B
  - MemberOfDisjointGroup: A belongs to disjoint group G
- **Probabilistic Facts**: Facts with assigned probabilities
- **Reasoning**: Logical deduction over facts to find satisfiable solutions
- **Search**: Exploration of possible combinations of assertions

## Use Cases

BOOMER-PY is designed for:
- Merging ontologies with uncertain mapping relationships
- Reasoning with probabilistic taxonomies
- Resolving conflicts in knowledge bases
- Scientific knowledge representation with uncertainty

## Example

```python
from boomer.model import KB, PFact, EquivalentTo, ProperSubClassOf, SearchConfig
from boomer.search import solve
from boomer.renderers.markdown_renderer import MarkdownRenderer

# Synthetic example: the two equivalences cannot both hold.
kb = KB(
    facts=[ProperSubClassOf(sub="B:sensor", sup="B:device")],
    pfacts=[
        PFact(fact=EquivalentTo(sub="A:device", equivalent="B:device"), prob=0.8),
        PFact(fact=EquivalentTo(sub="A:device", equivalent="B:sensor"), prob=0.6),
    ]
)

# Bound the search; inspect limits and completion before interpreting scores.
solution = solve(kb, config=SearchConfig(timeout_seconds=60))

# Display results
renderer = MarkdownRenderer()
print(renderer.render(solution, kb))
```

## Install the BOOMER Python runtime

Requires Python 3.10+ and [uv](https://docs.astral.sh/uv/). This installs the
`boomer` Python package and dependencies into the checkout's local environment.

```bash
# Clone the repository
git clone https://github.com/monarch-initiative/boomer-py.git
cd boomer-py

uv sync --frozen
uv run --frozen python -m boomer.cli solve --help
uv run --frozen python -m boomer.cli solve boomer.datasets.animals \
  --timeout 60 -O json -o animals-solution.json
```

The console commands `boomer-cli` and `pyboomer` also invoke the CLI. Record
`git rev-parse HEAD` for reproducibility; examples here are validated against
this checkout, not an assumed PyPI release.

## Install the agent skill

The portable [boomer skill](skills/boomer/SKILL.md) helps agents prepare KBs,
run bounded analyses, compare competing mappings, and explain the evidence and
solver limits. It includes a synthetic example and CLI/API references usable
outside this repository. **Installing the skill does not install BOOMER's Python
runtime or dependencies.** Use the runtime setup above separately.

### npx skills

With Node.js/npm available, discover the repository's skills without installing:

```bash
npx skills add monarch-initiative/boomer-py --list
```

Then run one of these from the project where the agent will use the skill:

```bash
# Install for Claude Code in the current project
npx skills add monarch-initiative/boomer-py --skill boomer --agent claude-code

# Or install for another supported agent, for example Codex
npx skills add monarch-initiative/boomer-py --skill boomer --agent codex
```

The [skills CLI documentation](https://github.com/vercel-labs/skills#options)
defines `add ... --list` as source discovery without installation; `skills list`
lists already installed skills. Project scope is the default; `--global` opts
into a user-wide installation. The standard `skills/boomer/SKILL.md` layout is
discoverable without an npm package or a separate npx manifest.

Before these changes are available on the remote default branch, use the local
checkout. From its root, this checks discovery without installing anything:

```bash
npx skills add . --list
```

For installation from an unpublished checkout, replace the GitHub source in
the install command with that checkout's absolute path. Run it from the target
project, so the installation goes to that project.

### Claude Code marketplace

Alternatively, use the bundled Claude plugin. Once this packaging is available
on the remote default branch, run these in Claude Code:

```text
/plugin marketplace add monarch-initiative/boomer-py
/plugin install boomer@boomer-py
```

Choose the intended scope in Claude's install dialog. For an explicit project
installation after adding the marketplace, use the terminal command:

```bash
claude plugin install boomer@boomer-py --scope project
```

For an unpublished checkout, use `/plugin marketplace add /absolute/path/to/boomer-py`
instead of the GitHub source. After installation, invoke `/boomer:boomer` or ask
Claude to apply BOOMER to a mapping analysis. The plugin packages the same skill
as npx; choose one installation route for a given agent to avoid duplicates.
See Claude's [marketplace guide](https://code.claude.com/docs/en/plugin-marketplaces)
and [plugin reference](https://code.claude.com/docs/en/plugins-reference).

Maintainer checks that do not register or install a marketplace:

```bash
claude plugin validate .claude-plugin/plugin.json
claude plugin validate .claude-plugin/marketplace.json
uv run --frozen python skills/boomer/examples/solve_example.py
```

See [validation results and limits](docs/skill-validation.md) for the tested
tool versions, source review, discovery check, and example results.

## Development

BOOMER-PY uses:
- NetworkX for graph-based reasoning
- Pydantic for data modeling
- Pytest for testing

To run tests:
```bash
make test
```
