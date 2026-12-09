import csv
from pathlib import Path

import duckdb

DATA_DIR = Path(__file__).resolve().parent / "data"
DATABASE = Path(__file__).resolve().parent / "database.duckdb"


def read_rows(filename):
    with (DATA_DIR / filename).open(newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def load_database(connection):
    statements = [
        """
        CREATE TABLE venues (
            venue_id VARCHAR PRIMARY KEY,
            name VARCHAR NOT NULL,
            category VARCHAR NOT NULL CHECK (category IN ('bar', 'pub', 'nightclub')),
            latitude DOUBLE NOT NULL CHECK (latitude BETWEEN -90 AND 90),
            longitude DOUBLE NOT NULL CHECK (longitude BETWEEN -180 AND 180),
            address VARCHAR,
            website VARCHAR,
            opening_hours VARCHAR,
            music VARCHAR,
            osm_url VARCHAR NOT NULL
        )
        """,
        """
        CREATE TABLE users (
            user_id INTEGER PRIMARY KEY,
            name VARCHAR NOT NULL,
            meeting_area VARCHAR NOT NULL,
            latitude DOUBLE NOT NULL CHECK (latitude BETWEEN -90 AND 90),
            longitude DOUBLE NOT NULL CHECK (longitude BETWEEN -180 AND 180)
        )
        """,
        """
        CREATE TABLE groups (
            group_id INTEGER PRIMARY KEY,
            name VARCHAR NOT NULL UNIQUE
        )
        """,
        """
        CREATE TABLE group_members (
            group_id INTEGER NOT NULL REFERENCES groups(group_id),
            user_id INTEGER NOT NULL REFERENCES users(user_id),
            can_host BOOLEAN NOT NULL,
            preferred_category VARCHAR NOT NULL
                CHECK (preferred_category IN ('any', 'bar', 'pub', 'nightclub')),
            PRIMARY KEY (group_id, user_id)
        )
        """,
        """
        CREATE TABLE plans (
            plan_id INTEGER PRIMARY KEY,
            group_id INTEGER NOT NULL REFERENCES groups(group_id),
            host_id INTEGER NOT NULL,
            venue_id VARCHAR NOT NULL REFERENCES venues(venue_id),
            title VARCHAR NOT NULL,
            host_distance_km DOUBLE NOT NULL CHECK (host_distance_km >= 0),
            venue_distance_km DOUBLE NOT NULL CHECK (venue_distance_km >= 0),
            FOREIGN KEY (group_id, host_id) REFERENCES group_members(group_id, user_id),
            UNIQUE (group_id, plan_id)
        )
        """,
        """
        CREATE TABLE votes (
            group_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            plan_id INTEGER NOT NULL,
            PRIMARY KEY (group_id, user_id),
            FOREIGN KEY (group_id, user_id) REFERENCES group_members(group_id, user_id),
            FOREIGN KEY (group_id, plan_id) REFERENCES plans(group_id, plan_id)
        )
        """,
        """
        CREATE TABLE messages (
            message_id INTEGER PRIMARY KEY,
            group_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            body VARCHAR NOT NULL
                CHECK (length(body) BETWEEN 1 AND 500 AND length(trim(body)) > 0),
            created_at VARCHAR NOT NULL,
            FOREIGN KEY (group_id, user_id) REFERENCES group_members(group_id, user_id)
        )
        """,
    ]
    for statement in statements:
        connection.execute(statement)

    for row in read_rows("venues.csv"):
        connection.execute(
            "INSERT INTO venues VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            [
                row["venue_id"], row["name"], row["category"],
                float(row["latitude"]), float(row["longitude"]),
                row["address"] or None, row["website"] or None,
                row["opening_hours"] or None, row["music"] or None, row["osm_url"],
            ],
        )
    for row in read_rows("users.csv"):
        connection.execute(
            "INSERT INTO users VALUES (?, ?, ?, ?, ?)",
            [int(row["user_id"]), row["name"], row["meeting_area"],
             float(row["latitude"]), float(row["longitude"])],
        )
    for row in read_rows("groups.csv"):
        connection.execute("INSERT INTO groups VALUES (?, ?)", [int(row["group_id"]), row["name"]])
    for row in read_rows("group_members.csv"):
        connection.execute(
            "INSERT INTO group_members VALUES (?, ?, ?, ?)",
            [int(row["group_id"]), int(row["user_id"]),
             row["can_host"].lower() == "true", row["preferred_category"]],
        )


def build():
    temporary = DATABASE.with_name("new-database.duckdb")
    temporary.unlink(missing_ok=True)
    try:
        with duckdb.connect(str(temporary)) as connection:
            load_database(connection)
            counts = connection.execute("""
                SELECT 'venues' AS table_name, count(*) AS rows FROM venues
                UNION ALL SELECT 'users', count(*) FROM users
                UNION ALL SELECT 'groups', count(*) FROM groups
                UNION ALL SELECT 'group_members', count(*) FROM group_members
                UNION ALL SELECT 'plans', count(*) FROM plans
                UNION ALL SELECT 'votes', count(*) FROM votes
                UNION ALL SELECT 'messages', count(*) FROM messages
            """).fetchall()
        temporary.replace(DATABASE)
    except Exception:
        temporary.unlink(missing_ok=True)
        raise
    for table, count in counts:
        print(f"{table}: {count} rows")
    print("Database rebuilt from db/data/. Plans, votes and messages start empty.")
    print("Demo data: fictional people and preferences; approximate meeting points, not home addresses.")
    return counts


if __name__ == "__main__":
    build()
