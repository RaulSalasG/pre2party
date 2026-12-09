import marimo

__generated_with = "0.25.1"
app = marimo.App(width="medium", app_title="Pre2Party", css_file="assets/style.css")


@app.cell
def _():
    import json

    import altair as alt
    import duckdb
    import marimo as mo
    import polars as pl

    from ai import ai_available, extract_preferences, recommend_plan
    from db.build import load_database
    from map_view import make_map
    from planner import candidates_for_ai, cast_vote, defaults_for, distance_km, make_plans, members_of, messages_of, send_message
    from views import (
        ai_status_html, chat_html, footer_html, header_html,
        heading_html, section_html, venue_list_html, vote_results_html,
    )

    return (
        ai_available, ai_status_html, alt, candidates_for_ai, cast_vote, chat_html, defaults_for,
        distance_km, duckdb, extract_preferences, footer_html, header_html,
        heading_html, json, load_database, make_map, make_plans, members_of,
        messages_of, mo, pl, recommend_plan, section_html, send_message, venue_list_html, vote_results_html,
    )


@app.cell
def _(defaults_for, duckdb, json, load_database, make_plans, mo):
    root = mo.notebook_dir()
    metadata = json.loads((root / "db/data/venues_metadata.json").read_text())
    connection = duckdb.connect(":memory:")
    connection.execute("SET memory_limit = '64MB'")
    connection.execute("SET threads = 1")
    load_database(connection)
    _groups = {}
    for _id, in connection.execute("SELECT group_id FROM groups ORDER BY group_id").fetchall():
        _groups[_id] = make_plans(connection, _id, defaults_for(connection, _id))
        _groups[_id]["ai_sentence"] = ""
        _groups[_id]["message"] = ""
    get_groups, set_groups = mo.state(_groups)
    get_tab, set_tab = mo.state("Map")
    return connection, get_groups, get_tab, metadata, root, set_groups, set_tab


@app.cell
def _(connection):
    def ask(sql, params=None):
        return connection.sql(sql, params=params).pl()
    return (ask,)


@app.cell(hide_code=True)
def _(header_html, mo, root):
    mo.Html(header_html((root / "assets/style.css").read_text()))
    return


@app.cell
def _(ask, mo):
    _groups = ask("SELECT group_id, name FROM groups ORDER BY group_id")
    _options = {}
    for _row in _groups.to_dicts():
        _options[_row["name"]] = _row["group_id"]
    group_picker = mo.ui.dropdown(
        _options, value=next(iter(_options)), label="Group",
        allow_select_none=False, full_width=True,
    )
    group_picker
    return (group_picker,)


@app.cell
def _(ask, group_picker):
    group_id = group_picker.value
    group_name = ask("SELECT name FROM groups WHERE group_id = ?", [group_id])["name"][0]
    return group_id, group_name


@app.cell
def _(connection, get_groups, group_id, members_of):
    planning = get_groups()[group_id]
    settings = planning["settings"]
    members = members_of(connection, group_id)
    return members, planning, settings


@app.cell
def _(connection, get_groups, group_id, make_plans, set_groups):
    def update_plan(values, sentence=""):
        if values is None:
            return
        result = make_plans(connection, group_id, values)
        groups = dict(get_groups())
        if result["ok"]:
            result["ai_sentence"] = sentence
            groups[group_id] = result
        else:
            groups[group_id] = dict(groups[group_id])
            groups[group_id]["message"] = result["message"]
        set_groups(groups)
        return result
    return (update_plan,)


