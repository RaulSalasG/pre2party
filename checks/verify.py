from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import sys

import duckdb

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from db.build import DATA_DIR, load_database
from db.download_venues import clean_snapshot
from map_view import safe_link, venue_popup
from planner import cast_vote, defaults_for, independent_vote_check, make_plans, members_of, messages_of, rank_hosts, send_message

PLAN_QUERY = """
    SELECT p.plan_id, p.group_id, p.host_id, p.venue_id, p.title,
           p.host_distance_km, p.venue_distance_km,
           v.name AS venue_name, v.category, u.name AS host_name,
           (SELECT count(*) FROM votes AS vote
            WHERE vote.group_id = p.group_id AND vote.plan_id = p.plan_id) AS votes
    FROM plans AS p
    JOIN venues AS v ON p.venue_id = v.venue_id
    JOIN users AS u ON p.host_id = u.user_id
    WHERE p.group_id = ?
    ORDER BY p.plan_id
"""


def spherical_cosine_distance(a, b):
    if a["latitude"] == b["latitude"] and a["longitude"] == b["longitude"]:
        return 0.0
    latitude_a = math.radians(a["latitude"])
    latitude_b = math.radians(b["latitude"])
    longitude_gap = math.radians(a["longitude"] - b["longitude"])
    cosine = math.sin(latitude_a) * math.sin(latitude_b)
    cosine += math.cos(latitude_a) * math.cos(latitude_b) * math.cos(longitude_gap)
    return 6371.0088 * math.acos(max(-1.0, min(1.0, cosine)))


def record(results, name, condition, details):
    if not condition:
        raise AssertionError(name + ": " + str(details))
    results.append({"check": name, "passed": True, "details": details})
    print("PASS:", name, "—", details)


