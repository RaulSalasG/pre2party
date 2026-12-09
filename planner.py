from datetime import datetime, timezone
import math


def distance_km(latitude_a, longitude_a, latitude_b, longitude_b):
    latitude_a = math.radians(latitude_a)
    latitude_b = math.radians(latitude_b)
    latitude_gap = latitude_b - latitude_a
    longitude_gap = math.radians(longitude_b - longitude_a)
    part = math.sin(latitude_gap / 2) ** 2
    part += math.cos(latitude_a) * math.cos(latitude_b) * math.sin(longitude_gap / 2) ** 2
    part = min(1.0, max(0.0, part))
    return 6371.0088 * 2 * math.atan2(math.sqrt(part), math.sqrt(1 - part))


def members_of(connection, group_id):
    return connection.sql(
        """
        SELECT u.user_id, u.name, u.meeting_area, u.latitude, u.longitude,
               m.can_host, m.preferred_category
        FROM group_members AS m
        JOIN users AS u ON m.user_id = u.user_id
        WHERE m.group_id = ?
        ORDER BY u.user_id
        """,
        params=[group_id],
    ).pl()


def defaults_for(connection, group_id):
    member_ids = []
    host_ids = []
    for row in members_of(connection, group_id).to_dicts():
        member_ids.append(row["user_id"])
        if row["can_host"]:
            host_ids.append(row["user_id"])
    return {"attendees": member_ids, "hosts": host_ids, "category": "any", "radius": 5.0}


def rank_hosts(connection, group_id, attendee_ids, host_ids):
    members = members_of(connection, group_id).to_dicts()
    attendees = []
    hosts = []
    for member in members:
        if member["user_id"] in attendee_ids:
            attendees.append(member)
            if member["user_id"] in host_ids:
                hosts.append(member)
    ranked = []
    for host in hosts:
        total = 0.0
        maximum = 0.0
        for member in attendees:
            distance = distance_km(
                member["latitude"], member["longitude"], host["latitude"], host["longitude"]
            )
            total += distance
            maximum = max(maximum, distance)
        ranked.append({
            "host_id": host["user_id"], "host_name": host["name"],
            "meeting_area": host["meeting_area"], "latitude": host["latitude"],
            "longitude": host["longitude"], "mean_distance_km": total / len(attendees),
            "longest_distance_km": maximum,
        })
    def order_host(host):
        return host["mean_distance_km"], host["longest_distance_km"], host["host_id"]
    ranked.sort(key=order_host)
    return ranked


def make_plans(connection, group_id, settings):
    member_ids = []
    for member in members_of(connection, group_id).to_dicts():
        member_ids.append(member["user_id"])
    attendees = settings.get("attendees", [])
    hosts = settings.get("hosts", [])
    category = settings.get("category", "any")
    radius = settings.get("radius", 5.0)
    if not attendees:
        return {"ok": False, "message": "Select at least one friend who is joining."}
    for user_id in attendees + hosts:
        if user_id not in member_ids:
            return {"ok": False, "message": "Choose friends from this group only."}
    if category not in ["any", "bar", "pub", "nightclub"]:
        return {"ok": False, "message": "Choose a bar, pub, nightclub or any type."}
    if type(radius) not in [int, float] or not 0.1 <= radius <= 30 or not math.isfinite(radius):
        return {"ok": False, "message": "Use a distance from 0.1 to 30 km."}
    rankings = rank_hosts(connection, group_id, attendees, hosts)
    if not rankings:
        return {"ok": False, "message": "Choose at least one attending friend who agrees to host."}
    host = rankings[0]
    candidates = connection.sql(
        "SELECT * FROM venues WHERE (? = 'any' OR category = ?) ORDER BY venue_id",
        params=[category, category],
    ).pl().to_dicts()
    nearby = []
    for venue in candidates:
        distance = distance_km(
            host["latitude"], host["longitude"], venue["latitude"], venue["longitude"]
        )
        if distance <= radius:
            nearby.append({"venue": venue, "distance_km": distance})
    def order_venue(item):
        return item["distance_km"], item["venue"]["name"], item["venue"]["venue_id"]
    nearby.sort(key=order_venue)
    next_id = connection.execute("SELECT coalesce(max(plan_id), 0) + 1 FROM plans").fetchone()[0]
    connection.execute("DELETE FROM votes WHERE group_id = ?", [group_id])
    connection.execute("DELETE FROM plans WHERE group_id = ?", [group_id])
    for member_id in member_ids:
        connection.execute(
            "UPDATE group_members SET can_host = ? WHERE group_id = ? AND user_id = ?",
            [member_id in hosts, group_id, member_id],
        )
    for index, item in enumerate(nearby[:3]):
        title = "Option " + str(index + 1)
        connection.execute(
            "INSERT INTO plans VALUES (?, ?, ?, ?, ?, ?, ?)",
            [next_id + index, group_id, host["host_id"], item["venue"]["venue_id"],
             title, host["mean_distance_km"], item["distance_km"]],
        )
    if not nearby:
        message = "No venues match this distance and type. Increase the distance or change the venue type."
    else:
        message = "Plans updated. Votes for the previous options have been cleared."
    return {
        "ok": True, "message": message, "settings": dict(settings),
        "host_rankings": rankings, "matching_venues": len(nearby),
        "plan_count": min(3, len(nearby)),
    }