@app.cell
def _(members, mo, settings, update_plan):
    def update_filters(values):
        if values is not None:
            changes = dict(settings)
            changes["category"] = values["category"]
            changes["radius"] = values["radius"]
            update_plan(changes)

    def update_friends(values):
        if values is not None:
            changes = dict(settings)
            changes["attendees"] = values["attendees"]
            changes["hosts"] = values["hosts"]
            update_plan(changes)

    filter_form = mo.md("""
    <div class="p2p-filter-grid">
      <div>Venue type {category}</div>
      <div>Distance (km) {radius}</div>
    </div>
    """).batch(
        category=mo.ui.dropdown(["any", "bar", "pub", "nightclub"], value=settings["category"], allow_select_none=False, full_width=True),
        radius=mo.ui.number(start=0.1, stop=30, step=0.1, value=settings["radius"]),
    ).form(submit_button_label="Update map", bordered=False, on_change=update_filters)

    _people = {}
    _attending = []
    _hosts = []
    for _row in members.to_dicts():
        _people[_row["name"]] = _row["user_id"]
        if _row["user_id"] in settings["attendees"]:
            _attending.append(_row["name"])
        if _row["user_id"] in settings["hosts"]:
            _hosts.append(_row["name"])
    friends_form = mo.md("""
    Who is joining? {attendees}

    Who agrees to host? {hosts}
    """).batch(
        attendees=mo.ui.multiselect(_people, value=_attending, full_width=True),
        hosts=mo.ui.multiselect(_people, value=_hosts, full_width=True),
    ).form(submit_button_label="Update friends", bordered=False, on_change=update_friends)
    return filter_form, friends_form


@app.cell
def _(ask, group_id, planning):
    plans_before_join = ask("SELECT count(*) AS n FROM plans WHERE group_id = ?", [group_id])["n"][0]
    plans_after_venue_join = ask("""
        SELECT count(*) AS n
        FROM plans AS p
        JOIN venues AS v ON p.venue_id = v.venue_id
        WHERE p.group_id = ?
    """, [group_id])["n"][0]
    plan_rows = ask("""
        SELECT p.plan_id, p.title, p.host_id, p.venue_id,
               v.name AS venue_name, v.category, v.latitude, v.longitude,
               v.address, v.website, v.opening_hours, v.music, v.osm_url,
               u.name AS host_name, u.meeting_area,
               u.latitude AS host_latitude, u.longitude AS host_longitude,
               p.host_distance_km, p.venue_distance_km
        FROM plans AS p
        JOIN venues AS v ON p.venue_id = v.venue_id
        JOIN users AS u ON p.host_id = u.user_id
        WHERE p.group_id = ?
        ORDER BY p.venue_distance_km, p.plan_id
    """, [group_id])
    assert plans_before_join == plans_after_venue_join == plan_rows.height == planning["plan_count"]
    return plan_rows, plans_after_venue_join, plans_before_join


@app.cell
def _(mo, plan_rows):
    _options = {}
    for _row in plan_rows.to_dicts():
        _options[_row["title"] + " · " + _row["venue_name"]] = _row["plan_id"]
    plan_picker = mo.ui.dropdown(
        _options, value=next(iter(_options), None), label="Show on map",
        allow_select_none=not bool(_options), disabled=not bool(_options), full_width=True,
    )
    return (plan_picker,)


@app.cell
def _(ask, distance_km, make_map, members, mo, pl, plan_picker, plan_rows, settings, venue_list_html):
    selected_plan = None
    for _row in plan_rows.to_dicts():
        if _row["plan_id"] == plan_picker.value:
            selected_plan = _row
    _venues = ask("SELECT * FROM venues WHERE (? = 'any' OR category = ?)", [settings["category"], settings["category"]])
    _visible = []
    if selected_plan:
        for _venue in _venues.to_dicts():
            if distance_km(selected_plan["host_latitude"], selected_plan["host_longitude"], _venue["latitude"], _venue["longitude"]) <= settings["radius"]:
                _visible.append(_venue)
    _venues = pl.DataFrame(_visible, schema=_venues.schema)
    map_panel = mo.iframe(make_map(_venues, members, selected_plan, settings["attendees"]), height="405px")
    pre_summary = mo.md("No matching places. Try another venue type or a larger distance.")
    if selected_plan:
        pre_summary = mo.md(f"Pre at {selected_plan['host_name']}'s example meeting point · {selected_plan['host_distance_km']:.2f} km average journey.")
    venue_cards = mo.Html(venue_list_html(plan_rows, plan_picker.value))
    return map_panel, pre_summary, selected_plan, venue_cards


