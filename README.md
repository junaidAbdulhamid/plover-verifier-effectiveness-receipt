# Verifier Effectiveness Receipt

An independent synthetic portfolio prototype inspired by [Plover Labs](https://www.ycombinator.com/companies/plover-labs), which describes deterministic merge verifiers for conventions in agent-written code. This is a companion check for those verifiers, not a product integration or a claim about Plover's verifier coverage.

A verifier can look fine when it has only seen acceptable inputs. Give each business-format rule a recorded, reviewed set of acceptable and unacceptable cases. Compare the actual results with the contract before trusting the fixture run.

## Run

Requires Python 3.9+ and no external dependencies.

```sh
python main.py demo.json
python -m unittest -v
```

The demo asks for a hold (exit 1): invoice currency is ready, shipping date format accepted both examples, price precision rejected both, quantity was checked against an obsolete fixture instead of the current one, and the warehouse-label run was empty.

Input has exactly two top-level maps: `expected` (nonempty contract) and `observed` (recorded outcomes). Each maps rule IDs to maps of case IDs to case-sensitive `PASS` or `FAIL`. A rule is ready only if it has both expected outcomes, the same case IDs in both maps, and no outcome mismatch. Always-green/red messages apply only to complete balanced fixture sets, not the verifier's behavior in general. Missing, unexpected, and mismatched cases are listed separately. Empty or unbalanced per-rule evidence is a hold. Exit 0 means all rules ready, 1 means hold, and 2 means malformed input or usage.

This tool reads local JSON only. It does not run verifiers, generate attacks, verify log authenticity, discover missing policy requirements, or approve code changes. It assumes the expected case IDs and labels were reviewed and identify the intended fixture revisions.
