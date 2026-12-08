import marimo

__generated_with = "0.25.1"
app = marimo.App(width="medium", app_title="Pre2Party")


@app.cell
def _():
    import json
    from html import escape
    from pathlib import Path

    import altair as alt
    import duckdb
    import marimo as mo
    import polars as pl

    from ai import ai_available, extract_preferences, recommend_plan
    from db.build import load_database
    from map_view import make_map, safe_link
    from planner import candidates_for_ai, cast_vote, defaults_for, distance_km, make_plans, members_of

    return (
        Path, ai_available, alt, candidates_for_ai, cast_vote, defaults_for,
        distance_km, duckdb, escape, extract_preferences, json, load_database,
        make_map, make_plans, members_of, mo, pl, recommend_plan, safe_link,
    )


@app.cell
def _(Path, defaults_for, duckdb, json, load_database, make_plans, mo):
    root = mo.notebook_dir()
    metadata = json.loads((root / "db/data/venues_metadata.json").read_text())
    connection = duckdb.connect(":memory:")
    connection.execute("SET memory_limit = '64MB'")
    connection.execute("SET threads = 1")
    load_database(connection)
    _settings = {}
    _plans = {}
    for _group_id, in connection.execute("SELECT group_id FROM groups ORDER BY group_id").fetchall():
        _settings[_group_id] = defaults_for(connection, _group_id)
        _plans[_group_id] = make_plans(connection, _group_id, _settings[_group_id])
    get_settings, set_settings = mo.state(_settings)
    get_planning, set_planning = mo.state(_plans)
    get_revision, set_revision = mo.state(0)
    get_notice, set_notice = mo.state("Choose a group and compare three nearby options.")
    get_ai, set_ai = mo.state(None)
    get_recommendation, set_recommendation = mo.state(None)
    get_selected, set_selected = mo.state(None)
    get_tab, set_tab = mo.state("Plan & Map")
    return (
        connection, get_ai, get_notice, get_planning, get_recommendation,
        get_revision, get_selected, get_settings, get_tab, metadata, root,
        set_ai, set_notice, set_planning, set_recommendation, set_revision,
        set_selected, set_settings, set_tab,
    )


@app.cell
def _(connection):
    def ask(sql, params=None):
        return connection.sql(sql, params=params).pl()
    return (ask,)


@app.cell(hide_code=True)
def _(mo, root):
    _style = (root / "assets/style.css").read_text()
    mo.Html("<style>" + _style + "</style>" + """
    <div class="p2p-hero">
      <div class="p2p-kicker">Boston · A night worth getting together for</div>
      <h1>Pre2Party<span style="color:#b89ae9">.</span></h1>
      <p>Find the pre. Pick the place. Get everyone on the same plan.</p>
    </div>
    """)
    return


@app.cell
def _(ask, mo):
    _groups = ask("SELECT group_id, name FROM groups ORDER BY group_id")
    _group_options = {}
    for _row in _groups.to_dicts():
        _group_options[_row["name"]] = _row["group_id"]
    group_picker = mo.ui.dropdown(
        options=_group_options, value=next(iter(_group_options)),
        label="Your group", allow_select_none=False, full_width=True,
    )
    group_picker
    return (group_picker,)


@app.cell
def _(connection, get_planning, get_revision, get_settings, group_picker, members_of):
    get_revision()
    group_id = group_picker.value
    members = members_of(connection, group_id)
    settings = get_settings()[group_id]
    planning = get_planning()[group_id]
    return group_id, members, planning, settings


@app.cell
def _(
    connection, get_revision, get_settings, get_planning, group_id, make_plans,
    set_ai, set_notice, set_planning, set_recommendation, set_revision,
    set_selected, set_settings,
):
    def update_plan(values):
        if values is None:
            return
        result = make_plans(connection, group_id, values)
        set_notice(result["message"])
        if result["ok"]:
            all_settings = dict(get_settings())
            all_settings[group_id] = dict(values)
            set_settings(all_settings)
            all_planning = dict(get_planning())
            all_planning[group_id] = result
            set_planning(all_planning)
            set_ai(None)
            set_recommendation(None)
            set_selected(None)
            set_revision(get_revision() + 1)
        return result
    return (update_plan,)