@app.cell
def _(connection, group_id, members_of, mo):
    profile_members = members_of(connection, group_id)
    _profiles = {}
    for _row in profile_members.to_dicts():
        _profiles[_row["name"]] = _row["user_id"]
    profile_picker = mo.ui.dropdown(
        _profiles, value=next(iter(_profiles)), label="Demo member",
        allow_select_none=False, full_width=True,
    )
    return profile_members, profile_picker


@app.cell
def _(profile_members, profile_picker):
    current_user_id = profile_picker.value
    current_user_name = ""
    for _row in profile_members.to_dicts():
        if _row["user_id"] == current_user_id:
            current_user_name = _row["name"]
    return current_user_id, current_user_name


@app.cell
def _(current_user_id, current_user_name, group_id, mo):
    _sender = group_id, current_user_id
    message_form = mo.ui.text_area(
        placeholder="Message the group, or describe a plan to ask AI about...",
        label="Message as " + current_user_name,
        value="", rows=2, max_length=500, full_width=True,
    ).form(submit_button_label="Send", clear_on_submit=True, bordered=False)
    return (message_form,)


@app.cell
def _(chat_html, connection, current_user_id, group_id, message_form, messages_of, mo, send_message):
    message_status = ""
    if message_form.value is not None:
        message_status = send_message(connection, group_id, current_user_id, message_form.value)
    chat_rows = messages_of(connection, group_id)
    chat_panel = mo.Html(chat_html(chat_rows.to_dicts(), current_user_id))
    return chat_panel, chat_rows, message_status


@app.cell
def _(ask, chat_rows, current_user_id, group_id):
    _chat_updated = chat_rows.height
    _latest = ask("""
        SELECT body FROM messages
        WHERE group_id = ? AND user_id = ?
        ORDER BY message_id DESC
        LIMIT 1
    """, [group_id, current_user_id])
    last_my_message = ""
    if _latest.height:
        last_my_message = _latest["body"][0]
    return (last_my_message,)


@app.cell
def _(ai_available, last_my_message, mo):
    ask_ai_button = mo.ui.run_button(
        label="Ask AI about my last message", full_width=True,
        disabled=not ai_available() or not last_my_message,
    )
    return (ask_ai_button,)


@app.cell
def _(ask_ai_button, extract_preferences, last_my_message):
    ai_result = None
    ai_sentence = ""
    if ask_ai_button.value and last_my_message:
        ai_sentence = last_my_message
        ai_result = extract_preferences(ai_sentence)
    return ai_result, ai_sentence


@app.cell
def _(ai_available, ai_result, ai_sentence, mo, planning, settings, update_plan):
    _items = []
    _ready = False
    if not ai_available():
        _items.append(mo.md("AI needs the class OpenRouter key. You can still chat, filter and vote."))
    if ai_result:
        _items.append(mo.md(ai_result["message"]))
        if ai_result["ok"]:
            _values = ai_result["values"]
            _distance = "keep the current distance"
            if _values["max_distance_km"] is not None:
                _distance = str(_values["max_distance_km"]) + " km"
            _items.append(mo.md("Venue type: " + _values["venue_type"] + ". Distance: " + _distance + "."))
            if _values["unsupported_preferences"]:
                _items.append(mo.callout("Unavailable in this dataset: " + ", ".join(_values["unsupported_preferences"]), kind="warn"))
            _ready = not _values["needs_clarification"]
        _items.append(mo.md(f"Tokens: {ai_result['input_tokens']} input, {ai_result['output_tokens']} output."))

    def apply_ai(value):
        if not ai_result or not ai_result["ok"] or ai_result["values"]["needs_clarification"]:
            return
        values = ai_result["values"]
        changes = dict(settings)
        changes["category"] = values["venue_type"]
        if values["max_distance_km"] is not None:
            changes["radius"] = values["max_distance_km"]
        update_plan(changes, ai_sentence)

    _applied = bool(ai_sentence) and planning["ai_sentence"] == ai_sentence
    apply_ai_button = mo.ui.button(label="Apply reviewed filters", on_click=apply_ai, disabled=not _ready or _applied)
    if ai_result and ai_result["ok"]:
        _items.append(apply_ai_button)
    if _applied:
        _items.append(mo.md("Reviewed AI filters applied."))
    ai_review_panel = mo.vstack(_items, gap=1)
    return ai_review_panel, apply_ai_button


