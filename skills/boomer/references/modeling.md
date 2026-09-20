# Modeling and input formats

These details were checked against boomer-py commit
`ccaa0d680933f6b1d3883f51a489ca33b804551c`. Check the installed
revision before relying on converter behavior; several fixes are pending.

## Explicit KBs

Prefer JSON/YAML or the Python API when the modeling policy must be explicit.
The [example KB](../examples/competing-mappings.yaml) shows the serialized schema:
each assertion has a `fact_type` discriminator; a probabilistic assertion wraps
it as `fact: {...}, prob: ...`. Use keyword arguments in Python:

```python
from boomer.model import KB, PFact, SubClassOf, EquivalentTo

kb = KB(
    facts=[SubClassOf(sub="B:sensor", sup="B:device")],
    pfacts=[PFact(fact=EquivalentTo(sub="A:device", equivalent="B:device"), prob=0.8)],
)
```

Identifiers are strings. `Fact` is a discriminated union, not a constructor.
Common supported assertions are:

| Type | Fields besides `fact_type` | Meaning |
| --- | --- | --- |
| `SubClassOf` | `sub`, `sup` | Subsumption allowing equivalence |
| `ProperSubClassOf` | `sub`, `sup` | Strict subsumption excluding equivalence |
| `EquivalentTo` | `sub`, `equivalent` | Equivalent classes |
| `DisjointWith` | `sub`, `sibling` | Class disjointness |
| `NotInSubsumptionWith` | `sub`, `sibling` | Neither class subsumes the other; not class disjointness |
| `MemberOfDisjointGroup` | `sub`, `group` | Distinct members of the same group cannot be equivalent |

Use a local group only if the source policy warrants distinct concepts. Such a
group allows a subclass relationship between its members. A strict edge and a
group restriction are separate constraints; removing one may still leave the
other preventing a merge. Pair-specific exceptions should not accidentally
permit unrelated equivalences.

Priors weight Boolean choices independently before conditioning on consistency:
a true choice contributes `p`, a false choice `1-p`. They are not calibrated
simply because they came from a matching score. Document their origin and any
conversion. Validate finite values in `[0, 1]` yourself (`PFact.prob` is a plain
float field). Endpoint priors can leave zero consistent probability mass; do
not interpret a normalized result in that case. Put certain constraints in
`facts` when that is the intended modeling policy.

Audit repeated and symmetric duplicate claims with their provenance before
building the KB. The current solver treats separate pfact entries as separate
inputs; deduplicating search paths does not deduplicate input evidence. Merging
KB files concatenates their facts/pfacts and is not an evidence-reconciliation
step. Missing mappings are not automatically negative evidence.

Check hard constraints separately with the configured reasoner, for example:

```python
from boomer.model import SearchConfig
from boomer.reasoners import get_reasoner

config = SearchConfig(timeout_seconds=60)
reasoner = get_reasoner(config.reasoner_class)
assert reasoner.reason(KB(facts=kb.facts), []).satisfiable
```

The timeout belongs to search, not this direct reasoner call. Use a small scoped
KB or an outer process deadline. BOOMER's graph reasoner is not a general OWL
reasoner; verify support for the constructs used. At the inspected revision,
`OneOf` is not in the `Fact` union, and the `KB.hyperparams` scoring work is
unfinished. Do not promise inference from arbitrary OWL axioms or hyperparameters.

## Probability tables

The ptable loader takes six **tab-separated** columns in this order:

1. Subject ID
2. Object ID
3. Prior for subject **ProperSubClassOf** object
4. Prior for object **ProperSubClassOf** subject
5. Prior for subject **EquivalentTo** object
6. Prior for subject **NotInSubsumptionWith** object

Use a header beginning with `subject`; the loader skips that first data line
and skips blank/comment lines. An arbitrary header is not reliably detected.
The first three relationship priors always produce pfacts; the last produces
one only when it is at least 0.5 (the loader default). Each colon-prefixed ID
also receives a hard `MemberOfDisjointGroup` membership based on its prefix.
These are substantive modeling choices. Choose explicit YAML/JSON when you
need ordinary subclassing, other thresholds, or different group policy.

The columns become Boolean pfacts, not a categorical distribution normalized
by the loader. BOOMER's solved TSV is a different format (assertion arguments,
truth value, prior and posterior); do not feed it back as a ptable.

## Other loaders and conversion caveats

CLI inputs support `ptable`, `json`, `yaml`, `py`, `obo`, `owl`, and `sssom`.
`.sssom.tsv` is recognized as SSSOM; a generic `.tsv` is detected as ptable,
so use `-f sssom` when needed. Python inputs are importable module names such
as `boomer.datasets.animals::kb`, not arbitrary script file paths; importing
a Python KB executes that module.

Inspect converted JSON/YAML before solving. At the inspected revision:

- The OBO/OWL converter turns ordinary `is_a` / named-class `SubClassOf`
  relationships into **ProperSubClassOf**, strengthening the source assertion.
- SSSOM `broadMatch`/`narrowMatch` direction is inverted in the converter and
  renderer. Verify direction from the subject's perspective against the source
  predicate; use explicit KB assertions for these cases until the installed
  implementation is corrected. An import/export round trip is insufficient
  because both directions can share the same error.
- Conversion uses default mapping priors and may add group restrictions; review
  those policies and the supported subset instead of assuming a lossless import.

See upstream tracking for [subclass conversion](https://github.com/monarch-initiative/boomer-py/issues/21),
[SSSOM direction](https://github.com/monarch-initiative/boomer-py/issues/17),
and [reasoner coverage](https://github.com/monarch-initiative/boomer-py/issues/20).
Re-check their status and the actual installed code when using another revision.