@app.cell
def _(members, mo, settings, update_plan):
    _people = {}
    _attending_names = []
    _host_names = []
    for _row in members.to_dicts():
        _people[_row["name"]] = _row["user_id"]
        if _row["user_id"] in settings["attendees"]:
            _attending_names.append(_row["name"])
        if _row["user_id"] in settings["hosts"]:
            _host_names.append(_row["name"])
    _categories = {"Any type": "any", "Bars": "bar", "Pubs": "pub", "Nightclubs": "nightclub"}
    _category_label = "Any type"
    for _label, _value in _categories.items():
        if _value == settings["category"]:
            _category_label = _label
    planning_form = mo.md("""
    Who is joining? {attendees}

    Who agrees to host? {hosts}

    Venue type {category}

    Maximum distance from the pre, in km {radius}
    """).batch(
        attendees=mo.ui.multiselect(_people, value=_attending_names, full_width=True),
        hosts=mo.ui.multiselect(_people, value=_host_names, full_width=True),
        category=mo.ui.dropdown(_categories, value=_category_label, allow_select_none=False, full_width=True),
        radius=mo.ui.number(start=0.1, stop=30, step=0.1, value=settings["radius"]),
    ).form(submit_button_label="Update plans", bordered=False, on_change=update_plan)
    return (planning_form,)