@app.cell
def _(ai_available, ai_sentence, mo, plan_rows, planning):
    recommend_button = mo.ui.run_button(
        label="Suggest a place",
        disabled=not ai_available() or plan_rows.height == 0 or not planning["ai_sentence"] or planning["ai_sentence"] != ai_sentence,
        full_width=True,
    )
    return (recommend_button,)


@app.cell
def _(candidates_for_ai, mo, plan_rows, planning, recommend_button, recommend_plan):
    recommendation_result = None
    recommendation_panel = mo.md("")
    if recommend_button.value:
        _sentence = planning["ai_sentence"] or "Suggest the nearest available venue for this group."
        recommendation_result = recommend_plan(_sentence, candidates_for_ai(plan_rows))
        _result = recommendation_result
        _text = _result["message"]
        if _result["ok"]:
            for _row in plan_rows.to_dicts():
                if _row["plan_id"] == _result["values"]["plan_id"]:
                    _text = _row["title"] + " · " + _row["venue_name"] + ". " + _result["values"]["explanation"]
            _text += " Find this option in the Map tab."
        recommendation_panel = mo.vstack([
            mo.callout(_text, kind="info"),
            mo.md(f"Tokens: {_result['input_tokens']} input, {_result['output_tokens']} output."),
        ])
    return recommendation_panel, recommendation_result


@app.cell
def _(current_user_id, current_user_name, mo, plan_rows, settings):
    _choices = {}
    for _row in plan_rows.to_dicts():
        _choices[_row["title"] + " · " + _row["venue_name"]] = _row["plan_id"]
    vote_form = mo.md("Choose a place {plan}").batch(
        plan=mo.ui.dropdown(_choices, value=next(iter(_choices), None), allow_select_none=not bool(_choices), full_width=True, disabled=not bool(_choices)),
    ).form(submit_button_label="Vote as " + current_user_name, bordered=False,
           submit_button_disabled=not bool(_choices) or current_user_id not in settings["attendees"])
    return (vote_form,)


@app.cell
def _(ask, cast_vote, connection, current_user_id, group_id, vote_form):
    vote_message = "One vote each. You can change your choice."
    if vote_form.value is not None and vote_form.value["plan"] is not None:
        vote_message = cast_vote(connection, group_id, current_user_id, vote_form.value["plan"])
    sql_vote_totals = ask("""
        SELECT plan_id, count(*) AS votes
        FROM votes
        WHERE group_id = ?
        GROUP BY plan_id
    """, [group_id])
    return sql_vote_totals, vote_message


