import marimo

__generated_with = "0.25.1"
app = marimo.App(width="medium", app_title="Pre2Party")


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
    from planner import candidates_for_ai, cast_vote, defaults_for, distance_km, make_plans, members_of
    from views import footer_html, header_html, plan_html

    return (
        ai_available, alt, candidates_for_ai, cast_vote, defaults_for,
        distance_km, duckdb, extract_preferences, footer_html, header_html,
        json, load_database, make_map, make_plans, members_of, mo, pl,
        plan_html, recommend_plan,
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
        _groups[_id]["message"] = "Choose a group and compare three nearby options."
    get_groups, set_groups = mo.state(_groups)
    get_tab, set_tab = mo.state("Plan & Map")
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
        _options, value=next(iter(_options)), label="Your group",
        allow_select_none=False, full_width=True,
    )
    group_picker
    return (group_picker,)


@app.cell
def _(group_picker):
    group_id = group_picker.value
    return (group_id,)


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
    _people = {}
    _attending = []
    _hosts = []
    for _row in members.to_dicts():
        _people[_row["name"]] = _row["user_id"]
        if _row["user_id"] in settings["attendees"]:
            _attending.append(_row["name"])
        if _row["user_id"] in settings["hosts"]:
            _hosts.append(_row["name"])
    planning_form = mo.md("""
    Who is joining? {attendees}

    Who agrees to host? {hosts}

    Venue type {category}

    Maximum distance from the pre, in km {radius}
    """).batch(
        attendees=mo.ui.multiselect(_people, value=_attending, full_width=True),
        hosts=mo.ui.multiselect(_people, value=_hosts, full_width=True),
        category=mo.ui.dropdown(["any", "bar", "pub", "nightclub"], value=settings["category"], allow_select_none=False, full_width=True),
        radius=mo.ui.number(start=0.1, stop=30, step=0.1, value=settings["radius"]),
    ).form(submit_button_label="Update plans", bordered=False, on_change=update_plan)
    return (planning_form,)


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
        _options, value=next(iter(_options), None), label="Explore an option",
        allow_select_none=not bool(_options), disabled=not bool(_options), full_width=True,
    )
    return (plan_picker,)


@app.cell
def _(ask, distance_km, make_map, members, mo, pl, plan_html, plan_picker, plan_rows, settings):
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
    map_panel = mo.iframe(make_map(_venues, members, selected_plan, settings["attendees"]), height="485px")
    selected_card = mo.callout("No matching plan. Try a larger distance or another venue type.", kind="info")
    if selected_plan:
        selected_card = mo.Html(plan_html(selected_plan, settings))
    return map_panel, selected_card, selected_plan


@app.cell
def _(group_id, mo):
    _group = group_id
    ai_request = mo.ui.text_area(
        value="We would like a nightclub within 3 km of the pre-party in Boston.",
        placeholder="Tell us what kind of night you want...", rows=3,
        max_length=1200, full_width=True,
    ).form(submit_button_label="Ask AI", bordered=False)
    return (ai_request,)


@app.cell
def _(ai_request, extract_preferences):
    ai_result = None
    if ai_request.value is not None:
        ai_result = extract_preferences(ai_request.value)
    return (ai_result,)


@app.cell
def _(ai_available, ai_request, ai_result, mo, planning, settings, update_plan):
    _items = []
    _ready = False
    if not ai_available():
        _items.append(mo.callout("AI is not configured yet. Manual planning works; the owner can add the class OpenRouter key to enable AI.", kind="info"))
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
        update_plan(changes, ai_request.value)

    _applied = ai_request.value is not None and planning["ai_sentence"] == ai_request.value
    apply_ai_button = mo.ui.button(label="Apply reviewed filters", on_click=apply_ai, disabled=not _ready or _applied)
    _items.append(apply_ai_button)
    if _applied:
        _items.append(mo.md("Reviewed AI filters applied."))
    ai_review_panel = mo.vstack(_items, gap=1)
    return ai_review_panel, apply_ai_button


