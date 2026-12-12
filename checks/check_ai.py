import argparse
import json
import math
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ai import ai_available, check_preferences, check_recommendation, extract_preferences, get_model, read_json, recommend_plan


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



def run_smoke_checks():
    """Two genuine API calls: interpret a request, then select from two demo plans.

    The example places and distances in this small API test are fixtures,
    not claims about the public venue data or a real trip.
    """
    if not ai_available():
        return {"status": "not_run", "reason": "OPENROUTER_API_KEY is not configured."}

    sentence = "We want a pub within 2 km of the pre-party in Boston."
    expected = {
        "venue_type": "pub", "max_distance_km": 2,
        "unsupported_preferences": [], "needs_clarification": False,
    }
    extraction = extract_preferences(sentence)
    extraction_ok = extraction["ok"] and expected_matches(extraction["values"], expected)
    report = {
        "status": "completed", "model": get_model(),
        "checked_at_utc": datetime.now(timezone.utc).isoformat(),
        "key_stored": False,
        "description": "Live API test with fictional recommendation candidates, not a browser test.",
        "extraction": {
            "sentence": sentence,
            "expected": expected,
            "actual": extraction["values"],
            "passed": extraction_ok,
            "message": extraction["message"],
        },
        "recommendation": {"passed": False, "message": "Not requested because extraction did not pass."},
        "input_tokens": extraction["input_tokens"],
        "output_tokens": extraction["output_tokens"],
        "live_requests_attempted": 1,
    }
    if extraction_ok:
        candidates = [
            {"plan_id": 1, "venue_name": "Sample Pub A", "venue_type": "pub", "host_name": "Alex (demo)",
             "host_to_venue_km": 0.3, "mean_distance_to_host_km": 1.1},
            {"plan_id": 2, "venue_name": "Sample Pub B", "venue_type": "pub", "host_name": "Alex (demo)",
             "host_to_venue_km": 1.0, "mean_distance_to_host_km": 1.1},
        ]
        suggestion = recommend_plan("Choose the pub closest to the pre-party host.", candidates)
        report["live_requests_attempted"] = 2
        report["input_tokens"] += suggestion["input_tokens"]
        report["output_tokens"] += suggestion["output_tokens"]
        nearest_selected = bool(suggestion["ok"] and suggestion["values"]["plan_id"] == 1)
        report["recommendation"] = {
            "passed": nearest_selected,
            "actual": suggestion["values"],
            "message": (
                suggestion["message"] if nearest_selected
                else "The response did not select the closest sample venue, or it failed validation. " + suggestion["message"]
            ),
        }
    report["passed"] = bool(report["extraction"]["passed"] and report["recommendation"]["passed"])
    output = Path(__file__).with_name("ai_smoke_results.json")
    output.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return report


def main():
    parser = argparse.ArgumentParser()
    flags = parser.add_mutually_exclusive_group()
    flags.add_argument("--live", action="store_true", help="Run twelve live examples (multiple API calls).")
    flags.add_argument("--smoke", action="store_true", help="Make two live API requests and save a brief report.")
    arguments = parser.parse_args()
    if arguments.smoke:
        results = run_smoke_checks()
        if results["status"] != "completed":
            print("LIVE TEST NOT RUN: OPENROUTER_API_KEY is missing.")
            print("Set OPENROUTER_API_KEY in your local .env file or environment variables. Never share the key.")
            raise SystemExit(2)
        print("Live API smoke test:")
        print("  Extraction:", "PASS" if results["extraction"]["passed"] else "FAIL", results["extraction"]["message"] )
        print("  Recommendation:", "PASS" if results["recommendation"]["passed"] else "FAIL", results["recommendation"]["message"] )
        print("  Extracted values:", results["extraction"].get("actual"))
        print("  Suggested plan:", results["recommendation"].get("actual"))
        print("  Model:", results["model"] )
        print("  Tokens:", results["input_tokens"], "input /", results["output_tokens"], "output")
        print("  Saved report: checks/ai_smoke_results.json (no API key stored).")
        if not results["passed"]:
            raise SystemExit(1)
        return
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