@app.cell
def _(alt, mo, pl, plan_rows, sql_vote_totals, vote_results_html):
    vote_counts = {}
    for _row in sql_vote_totals.to_dicts():
        vote_counts[_row["plan_id"]] = _row["votes"]
    _comparison = []
    for _row in plan_rows.to_dicts():
        _comparison.append({
            "Option": _row["title"], "Venue": _row["venue_name"],
            "Type": _row["category"], "Pre to venue (km)": round(_row["venue_distance_km"], 2),
            "Votes": vote_counts.get(_row["plan_id"], 0),
        })

    # Readable, full-width bars are shown on Group, including before anybody votes.
    votes_panel = mo.Html(vote_results_html(plan_rows, vote_counts))
    # The course's Altair chart remains available under Project details & checks.
    votes_chart = mo.md("Make a plan to start voting.")
    comparison_table = mo.md("No options match the current filters.")
    if _comparison:
        _frame = pl.DataFrame(_comparison)
        _largest = max(1, max(_row["Votes"] for _row in _comparison))
        _chart = alt.Chart(_frame).mark_bar(color="#8c64d6", cornerRadiusEnd=4).encode(
            x=alt.X("Votes:Q", title="Votes", scale=alt.Scale(domain=[0, _largest]), axis=alt.Axis(tickMinStep=1)),
            y=alt.Y("Venue:N", sort=None, title=None, axis=alt.Axis(labelLimit=210)),
            tooltip=["Option:N", "Venue:N", "Votes:Q"],
        ).properties(width=480, height=135, title="Votes by venue — Altair example")
        votes_chart = mo.ui.altair_chart(_chart, chart_selection=False, legend_selection=False)
        comparison_table = mo.ui.table(_frame, selection=None, show_data_types=False, show_column_summaries=False, pagination=False)
    return comparison_table, vote_counts, votes_chart, votes_panel


@app.cell
def _(ask, group_id, members, mo, pl, plan_rows, plans_after_venue_join, plans_before_join, vote_counts):
    _raw_votes = ask("SELECT plan_id FROM votes WHERE group_id = ?", [group_id])
    _python_counts = {}
    for _vote in _raw_votes.to_dicts():
        _id = _vote["plan_id"]
        _python_counts[_id] = _python_counts.get(_id, 0) + 1
    _checks = []
    for _plan in plan_rows.to_dicts():
        _python_count = _python_counts.get(_plan["plan_id"], 0)
        _sql_count = vote_counts.get(_plan["plan_id"], 0)
        assert _python_count == _sql_count
        _checks.append({"Option": _plan["title"], "Python": _python_count, "SQL": _sql_count, "Agree": _python_count == _sql_count})
    _member_count = ask("SELECT count(*) AS n FROM group_members WHERE group_id = ?", [group_id])["n"][0]
    assert _member_count == members.height
    _check_table = mo.md("No matching plans: the join returns zero rows as expected.")
    if _checks:
        _check_table = mo.ui.table(pl.DataFrame(_checks), selection=None, show_data_types=False, show_column_summaries=False, pagination=False)
    checks_panel = mo.vstack([
        mo.md("SQL counts the votes with GROUP BY. A separate Python loop counts the raw vote rows again."),
        _check_table,
        mo.md(f"Plans before the joins: {plans_before_join}. After venues: {plans_after_venue_join}. After hosts: {plan_rows.height}. Membership rows before users: {_member_count}; after: {members.height}."),
    ])
    print(f"Notebook checks passed: {plans_before_join} plans → {plans_after_venue_join} venues → {plan_rows.height} hosts; {_raw_votes.height} votes checked in Python.")
    return (checks_panel,)


@app.cell
def _(members, mo, pl, planning):
    members_table = mo.ui.table(members.select("name", "meeting_area", "can_host"), selection=None, show_data_types=False, show_column_summaries=False, pagination=False)
    _hosts = []
    for _host in planning["host_rankings"]:
        _hosts.append({"Possible host": _host["host_name"], "Mean distance (km)": round(_host["mean_distance_km"], 2), "Longest distance (km)": round(_host["longest_distance_km"], 2)})
    hosts_table = mo.ui.table(pl.DataFrame(_hosts), selection=None, show_data_types=False, show_column_summaries=False, pagination=False)
    return hosts_table, members_table