@app.cell
def _(ai_available, mo, plan_rows):
    recommend_button = mo.ui.run_button(
        label="Suggest an option with AI",
        disabled=not ai_available() or plan_rows.height == 0,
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
            _text += " Choose this option in Explore an option to see it on the map."
        recommendation_panel = mo.vstack([
            mo.callout(_text, kind="info"),
            mo.md(f"Tokens: {_result['input_tokens']} input, {_result['output_tokens']} output."),
        ])
    return recommendation_panel, recommendation_result


@app.cell
def _(members, mo, plan_rows, settings):
    _voters = {}
    for _row in members.to_dicts():
        if _row["user_id"] in settings["attendees"]:
            _voters[_row["name"]] = _row["user_id"]
    _choices = {}
    for _row in plan_rows.to_dicts():
        _choices[_row["title"] + " · " + _row["venue_name"]] = _row["plan_id"]
    vote_form = mo.md("""
    Voting as {voter}

    My choice {plan}
    """).batch(
        voter=mo.ui.dropdown(_voters, value=next(iter(_voters), None), allow_select_none=False, full_width=True),
        plan=mo.ui.dropdown(_choices, value=next(iter(_choices), None), allow_select_none=not bool(_choices), full_width=True, disabled=not bool(_choices)),
    ).form(submit_button_label="Save vote", bordered=False, submit_button_disabled=not bool(_choices))
    return (vote_form,)


@app.cell
def _(ask, cast_vote, connection, group_id, vote_form):
    vote_message = "Choose a friend and save their vote."
    if vote_form.value is not None and vote_form.value["plan"] is not None:
        vote_message = cast_vote(connection, group_id, vote_form.value["voter"], vote_form.value["plan"])
    sql_vote_totals = ask("""
        SELECT plan_id, count(*) AS votes
        FROM votes
        WHERE group_id = ?
        GROUP BY plan_id
    """, [group_id])
    return sql_vote_totals, vote_message


@app.cell
def _(alt, mo, pl, plan_rows, sql_vote_totals):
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
    votes_chart = mo.md("Make a plan to start voting.")
    comparison_table = mo.md("No options match the current filters.")
    if _comparison:
        _frame = pl.DataFrame(_comparison)
        _chart = alt.Chart(_frame).mark_bar(color="#9271c7").encode(
            x=alt.X("Option:N", title=None, axis=alt.Axis(labelAngle=0)),
            y=alt.Y("Votes:Q", title="Group votes", axis=alt.Axis(tickMinStep=1)),
            tooltip=["Option:N", "Venue:N", "Votes:Q"],
        ).properties(height=180)
        votes_chart = mo.ui.altair_chart(_chart)
        comparison_table = mo.ui.table(_frame, selection=None, show_data_types=False, show_column_summaries=False, pagination=False)
    return comparison_table, vote_counts, votes_chart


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
    ai_request, ai_review_panel, checks_panel, comparison_table, get_tab,
    hosts_table, map_panel, members_table, mo, plan_picker, planning,
    planning_form, recommend_button, recommendation_panel, selected_card,
    set_tab, vote_form, vote_message, votes_chart,
):
    _plan_tab = mo.vstack([
        mo.callout(planning["message"], kind="info"),
        mo.Html('<div class="p2p-section">Your night, on one map</div>'),
        mo.md("Purple dots are venues. Teal dots are friends' example meeting points. Orange is the pre; the purple pin is the selected venue."),
        map_panel, plan_picker, selected_card,
        mo.md("Distances are straight-line kilometres. Meeting points are fictional examples, not live locations or private homes."),
        mo.accordion({"Change friends, hosts and venue filters": planning_form}),
        mo.Html('<div class="p2p-section">Tell us your kind of night</div>'),
        mo.md("Describe a venue type and distance. Review the AI interpretation before applying it."),
        ai_request, ai_review_panel, recommend_button, recommendation_panel,
        mo.md("The AI receives your request and, for a suggestion, the venue options with example host names and calculated distances. Avoid entering personal addresses."),
    ], gap=1.2)
    _group_tab = mo.vstack([
        mo.Html('<div class="p2p-section">Get the group on board</div>'),
        mo.md("One-device demo: choose a friend to record their vote. Votes and plan changes last for this session."),
        members_table,
        mo.Html('<div class="p2p-section">Where should the pre be?</div>'),
        mo.md("The attending volunteer with the lowest average distance from the group becomes the host. The host's own journey is zero."),
        hosts_table,
        mo.Html('<div class="p2p-section">Choose together</div>'),
        comparison_table, vote_form, mo.md(vote_message), votes_chart,
        mo.md("One vote per friend. Saving another choice replaces that vote. Updating plan filters clears this group's previous votes."),
        mo.accordion({"Check the numbers": checks_panel}),
    ], gap=1.2)
    main_tabs = mo.ui.tabs({"Plan & Map": _plan_tab, "Group": _group_tab}, value=get_tab(), on_change=set_tab)
    main_tabs
    return (main_tabs,)


@app.cell(hide_code=True)
def _(ask, footer_html, metadata, mo):
    _count = ask("SELECT count(*) AS n FROM venues")["n"][0]
    mo.Html(footer_html(_count, metadata["downloaded_at_utc"][:10]))
    return


if __name__ == "__main__":
    app.run()
