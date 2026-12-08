import argparse
import json
import math
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ai import ai_available, check_preferences, check_recommendation, extract_preferences, get_model, read_json


def run_offline_checks():
    valid = {
        "venue_type": "bar",
        "max_distance_km": 2,
        "unsupported_preferences": [],
        "needs_clarification": False,
    }
    cases = [
        ("Valid supported filters", valid, True),
        ("Missing required fields", {"venue_type": "bar"}, False),
        ("JSON array instead of object", ["bar", 2], False),
    ]
    for value in ["2", True, -1, 0, 31, float("nan"), float("inf"), 10**400]:
        changed = dict(valid)
        changed["max_distance_km"] = value
        cases.append(("Reject invalid distance " + str(value)[:15], changed, False))
    changed = dict(valid)
    changed["venue_type"] = "bar' OR '1'='1"
    cases.append(("Reject SQL text as a category", changed, False))
    changed = dict(valid)
    changed["county"] = "Boston"
    cases.append(("Reject unexpected key", changed, False))
    changed = dict(valid)
    changed["unsupported_preferences"] = ["guaranteed_open"]
    cases.append(("Reject invented preference label", changed, False))
    changed = dict(valid)
    changed["needs_clarification"] = "false"
    cases.append(("Reject string clarification flag", changed, False))
    changed = dict(valid)
    changed["max_distance_km"] = None
    cases.append(("Allow unspecified distance", changed, True))
    rows = []
    for name, values, should_pass in cases:
        accepted = not check_preferences(values)
        rows.append({"check": name, "passed": accepted == should_pass})
    parsed = read_json('```json\n{"venue_type":"bar","max_distance_km":2,"unsupported_preferences":[],"needs_clarification":false}\n```')
    rows.append({"check": "Read fenced JSON", "passed": parsed == valid})
    malformed_refused = False
    try:
        read_json("This is not JSON")
    except json.JSONDecodeError:
        malformed_refused = True
    rows.append({"check": "Reject prose instead of JSON", "passed": malformed_refused})
    candidates = [
        {"plan_id": 1, "host_to_venue_km": 1.0, "mean_distance_to_host_km": 2.0},
        {"plan_id": 2, "host_to_venue_km": 3.0, "mean_distance_to_host_km": 2.0},
    ]
    recommendations = [
        ("Accept existing plan with correct distance reason", {"plan_id": 1, "reason": "closest_to_host"}, True),
        ("Reject invented plan ID", {"plan_id": 999, "reason": "balanced_option"}, False),
        ("Reject Boolean plan ID", {"plan_id": True, "reason": "balanced_option"}, False),
        ("Reject false distance claim", {"plan_id": 2, "reason": "closest_to_host"}, False),
        ("Reject false group-distance claim", {"plan_id": 2, "reason": "shortest_group_trip"}, False),
        ("Reject invented recommendation reason", {"plan_id": 1, "reason": "free_tickets"}, False),
    ]
    for name, values, should_pass in recommendations:
        accepted = not check_recommendation(values, candidates)
        rows.append({"check": name, "passed": accepted == should_pass})
    return rows


def expected_matches(values, expected):
    if values is None or check_preferences(values):
        return False
    for key in ["venue_type", "needs_clarification"]:
        if values[key] != expected[key]:
            return False
    if sorted(values["unsupported_preferences"]) != sorted(expected["unsupported_preferences"]):
        return False
    actual_distance = values["max_distance_km"]
    expected_distance = expected["max_distance_km"]
    if expected_distance is None:
        return actual_distance is None
    if actual_distance is None:
        return False
    return math.isclose(actual_distance, expected_distance, abs_tol=0.01)


def run_live_checks():
    if not ai_available():
        return {"status": "not_run", "reason": "OPENROUTER_API_KEY is not configured."}
    cases_file = Path(__file__).with_name("ai_cases.json")
    cases = json.loads(cases_file.read_text(encoding="utf-8"))
    rows = []
    input_tokens = 0
    output_tokens = 0
    for case in cases:
        result = extract_preferences(case["sentence"])
        input_tokens += result["input_tokens"]
        output_tokens += result["output_tokens"]
        passed = result["ok"] and expected_matches(result["values"], case["expected"])
        rows.append({
            "kind": case["kind"],
            "sentence": case["sentence"],
            "expected": case["expected"],
            "actual": result["values"],
            "passed": passed,
            "message": result["message"],
        })
    correct = 0
    for row in rows:
        if row["passed"]:
            correct += 1
    return {
        "status": "completed",
        "model": get_model(),
        "checked_at_utc": datetime.now(timezone.utc).isoformat(),
        "correct": correct,
        "total": len(rows),
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "cases": rows,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true")
    arguments = parser.parse_args()
    if arguments.live:
        results = run_live_checks()
        if results["status"] == "completed":
            output = Path(__file__).with_name("ai_results.json")
            output.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
            print(f"Live AI cases: {results['correct']}/{results['total']} matched the expected answer.")
            print("Saved actual results in checks/ai_results.json.")
        else:
            print("Live AI evaluation not run: configure OPENROUTER_API_KEY locally first.")
        return
    rows = run_offline_checks()
    passed = 0
    for row in rows:
        if row["passed"]:
            passed += 1
        else:
            print("FAILED:", row["check"])
    print(f"Offline AI validation checks: {passed}/{len(rows)} passed.")
    print("Live model responses are a separate check: run with --live after configuring the class key.")
    assert passed == len(rows)


if __name__ == "__main__":
    main()