@app.cell
def _(
    ai_available, ai_result, ai_review_panel, ai_status_html, ask_ai_button,
    chat_panel, checks_panel, comparison_table, filter_form, friends_form,
    get_tab, group_name, heading_html, hosts_table, last_my_message,
    map_panel, members_table, message_form, message_status, mo, plan_picker,
    planning, pre_summary, profile_picker, recommend_button,
    recommendation_panel, section_html, set_tab, venue_cards,
    vote_form, vote_message, votes_chart, votes_panel,
):
    _map_tab = mo.vstack([
        mo.Html(heading_html(group_name, "Explore Boston. Pick your pre-party. Find a place together.")),
        filter_form,
        mo.accordion({"Who's coming & hosting?": friends_form}),
        mo.md(planning["message"]).style({"font-size": "12px"}),
        mo.Html(section_html("Explore on the map", "Purple dots: venues · teal dots: example meeting points · orange: suggested pre.")),
        map_panel,
        pre_summary.style({"font-size": "12px"}),
        mo.Html(section_html("Three places to compare", "Choose a place to highlight it on the map.")),
        plan_picker,
        venue_cards,
    ], gap=0.55)

    # One-device group chat. Keep the real SQL and Altair evidence in the
    # collapsed details section so the main app looks like a product.
    _poll = mo.vstack([
        mo.Html(section_html("Where should we go?", "Pick one of the three proposed places. You can change your vote later.", "GROUP VOTE")),
        vote_form,
        votes_panel,
        mo.md(vote_message).style({"font-size": "12px"}),
    ], gap=0.45)

    _ai_items = [mo.Html(ai_status_html(ai_available()))]
    if ai_available():
        if not last_my_message:
            _ai_items.append(mo.md("Send a message like **a pub within 2 km**, then ask AI to interpret it."))
        _ai_items.extend([ask_ai_button, ai_review_panel])
        if ai_result and ai_result["ok"]:
            _ai_items.extend([recommend_button, recommendation_panel])
    _ai_panel = mo.vstack(_ai_items, gap=0.55)

    _group_tab = mo.vstack([
        mo.Html(heading_html(group_name, "Talk, vote and decide where to go.")),
        mo.Html(section_html("Group chat", "This is a one-device demo. Switch the member to write another person's reply.", "DEMO")),
        profile_picker,
        chat_panel,
        _poll,
        mo.accordion({"✨ AI assistant (optional)": _ai_panel}),
        mo.Html(section_html("Write to the group", "Messages appear in the conversation above and stay until you restart.")),
        message_form,
        mo.md(message_status).style({"font-size": "12px"}),
    ], gap=0.55)

    _details = mo.vstack([
        mo.md("## Proof of the data and queries"),
        mo.md("**Members and possible pre-party hosts**"), members_table, hosts_table,
        mo.md("**Available plans and their votes**"), comparison_table,
        mo.md("**Altair version of the voting results**"), votes_chart,
        mo.md("**Check the JOIN and independent vote totals**"), checks_panel,
        mo.md("Members and locations are fictional; venue rows come from OpenStreetMap. Votes reset if the group changes its filters. This is not a live, shared chat service."),
        mo.md("The AI interprets only the last message of the selected member, then receives the list of actual options when suggesting a venue. Do not enter personal addresses."),
    ], gap=0.7)
    main_tabs = mo.ui.tabs({"Map": _map_tab, "Group": _group_tab}, value=get_tab(), on_change=set_tab)
    mo.vstack([main_tabs, mo.accordion({"Project details & SQL checks": _details})], gap=0.8)
    return (main_tabs,)


@app.cell(hide_code=True)
def _(ask, footer_html, metadata, mo):
    _count = ask("SELECT count(*) AS n FROM venues")["n"][0]
    mo.Html(footer_html(_count, metadata["downloaded_at_utc"][:10]))
    return


if __name__ == "__main__":
    app.run()