def verify():
    results = []
    metadata = json.loads((DATA_DIR / "venues_metadata.json").read_text(encoding="utf-8"))
    raw_bytes = (DATA_DIR / "venues_raw.json").read_bytes()
    raw = json.loads(raw_bytes)
    record(results, "Source provenance", hashlib.sha256(raw_bytes).hexdigest() == metadata["raw_sha256"],
           {"raw_records": len(raw["elements"]), "downloaded_at_utc": metadata["downloaded_at_utc"]})
    cleaned, repeated_metadata = clean_snapshot(
        raw_bytes, metadata["source_url"], metadata["downloaded_at_utc"], metadata["query"]
    )
    record(results, "Reproducible cleaning", repeated_metadata == metadata,
           {"kept": len(cleaned), "skipped": metadata["skipped_rows"]})
    with duckdb.connect(":memory:") as connection:
        load_database(connection)
        venue_count = connection.execute("SELECT count(*) FROM venues").fetchone()[0]
        constraints = connection.execute("""
            SELECT table_name, constraint_type FROM duckdb_constraints()
            WHERE constraint_type IN ('PRIMARY KEY', 'FOREIGN KEY')
            ORDER BY table_name, constraint_type
        """).fetchall()
        primary_keys = 0
        foreign_keys = 0
        for table, kind in constraints:
            if kind == "PRIMARY KEY":
                primary_keys += 1
            else:
                foreign_keys += 1
        record(results, "Seven table keys and genuine venues",
               primary_keys == 7 and foreign_keys == 8 and venue_count == metadata["cleaned_venues"],
               {"primary_keys": primary_keys, "foreign_keys": foreign_keys, "venues": venue_count})

        members_before = connection.execute("SELECT count(*) FROM group_members").fetchone()[0]
        users_before = connection.execute("SELECT count(*) FROM users").fetchone()[0]
        members_after = connection.execute("""
            SELECT count(*) FROM group_members AS m JOIN users AS u ON m.user_id = u.user_id
        """).fetchone()[0]
        record(results, "Membership join row count", members_before == members_after,
               {"members_before": members_before, "users_before": users_before, "after": members_after})

        settings = defaults_for(connection, 1)
        built = make_plans(connection, 1, settings)
        record(results, "Default plans", built["ok"] and built["plan_count"] == 3,
               {"plans": built.get("plan_count"), "matching_venues": built.get("matching_venues")})
        members = members_of(connection, 1).to_dicts()
        expected_host = None
        expected_mean = None
        for member in members:
            if member["user_id"] in settings["hosts"]:
                total = 0.0
                for other in members:
                    total += spherical_cosine_distance(member, other)
                mean = total / len(members)
                if expected_mean is None or mean < expected_mean:
                    expected_host = member["user_id"]
                    expected_mean = mean
        rankings = rank_hosts(connection, 1, settings["attendees"], settings["hosts"])
        record(results, "Independent host-distance calculation",
               rankings[0]["host_id"] == expected_host and abs(rankings[0]["mean_distance_km"] - expected_mean) < 0.00001,
               {"host": rankings[0]["host_name"], "haversine_km": rankings[0]["mean_distance_km"],
                "independent_cosine_km": expected_mean})

        invalid_cases = [
            {"attendees": [], "hosts": [1], "category": "any", "radius": 5},
            {"attendees": [1], "hosts": [], "category": "any", "radius": 5},
            {"attendees": [1], "hosts": [2], "category": "any", "radius": 5},
            {"attendees": [1, 5], "hosts": [1], "category": "any", "radius": 5},
            {"attendees": [1], "hosts": [5], "category": "any", "radius": 5},
            {"attendees": [1], "hosts": [1], "category": "bar' OR '1'='1", "radius": 5},
            {"attendees": [1], "hosts": [1], "category": "any", "radius": float("nan")},
        ]
        for case in invalid_cases:
            reply = make_plans(connection, 1, case)
            assert reply["ok"] is False
        parameter_count = connection.execute("SELECT count(*) FROM venues WHERE category = ?", ["bar' OR '1'='1"]).fetchone()[0]
        record(results, "Input validation and parameter safety", parameter_count == 0,
               {"invalid_cases_rejected": len(invalid_cases), "injection_matching_rows": parameter_count})

        plans = connection.sql(PLAN_QUERY, params=[1]).pl()
        first_id = plans["plan_id"][0]
        second_id = plans["plan_id"][1]
        cast_vote(connection, 1, 1, first_id)
        cast_vote(connection, 1, 1, second_id)
        cast_vote(connection, 1, 2, second_id)
        vote_rows = connection.execute("SELECT user_id, plan_id FROM votes WHERE group_id = ? ORDER BY user_id", [1]).fetchall()
        record(results, "One changeable vote per member", vote_rows == [(1, second_id), (2, second_id)], vote_rows)
        make_plans(connection, 2, defaults_for(connection, 2))
        other_plan = connection.execute("SELECT min(plan_id) FROM plans WHERE group_id = ?", [2]).fetchone()[0]
        cast_vote(connection, 1, 5, first_id)
        cast_vote(connection, 1, 1, other_plan)
        after_invalid_vote = connection.execute("SELECT count(*) FROM votes WHERE group_id = ?", [1]).fetchone()[0]
        record(results, "Cross-group votes refused", after_invalid_vote == 2, {"valid_votes_retained": after_invalid_vote})

        plans = connection.sql(PLAN_QUERY, params=[1]).pl()
        independent = independent_vote_check(connection, 1, plans)
        all_agree = True
        python_total = 0
        for row in independent:
            all_agree = all_agree and row["Agree"]
            python_total += row["Python count"]
        record(results, "Independent Python versus SQL vote count", all_agree and python_total == 2, independent)

        plans_before = connection.execute("SELECT count(*) FROM plans").fetchone()[0]
        after_venue = connection.execute("SELECT count(*) FROM plans AS p JOIN venues AS v ON p.venue_id = v.venue_id").fetchone()[0]
        after_host = connection.execute("""
            SELECT count(*) FROM plans AS p
            JOIN venues AS v ON p.venue_id = v.venue_id
            JOIN users AS u ON p.host_id = u.user_id
        """).fetchone()[0]
        record(results, "Plan join row counts", plans_before == after_venue == after_host,
               {"plans_before": plans_before, "venues_before": venue_count,
                "after_venue_join": after_venue, "users_before": users_before, "after_host_join": after_host})
        replan = make_plans(connection, 1, settings)
        remaining_votes = connection.execute("SELECT count(*) FROM votes WHERE group_id = ?", [1]).fetchone()[0]
        record(results, "Replanning clears old votes", replan["ok"] and remaining_votes == 0,
               {"new_plans": replan.get("plan_count"), "remaining_old_votes": remaining_votes})

        empty_settings = None
        for member in members:
            for category in ["nightclub", "pub", "bar"]:
                near = 0
                matching = connection.sql("SELECT latitude, longitude FROM venues WHERE category = ?", params=[category]).pl().to_dicts()
                for venue in matching:
                    if spherical_cosine_distance(member, venue) <= 0.1:
                        near += 1
                if near == 0 and empty_settings is None:
                    empty_settings = {"attendees": settings["attendees"], "hosts": [member["user_id"]], "category": category, "radius": 0.1}
        assert empty_settings is not None
        first_id = connection.execute("SELECT min(plan_id) FROM plans WHERE group_id = ?", [1]).fetchone()[0]
        cast_vote(connection, 1, 1, first_id)
        empty = make_plans(connection, 1, empty_settings)
        left = connection.execute("SELECT (SELECT count(*) FROM plans WHERE group_id = ?), (SELECT count(*) FROM votes WHERE group_id = ?)", [1, 1]).fetchone()
        record(results, "Empty search clears stale options safely", empty["ok"] and left == (0, 0),
               {"category": empty_settings["category"], "radius_km": 0.1, "plans": left[0], "votes": left[1]})

        website_bad = safe_link("javascript:alert(1)")
        safe_website = safe_link("https://example.org/tickets")
        popup = venue_popup({"name": "<script>alert(1)</script>", "category": "bar", "website": "javascript:alert(1)",
                             "address": "<img src=x>", "osm_url": "https://www.openstreetmap.org/node/1"})
        record(results, "Map HTML escaping and safe links",
               website_bad == "" and safe_website == "https://example.org/tickets" and "<script>" not in popup and "<img" not in popup,
               "Source labels escaped; javascript links omitted; valid HTTPS links retained.")
        music_count = connection.execute("SELECT count(*) FROM venues WHERE music IS NOT NULL").fetchone()[0]
        price_columns = connection.execute("SELECT count(*) FROM information_schema.columns WHERE table_name = 'venues' AND column_name IN ('price', 'ticket_price', 'price_usd')").fetchone()[0]
        record(results, "No invented venue prices or music", music_count == metadata["fields_available"]["music"] and price_columns == 0,
               {"music_values_from_source": music_count, "invented_price_columns": price_columns})

        initial_messages = connection.execute("SELECT count(*) FROM messages").fetchone()[0]
        empty_chat = messages_of(connection, 1)
        sent = send_message(connection, 1, 1, "  Meet at eight?  ")
        chat = messages_of(connection, 1).to_dicts()
        stamp = datetime.fromisoformat(chat[0]["created_at"])
        record(results, "Empty chat and attributed UTC message",
               initial_messages == 0 and empty_chat.height == 0
               and sent == "Message sent in this session." and len(chat) == 1
               and chat[0]["name"] == "Alex" and chat[0]["body"] == "Meet at eight?"
               and stamp.utcoffset().total_seconds() == 0,
               {"initial_messages": initial_messages, "author": chat[0]["name"],
                "message_saved": chat[0]["body"], "timestamp_has_utc_offset": True})

        invalid_messages = [
            [1, 1, ""],
            [1, 1, " \n\t "],
            [1, 1, None],
            [1, 1, "x" * 501],
            [1, 5, "Wrong group"],
            [99, 1, "Missing group"],
            [1, "1 OR 1 = 1", "Invalid author"],
        ]
        for group_id, author_id, body in invalid_messages:
            reply = send_message(connection, group_id, author_id, body)
            assert reply != "Message sent in this session."
        kept_messages = connection.execute("SELECT count(*) FROM messages").fetchone()[0]
        rejected_constraints = 0
        invalid_rows = [
            [1, 1, 1, "Duplicate ID", chat[0]["created_at"]],
            [2, 1, 5, "Cross-group author", chat[0]["created_at"]],
        ]
        for row in invalid_rows:
            try:
                connection.execute("INSERT INTO messages VALUES (?, ?, ?, ?, ?)", row)
            except duckdb.ConstraintException:
                rejected_constraints += 1
        boundary_reply = send_message(connection, 1, 2, "x" * 500)
        record(results, "Chat input and membership constraints",
               kept_messages == 1 and rejected_constraints == 2
               and boundary_reply == "Message sent in this session.",
               {"invalid_inputs_rejected": len(invalid_messages),
                "duplicate_id_and_cross_group_fk_rejected": rejected_constraints,
                "maximum_500_character_message_accepted": True})

        send_message(connection, 2, 5, "Weekend group message")
        literal_body = "Meet at Sam's? <script>alert(1)</script>'); DROP TABLE venues; --"
        send_message(connection, 1, 3, literal_body)
        group_one_chat = messages_of(connection, 1).to_dicts()
        group_two_chat = messages_of(connection, 2).to_dicts()
        isolated = len(group_one_chat) == 3 and len(group_two_chat) == 1
        for message in group_one_chat:
            isolated = isolated and message["group_id"] == 1
        for message in group_two_chat:
            isolated = isolated and message["group_id"] == 2
        venues_after_chat = connection.execute("SELECT count(*) FROM venues").fetchone()[0]
        record(results, "Chat group isolation and parameter safety",
               isolated and group_one_chat[-1]["body"] == literal_body and venues_after_chat == venue_count,
               {"group_one_messages": len(group_one_chat), "group_two_messages": len(group_two_chat),
                "sql_like_text_stored_literally": True, "venues_unchanged": venues_after_chat})

        for number in range(50):
            send_message(connection, 1, 1, "Verification message " + str(number + 1))
        chat_replan = make_plans(connection, 1, settings)
        messages_before = connection.execute("SELECT count(*) FROM messages WHERE group_id = ?", [1]).fetchone()[0]
        messages_after = connection.execute("""
            SELECT count(*) FROM messages AS m
            JOIN users AS u ON m.user_id = u.user_id
            WHERE m.group_id = ?
        """, [1]).fetchone()[0]
        all_message_ids = connection.execute(
            "SELECT message_id FROM messages WHERE group_id = ? ORDER BY message_id", [1]
        ).fetchall()
        expected_recent_ids = []
        for row in all_message_ids[-50:]:
            expected_recent_ids.append(row[0])
        recent = messages_of(connection, 1)
        record(results, "Chat join counts and latest 50 without deletion",
               chat_replan["ok"] and messages_before == messages_after == 53 and recent.height == 50
               and recent["message_id"].to_list() == expected_recent_ids
               and messages_of(connection, 2).height == 1,
               {"messages_before_join": messages_before, "users_before_join": users_before,
                "messages_after_join_before_limit": messages_after,
                "displayed_in_id_order": recent.height, "earlier_messages_retained": messages_before - recent.height,
                "messages_retained_after_replanning": messages_before})

    report = {
        "checked_at_utc": datetime.now(timezone.utc).isoformat(),
        "status": "passed",
        "checks_passed": len(results),
        "checks": results,
        "not_covered": ["This offline verification does not test live OpenRouter responses or the Render deployment.", "Feedback from an outside tester and the WebEx walkthrough video are still pending."],
    }
    (ROOT / "checks" / "verification_results.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"All {len(results)} checks passed.")
    return report


if __name__ == "__main__":
    verify()
