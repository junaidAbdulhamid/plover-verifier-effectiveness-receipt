"""Compare recorded fixture outcomes, without running the verifier."""
import json
import sys
from pathlib import Path

OUTCOMES = {"PASS", "FAIL"}


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def unique(pairs):
    result = {}
    for k, v in pairs:
        require(k not in result, "duplicate JSON key")
        result[k] = v
    return result


def id_ok(value):
    return isinstance(value, str) and bool(value.strip())


def outcome_map(value):
    require(isinstance(value, dict), "expected case map")
    for case, status in value.items():
        require(id_ok(case) and isinstance(status, str) and status in OUTCOMES,
                "invalid case ID or outcome")
    return value


def receipt(data):
    require(isinstance(data, dict) and data.keys() == {"expected", "observed"},
            "expected exactly expected and observed objects")
    exp, obs = data["expected"], data["observed"]
    require(isinstance(exp, dict) and bool(exp) and isinstance(obs, dict),
            "expected nonempty contract and observed rule map")
    for rules in (exp, obs):
        for rule, cases in rules.items():
            require(id_ok(rule), "invalid rule ID")
            outcome_map(cases)
    reports = {}
    for rule in sorted(exp.keys() | obs.keys()):
        expected = exp.get(rule, {})
        observed = obs.get(rule, {})
        shared = expected.keys() & observed.keys()
        missing = sorted(expected.keys() - observed.keys())
        unexpected = sorted(observed.keys() - expected.keys())
        mismatches = {case: {"expected": expected[case], "observed": observed[case]}
                      for case in sorted(shared) if expected[case] != observed[case]}
        balanced = set(expected.values()) == OUTCOMES
        complete = balanced and not missing and not unexpected
        observed_shared = {observed[case] for case in shared}
        signal = ("ALWAYS_GREEN_IN_FIXTURES" if complete and observed_shared == {"PASS"}
                  else "ALWAYS_RED_IN_FIXTURES" if complete and observed_shared == {"FAIL"}
                  else None)
        reports[rule] = {"status": "READY" if complete and not mismatches else "HOLD",
                         "balanced_contract": balanced, "missing": missing,
                         "unexpected": unexpected, "mismatches": mismatches,
                         "signal": signal}
    return {"status": "READY" if all(r["status"] == "READY" for r in reports.values())
            else "HOLD", "rules": reports}


def main(args):
    if len(args) != 1:
        print("usage: python main.py receipt.json", file=sys.stderr)
        return 2
    try:
        data = json.loads(Path(args[0]).read_text(encoding="utf-8"), object_pairs_hook=unique)
        result = receipt(data)
    except (OSError, ValueError, RecursionError) as exc:
        print("invalid input:", exc, file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result["status"] == "READY" else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
