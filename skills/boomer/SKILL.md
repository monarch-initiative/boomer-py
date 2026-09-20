---
name: boomer
description: >-
  Apply BOOMER-PY to uncertain ontology mappings and probabilistic taxonomies.
  Use when building a BOOMER knowledge base, investigating conflicting or
  low-confidence mappings, comparing consistent assignments, or explaining
  solver results for curation. Requires a separately installed boomer Python
  package; source lookup alone does not require a solver run.
---

# Analyze uncertain mappings with BOOMER-PY

BOOMER searches for consistent assignments under supplied facts and priors.
Its output is evidence about that model, not proof that two real-world concepts
are equivalent. Adapt the workflow to the user's repository, data, and question.
The skill is portable: its bundled examples and references do not require a
BOOMER checkout or any particular downstream schema.

## Establish the question and evidence

1. Read the target repository's instructions and locate existing inputs,
   results, adapters, and run records before generating anything. Determine
   whether the question needs interacting hypotheses solved or just a source
   comparison. Reuse current evidence where it answers the question.
2. Establish the identity and scope of the entities: canonical IDs, source
   labels, definitions, relevant hierarchy, and mapping predicates with their
   direction and qualifiers. Similar labels and bare cross-references do not
   establish equivalence. Missing hierarchy paths do not establish contradiction.
   Do not use a label derived from the mapping as independent support for it.
3. Record source versions or commits, retrieval locations, and input hashes.
   Keep saved inputs separate from newer source snapshots. A result is current
   only relative to its input, solver revision, and configuration; retain old
   results when changing any of those. Compute batch counts from actual records.

## Build and run a bounded model

Read [modeling and input formats](references/modeling.md) when constructing or
converting a KB. Separate hard constraints (`facts`) from uncertain assertions
(`pfacts`); justify the priors and constraint policy. Audit duplicate claims
before treating them as independent evidence. Check that the hard facts alone
are satisfiable before explaining a mapping rejection.

In particular, ordinary subclassing permits equivalence, proper subclassing
excludes it, and `MemberOfDisjointGroup` prevents equivalence between distinct
members rather than asserting OWL class disjointness. A namespace is not by
itself evidence for either policy. Review converted facts before solving.

Read [execution and interpretation](references/running.md) for verified CLI/API
commands, result fields, and current limitations. Check the installed CLI's
`--help` and the loaded package location before assuming a feature exists.
Installing this skill does **not** install BOOMER or its dependencies.

- Always supply a finite timeout: CLI `--timeout 60`, or API
  `SearchConfig(timeout_seconds=60)`. The limit is checked inside search and can
  apply separately to partitions; use an outer process deadline when an overall
  wall-clock bound is needed.
- Start with a small, relevant case and save structured results to a file with
  `-o`. Retain the command, configuration, stdout/stderr, and completion status.
  Timeouts and caps make scores provisional. `timed_out: false` alone does not
  establish exhaustive search or an optimal assignment.
- Do not lower clique limits or remove constraints merely to get a decisive
  answer. Pruning can discard interacting hypotheses. Document any scoped
  extraction, dropped assertions, or constraint relaxation and compare against
  the original input. Pair-specific curation exceptions need independent source
  support; a better solver score is not that support.

The [competing mappings fixture](examples/competing-mappings.yaml) and
[API example](examples/solve_example.py) provide a small runnable starting point.
They use synthetic vocabulary IDs and illustrative priors, not domain defaults.
The API example checks all four assignments against a hand-derived truth table.

## Explain the result

Introduce the entities in a compact table of ID, canonical label, source, and
relevant scope before discussing individual mappings. Use readable labels in
the explanation, retaining IDs for lookup. Mark missing source context as not
retrieved rather than absent.

Keep these quantities separate:

| Quantity | Meaning for an unpartitioned search with positive consistent mass |
| --- | --- |
| Input prior | Supplied `PFact.prob`, before consistency conditioning |
| Assignment | `truth_value` in the selected solution; not a marginal |
| Mapping marginal | `solved_pfacts[].posterior_prob`, mass where the assertion is true divided by consistent mass found |
| Whole-solution posterior | `posterior_prob`, the selected assignment's share of consistent mass found |
| Confidence | `w(best) / (w(best) + w(next))`, comparing the best two distinct assignments found |

A confidence of 0.5 indicates a tie between the best two positive-weight
assignments found; neither need have whole-solution posterior 0.5. Confidence
1.0 does not prove uniqueness or validity. Inspect satisfiable counts, search
limits, and, for partitioned results, individual `sub_solutions`; aggregate
confidence has different semantics described in the execution reference.

For an ambiguous case, show the choices that differ between at least two
distinct assignments when available. The standard `Solution` does not retain
a ranked list of alternatives. For a small case, enumerate complete Boolean
assignments as in the API example; for a larger case, report unavailable
alternatives rather than inventing them. Duplicate search paths are not
different assignments.

Present source evidence, solver findings, and curation judgment separately.
Explain what constraints force the tradeoff, what independent evidence supports
a correction, and what remains unresolved. Include input/solver provenance,
limits, and validation with the report. Regenerate only the requested scope;
keep proposed source corrections separate from applied changes. Follow the
target repository's editing and publication instructions and the user's
authorization for any upstream action.