@app.cell
def _(ask, get_revision, group_id):
    get_revision()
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
               p.host_distance_km, p.venue_distance_km,
               (SELECT count(*) FROM votes AS x
                WHERE x.group_id = p.group_id AND x.plan_id = p.plan_id) AS votes
        FROM plans AS p
        JOIN venues AS v ON p.venue_id = v.venue_id
        JOIN users AS u ON p.host_id = u.user_id
        WHERE p.group_id = ?
        ORDER BY p.venue_distance_km, p.plan_id
    """, [group_id])
    assert plans_before_join == plans_after_venue_join == plan_rows.height
    return plan_rows, plans_after_venue_join, plans_before_join


@app.cell
def _(get_selected, mo, plan_rows, set_selected):
    _options = {}
    _default = None
    for _row in plan_rows.to_dicts():
        _label = _row["title"] + " · " + _row["venue_name"]
        _options[_label] = _row["plan_id"]
        if _row["plan_id"] == get_selected():
            _default = _label
    if _options and _default is None:
        _default = next(iter(_options))
    plan_picker = mo.ui.dropdown(
        _options, value=_default, label="Explore an option",
        allow_select_none=False, disabled=not bool(_options),
        full_width=True, on_change=set_selected,
    )
    return (plan_picker,)


@app.cell
def _(plan_picker, plan_rows):
    selected_plan = None
    for _row in plan_rows.to_dicts():
        if _row["plan_id"] == plan_picker.value:
            selected_plan = _row
    return (selected_plan,)


@app.cell
def _(ask, distance_km, make_map, members, mo, pl, selected_plan, settings):
    _venues = ask(
        "SELECT * FROM venues WHERE (? = 'any' OR category = ?) ORDER BY name",
        [settings["category"], settings["category"]],
    )
    if selected_plan:
        _visible = []
        for _venue in _venues.to_dicts():
            _distance = distance_km(
                selected_plan["host_latitude"], selected_plan["host_longitude"],
                _venue["latitude"], _venue["longitude"],
            )
            if _distance <= settings["radius"]:
                _visible.append(_venue)
        _venues = pl.DataFrame(_visible, schema=_venues.schema)
    else:
        _venues = _venues.head(0)
    map_panel = mo.iframe(make_map(_venues, members, selected_plan, settings["attendees"]), height="485px")
    return (map_panel,)


@app.cell
def _(escape, mo, safe_link, selected_plan, settings):
    if selected_plan:
        _plan = selected_plan
        _website = safe_link(_plan["website"])
        _links = '<a href="' + escape(_plan["osm_url"], quote=True) + '" target="_blank" rel="noopener noreferrer">View source ↗</a>'
        if _website:
            _links = '<a href="' + escape(_website, quote=True) + '" target="_blank" rel="noopener noreferrer">Visit venue website ↗</a> &nbsp; · &nbsp; ' + _links
        selected_card = mo.Html(f"""
        <div class="p2p-card">
          <span class="p2p-badge">{escape(_plan['category'].upper())}</span>
          <h3>{escape(_plan['host_name'])}'s pre → {escape(_plan['venue_name'])}</h3>
          <p>{escape(_plan['meeting_area'])} · fictional host location</p>
          <p>{escape(_plan['address'] or 'Street address not listed')}</p>
          <div class="p2p-stat-row">
            <div class="p2p-stat"><strong>{len(settings['attendees'])}</strong><span>friends joining</span></div>
            <div class="p2p-stat"><strong>{_plan['host_distance_km']:.2f}</strong><span>mean km to the pre</span></div>
            <div class="p2p-stat"><strong>{_plan['venue_distance_km']:.2f}</strong><span>km from pre to venue</span></div>
          </div>
          <p>{_links}</p>
          <p>Check the venue website for current events, prices and entry requirements.</p>
        </div>
        """)
    else:
        selected_card = mo.callout("No matching plan. Try a larger distance or another venue type.", kind="info")
    return (selected_card,)


@app.cell
def _(extract_preferences, group_id, mo, set_ai, set_recommendation):
    def interpret_request(sentence):
        if sentence is None:
            return
        result = extract_preferences(sentence)
        result["group_id"] = group_id
        result["sentence"] = sentence
        set_ai(result)
        set_recommendation(None)
    ai_request = mo.ui.text_area(
        value="We would like a nightclub within 3 km of the pre-party in Boston.",
        placeholder="Tell us what kind of night you want...", full_width=True,
        rows=3, max_length=1200,
    ).form(submit_button_label="Ask AI", bordered=False, on_change=interpret_request)
    return (ai_request,)


@app.cell
def _(
    ai_available, get_ai, group_id, mo, set_ai, set_notice, settings, update_plan,
):
    ai_result = get_ai()
    _items = []
    _ready = False
    if not ai_available():
        _items.append(mo.callout("AI is not configured yet. Manual planning works; the owner can add the class OpenRouter key to enable AI.", kind="info"))
    if ai_result and ai_result.get("group_id") == group_id:
        _items.append(mo.md(ai_result["message"]))
        if ai_result["ok"] and ai_result["values"]:
            _values = ai_result["values"]
            _distance_text = "keep the current distance"
            if _values["max_distance_km"] is not None:
                _distance_text = str(_values["max_distance_km"]) + " km"
            _items.append(mo.md("Venue type: " + _values["venue_type"] + ". Distance: " + _distance_text + "."))
            if _values["unsupported_preferences"]:
                _items.append(mo.callout("Unavailable in this dataset: " + ", ".join(_values["unsupported_preferences"]) + ". Only supported filters will be applied.", kind="warn"))
            _ready = not _values["needs_clarification"]
        _items.append(mo.md(f"Tokens for this request: {ai_result['input_tokens']} input, {ai_result['output_tokens']} output."))

    def apply_ai(value):
        if not ai_result or not ai_result["ok"] or ai_result["values"]["needs_clarification"]:
            return
        values = ai_result["values"]
        changes = dict(settings)
        changes["category"] = values["venue_type"]
        if values["max_distance_km"] is not None:
            changes["radius"] = values["max_distance_km"]
        result = update_plan(changes)
        if result and result["ok"]:
            reviewed = dict(ai_result)
            reviewed["applied"] = True
            set_ai(reviewed)
            set_notice("Reviewed AI filters applied. Choose an option or ask AI to suggest one.")

    apply_ai_button = mo.ui.button(label="Apply reviewed filters", on_click=apply_ai, disabled=not _ready)
    _items.append(apply_ai_button)
    ai_review_panel = mo.vstack(_items, gap=1)
    return ai_result, ai_review_panel, apply_ai_button


@app.cell
def _(
    ai_available, candidates_for_ai, get_ai, group_id, mo, plan_rows,
    recommend_plan, set_notice, set_recommendation, set_selected,
):
    def suggest_option(value):
        request = get_ai()
        sentence = "Suggest the nearest available venue for this group."
        if request and request.get("group_id") == group_id and request.get("applied"):
            sentence = request["sentence"]
        result = recommend_plan(sentence, candidates_for_ai(plan_rows))
        result["group_id"] = group_id
        set_recommendation(result)
        if result["ok"]:
            set_selected(result["values"]["plan_id"])
            set_notice("AI selected one of the verified options. You can still choose another.")
    recommend_button = mo.ui.button(
        label="Suggest an option with AI", on_click=suggest_option,
        disabled=not ai_available() or plan_rows.height == 0,
        full_width=True,
    )
    return (recommend_button,)


@app.cell
def _(get_recommendation, group_id, mo):
    _result = get_recommendation()
    recommendation_panel = mo.md("")
    if _result and _result.get("group_id") == group_id:
        _text = _result["message"]
        if _result["ok"]:
            _text = _result["values"]["explanation"]
        recommendation_panel = mo.vstack([
            mo.callout(_text, kind="info"),
            mo.md(f"Tokens for the suggestion: {_result['input_tokens']} input, {_result['output_tokens']} output."),
        ])
    return (recommendation_panel,)


@app.cell
def _(
    cast_vote, connection, get_revision, group_id, members, mo,
    plan_rows, set_notice, set_revision, settings,
):
    _voters = {}
    for _row in members.to_dicts():
        if _row["user_id"] in settings["attendees"]:
            _voters[_row["name"]] = _row["user_id"]
    _choices = {}
    for _row in plan_rows.to_dicts():
        _choices[_row["title"] + " · " + _row["venue_name"]] = _row["plan_id"]
    _voter_default = next(iter(_voters), None)
    _choice_default = next(iter(_choices), None)

    def record_vote(values):
        if not values or values["plan"] is None:
            return
        message = cast_vote(connection, group_id, values["voter"], values["plan"])
        set_notice(message)
        set_revision(get_revision() + 1)

    vote_form = mo.md("""
    Voting as {voter}

    My choice {plan}
    """).batch(
        voter=mo.ui.dropdown(_voters, value=_voter_default, allow_select_none=False, full_width=True),
        plan=mo.ui.dropdown(_choices, value=_choice_default, allow_select_none=False, full_width=True, disabled=not bool(_choices)),
    ).form(submit_button_label="Save vote", bordered=False, on_change=record_vote, submit_button_disabled=not bool(_choices))
    return (vote_form,)


@app.cell
def _(alt, mo, plan_rows, pl):
    _comparison = []
    for _row in plan_rows.to_dicts():
        _comparison.append({
            "Option": _row["title"], "Venue": _row["venue_name"],
            "Type": _row["category"], "Pre to venue (km)": round(_row["venue_distance_km"], 2),
            "Votes": _row["votes"],
        })
    if _comparison:
        _frame = pl.DataFrame(_comparison)
        _chart = alt.Chart(_frame).mark_bar(color="#9271c7", cornerRadiusTopLeft=4, cornerRadiusTopRight=4).encode(
            x=alt.X("Option:N", title=None, axis=alt.Axis(labelAngle=0)),
            y=alt.Y("Votes:Q", title="Group votes", axis=alt.Axis(tickMinStep=1)),
            tooltip=["Option:N", "Venue:N", "Votes:Q"],
        ).properties(height=180)
        votes_chart = mo.ui.altair_chart(_chart)
        comparison_table = mo.ui.table(_frame, selection=None, show_data_types=False, show_column_summaries=False, pagination=False)
    else:
        votes_chart = mo.md("Make a plan to start voting.")
        comparison_table = mo.md("No options match the current filters.")
    return comparison_table, votes_chart


@app.cell
def _(ask, group_id, members, mo, plan_rows, plans_after_venue_join, plans_before_join, pl):
    _raw_votes = ask("SELECT plan_id FROM votes WHERE group_id = ?", [group_id])
    _python_counts = {}
    for _plan in plan_rows.to_dicts():
        _python_counts[_plan["plan_id"]] = 0
    for _vote in _raw_votes.to_dicts():
        _id = _vote["plan_id"]
        _python_counts[_id] = _python_counts.get(_id, 0) + 1
    _checks = []
    for _plan in plan_rows.to_dicts():
        _python_count = _python_counts[_plan["plan_id"]]
        _sql_count = _plan["votes"]
        assert _python_count == _sql_count
        _checks.append({"Option": _plan["title"], "Python": _python_count, "SQL": _sql_count, "Agree": _python_count == _sql_count})
    _member_count = ask("SELECT count(*) AS n FROM group_members WHERE group_id = ?", [group_id])["n"][0]
    assert _member_count == members.height
    _summary = mo.md(f"Plan rows before joining: {plans_before_join}. After joining venues: {plans_after_venue_join}. After joining hosts: {plan_rows.height}. Member rows before joining users: {_member_count}; after: {members.height}.")
    if _checks:
        _check_table = mo.ui.table(pl.DataFrame(_checks), selection=None, show_data_types=False, show_column_summaries=False, pagination=False)
    else:
        _check_table = mo.md("No matching plans: the join returns zero rows as expected.")
    checks_panel = mo.vstack([
        mo.md("The vote totals shown in the chart are counted again with a Python loop over the raw votes, without SQL aggregation."),
        _check_table, _summary,
        mo.md("Each plan has one venue and one host. These joins must preserve the number of plans; an assertion checks that on every update."),
    ])
    print(f"Notebook checks passed: {plans_before_join} plans → {plans_after_venue_join} venues → {plan_rows.height} hosts; {_raw_votes.height} votes checked in Python.")
    return (checks_panel,)


@app.cell
def _(members, mo, pl, planning, settings):
    _people = []
    for _row in members.to_dicts():
        _people.append({
            "Friend": _row["name"], "Example meeting area": _row["meeting_area"],
            "Joining": _row["user_id"] in settings["attendees"],
            "Willing to host": _row["user_id"] in settings["hosts"],
        })
    members_table = mo.ui.table(pl.DataFrame(_people), selection=None, show_data_types=False, show_column_summaries=False, pagination=False)
    _hosts = []
    for _host in planning.get("host_rankings", []):
        _hosts.append({
            "Possible host": _host["host_name"],
            "Mean distance (km)": round(_host["mean_distance_km"], 2),
            "Longest distance (km)": round(_host["longest_distance_km"], 2),
        })
    hosts_table = mo.md("Choose an available host to compare locations.")
    if _hosts:
        hosts_table = mo.ui.table(pl.DataFrame(_hosts), selection=None, show_data_types=False, show_column_summaries=False, pagination=False)
    return hosts_table, members_table


@app.cell
def _(
    ai_request, ai_review_panel, checks_panel, comparison_table, get_notice,
    get_tab, hosts_table, map_panel, members_table, mo, plan_picker,
    planning_form, recommend_button, recommendation_panel, selected_card,
    set_tab, vote_form, votes_chart,
):
    _plan_tab = mo.vstack([
        mo.Html('<div class="p2p-section">Your night, on one map</div>'),
        mo.md("Purple dots are venues. Teal dots are friends' example meeting points. Orange is the pre; the purple pin is the selected venue."),
        map_panel, plan_picker, selected_card,
        mo.Html('<p class="p2p-small">Distances are straight-line kilometres, not travel times or walking routes. Meeting points are fictional examples, not live locations or private homes.</p>'),
        mo.accordion({"Change friends, hosts and venue filters": planning_form}),
        mo.Html('<div class="p2p-section">Tell us your kind of night</div>'),
        mo.md("For example: a pub within 2 km, or a nightclub near the pre. Review the AI's interpretation before applying it."),
        ai_request, ai_review_panel, recommend_button, recommendation_panel,
        mo.Html('<p class="p2p-small">The AI receives your request and, for a suggestion, the three venue options with example host names and calculated distances. Avoid entering personal addresses.</p>'),
    ], gap=1.2)
    _group_tab = mo.vstack([
        mo.Html('<div class="p2p-section">Get the group on board</div>'),
        mo.Html('<div class="p2p-info">One-device group demo: choose a friend below to record their vote. This is not a shared live chat. Votes and plan changes last for this session.</div>'),
        members_table,
        mo.Html('<div class="p2p-section">Where should the pre be?</div>'),
        mo.md("Among attending volunteers, choose the host with the lowest average distance from the group. The host's own journey is zero."),
        hosts_table,
        mo.Html('<div class="p2p-section">Choose together</div>'),
        comparison_table, vote_form, votes_chart,
        mo.md("One vote per friend. Saving another choice replaces that vote. Updating the plan filters clears this group's previous votes."),
        mo.accordion({"Check the numbers": checks_panel}),
    ], gap=1.2)
    main_tabs = mo.ui.tabs({"Plan & Map": _plan_tab, "Group": _group_tab}, value=get_tab(), on_change=set_tab)
    mo.vstack([mo.callout(get_notice(), kind="info"), main_tabs])
    return (main_tabs,)


@app.cell(hide_code=True)
def _(ask, metadata, mo):
    _count = ask("SELECT count(*) AS n FROM venues")["n"][0]
    _download_date = metadata["downloaded_at_utc"][:10]
    mo.Html(f"""
    <div class="p2p-footer">
      {_count} named Boston venues · OpenStreetMap snapshot downloaded {_download_date}.
      Names and listings may change. Opening hours, prices and tickets are not verified live.<br>
      Map/data: © <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener noreferrer">OpenStreetMap contributors</a>;
      Pre2Party is a student prototype.<br>
      Next: private groups, live chat, shared rides, shopping lists, tickets and Madrid.
    </div>
    """)
    return


if __name__ == "__main__":
    app.run()