def cast_vote(connection, group_id, user_id, plan_id):
    member = connection.execute(
        "SELECT count(*) FROM group_members WHERE group_id = ? AND user_id = ?",
        [group_id, user_id],
    ).fetchone()[0]
    plan = connection.execute(
        "SELECT count(*) FROM plans WHERE group_id = ? AND plan_id = ?",
        [group_id, plan_id],
    ).fetchone()[0]
    if member != 1 or plan != 1:
        return "Choose a friend and an option from this group."
    existing_vote = connection.execute(
        "SELECT count(*) FROM votes WHERE group_id = ? AND user_id = ?",
        [group_id, user_id],
    ).fetchone()[0]
    if existing_vote == 0:
        connection.execute(
            "INSERT INTO votes VALUES (?, ?, ?)",
            [group_id, user_id, plan_id],
        )
    else:
        connection.execute(
            "UPDATE votes SET plan_id = ? WHERE group_id = ? AND user_id = ?",
            [plan_id, group_id, user_id],
        )
    return "Vote saved. Each friend has one vote and can change it."


def send_message(connection, group_id, user_id, body):
    if type(group_id) is not int or type(user_id) is not int:
        return "Choose a friend from this group."
    member = connection.execute(
        "SELECT count(*) FROM group_members WHERE group_id = ? AND user_id = ?",
        [group_id, user_id],
    ).fetchone()[0]
    if member != 1:
        return "Choose a friend from this group."
    if type(body) is not str or not body.strip():
        return "Write a message before sending."
    body = body.strip()
    if len(body) > 500:
        return "Keep messages to 500 characters or fewer."
    message_id = connection.execute(
        "SELECT coalesce(max(message_id), 0) + 1 FROM messages"
    ).fetchone()[0]
    created_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    connection.execute(
        "INSERT INTO messages VALUES (?, ?, ?, ?, ?)",
        [message_id, group_id, user_id, body, created_at],
    )
    return "Message sent in this session."


def messages_of(connection, group_id):
    before = connection.execute(
        "SELECT count(*) FROM messages WHERE group_id = ?", [group_id]
    ).fetchone()[0]
    after = connection.execute(
        """
        SELECT count(*)
        FROM messages AS m
        JOIN users AS u ON m.user_id = u.user_id
        WHERE m.group_id = ?
        """,
        [group_id],
    ).fetchone()[0]
    assert before == after, "The message join changed the number of messages."
    return connection.sql(
        """
        SELECT m.message_id, m.group_id, m.user_id, m.body, m.created_at,
               u.name
        FROM messages AS m
        JOIN users AS u ON m.user_id = u.user_id
        WHERE m.group_id = ?
        ORDER BY m.message_id DESC
        LIMIT 50
        """,
        params=[group_id],
    ).pl().sort("message_id")


def independent_vote_check(connection, group_id, sql_results):
    raw_votes = connection.sql(
        "SELECT user_id, plan_id FROM votes WHERE group_id = ?", params=[group_id]
    ).pl().to_dicts()
    python_counts = {}
    for plan in sql_results.to_dicts():
        python_counts[plan["plan_id"]] = 0
    for vote in raw_votes:
        plan_id = vote["plan_id"]
        python_counts[plan_id] = python_counts.get(plan_id, 0) + 1
    rows = []
    for plan in sql_results.to_dicts():
        python_total = python_counts[plan["plan_id"]]
        sql_total = plan["votes"]
        rows.append({
            "Option": plan["title"], "Python count": python_total,
            "SQL count": sql_total, "Agree": python_total == sql_total,
        })
    return rows


def candidates_for_ai(plans):
    candidates = []
    for row in plans.to_dicts():
        candidates.append({
            "plan_id": row["plan_id"], "venue_name": row["venue_name"],
            "venue_type": row["category"], "host_name": row["host_name"],
            "host_to_venue_km": round(row["venue_distance_km"], 3),
            "mean_distance_to_host_km": round(row["host_distance_km"], 3),
        })
    return candidates
