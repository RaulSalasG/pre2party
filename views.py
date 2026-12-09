"""Safe HTML components for the Pre2Party Marimo interface.

Visual changes live here and in assets/style.css. All data-driven text is
escaped and external links are checked; the DuckDB and AI logic is unchanged.
"""

from html import escape
from pathlib import Path

from map_view import safe_link

_CSS = (Path(__file__).resolve().parent / "assets" / "style.css").read_text(encoding="utf-8")


def styled_html(fragment):
    # Marimo may isolate HTML output blocks; include the same shared rules.
    return "<style>" + _CSS + "</style>" + fragment


def header_html(css=None):
    css = css if css is not None else _CSS
    return "<style>" + css + "</style>" + """
    <header class="p2p-topbar" aria-label="Pre2Party">
      <div class="p2p-brand-lockup">
        <span class="p2p-logo" aria-hidden="true">✦</span>
        <div><div class="p2p-brand">Pre<span>2</span>Party<span class="p2p-brand-dot">.</span></div>
        <div class="p2p-brand-tagline">MAKE TONIGHT HAPPEN</div></div>
      </div>
      <div class="p2p-topbar-meta">
        <span class="p2p-city">⌖ &nbsp;BOSTON, MA</span>
        <span class="p2p-demo" title="Interactive course prototype">COURSE PROTOTYPE</span>
      </div>
    </header>
    """


def hero_html(group_name):
    return styled_html(f"""
    <section class="p2p-hero">
      <div class="p2p-hero-copy">
        <div class="p2p-hero-kicker"><span class="p2p-status-dot"></span> PLAN TOGETHER. GO OUT BETTER.</div>
        <h1>Your night. <span>Together.</span></h1>
        <p>Explore Boston, agree on the pre-party, and pick your next stop as a group.</p>
        <div class="p2p-hero-chip"><span aria-hidden="true">✧</span> Planning for <strong>{escape(str(group_name))}</strong></div>
      </div>
      <div class="p2p-skyline" aria-hidden="true"><span></span><span></span><span></span><span></span><span></span><span></span><span></span><span></span><span></span></div>
    </section>
    """)


def heading_html(group_name, subtitle):
    return styled_html(f"""
    <div class="p2p-heading">
      <div class="p2p-heading-kicker">YOUR NIGHT, TOGETHER</div>
      <h2>{escape(str(group_name))}</h2>
      <p>{escape(str(subtitle))}</p>
    </div>
    """)


def section_html(title, description="", label=""):
    caption = '<span class="p2p-section-label">' + escape(label) + '</span>' if label else ""
    desc = '<p>' + escape(description) + '</p>' if description else ""
    return styled_html(f"""
    <div class="p2p-section-heading">
      <div class="p2p-section-title"><span class="p2p-section-spark" aria-hidden="true">✦</span>
      <div><div class="p2p-section-headline"><h3>{escape(title)}</h3>{caption}</div>{desc}</div></div>
    </div>
    """)


def venue_links_html(website, source):
    links = []
    website = safe_link(website)
    if website:
        links.append('<a href="' + escape(website, quote=True) + '" target="_blank" rel="noopener noreferrer">Website ↗</a>')
    source = safe_link(source)
    if source:
        links.append('<a href="' + escape(source, quote=True) + '" target="_blank" rel="noopener noreferrer">OSM record ↗</a>')
    return '<div class="p2p-links">' + "".join(links) + "</div>"


def plan_html(plan, settings):
    if not plan:
        return styled_html('<div class="p2p-selected-plan"><h3>Nothing matched this search</h3><p>Try a different venue type or a larger radius.</p></div>')
    links = venue_links_html(plan["website"], plan["osm_url"])
    return styled_html(f"""
    <aside class="p2p-selected-plan">
      <div class="p2p-selection-icon" aria-hidden="true">⌖</div>
      <div class="p2p-eyebrow">SUGGESTED PRE-PARTY</div>
      <h3>{escape(str(plan['host_name']))}'s meeting point</h3>
      <p class="p2p-plan-venue">Then head to <strong>{escape(str(plan['venue_name']))}</strong></p>
      <p>{escape(str(plan['meeting_area']))} · example location</p>
      <div class="p2p-metrics">
        <div><strong>{len(settings['attendees'])}</strong><span>friends</span></div>
        <div><strong>{plan['host_distance_km']:.2f} km</strong><span>average to pre</span></div>
        <div><strong>{plan['venue_distance_km']:.2f} km</strong><span>pre to venue</span></div>
      </div>
      <div class="p2p-fact">Distances are straight-line estimates; no live locations are used.</div>
      {links}
    </aside>
    """)


def map_stats_html(category, radius, count):
    kind = "all venue types" if category == "any" else category + "s"
    return styled_html(f"""
    <div class="p2p-map-stats" role="status">
      <span><span class="p2p-status-dot" aria-hidden="true"></span><strong>{count}</strong> matching places</span>
      <span><strong>{escape(kind.title())}</strong> selected</span>
      <span><strong>{radius:g} km</strong> maximum from the pre</span>
    </div>
    """)


def venue_list_html(plan_rows, selected_plan_id):
    cards = []
    for index, plan in enumerate(plan_rows.to_dicts()[:3]):
        selected_class = ""
        selected_label = ""
        if plan["plan_id"] == selected_plan_id:
            selected_class = " p2p-venue-selected"
            selected_label = '<span class="p2p-on-map">Selected</span>'
        links = venue_links_html(plan.get("website"), plan.get("osm_url"))
        # Decorative gradient only. No invented venue photography or amenities.
        cards.append(f"""
        <article class="p2p-venue-card{selected_class}">
          <div class="p2p-venue-art p2p-art-{index % 3}" aria-hidden="true">
            <span class="p2p-art-orb"></span><span class="p2p-art-icon">✧</span>
            <span class="p2p-art-label">BOSTON AFTER DARK</span>
          </div>
          <div class="p2p-venue-content">
            <div class="p2p-venue-top"><span class="p2p-option">{escape(str(plan['title']))}</span>{selected_label}</div>
            <h3>{escape(str(plan['venue_name']))}</h3>
            <p><span class="p2p-type-tag">{escape(str(plan['category']).title())}</span>
                <span>⌖ {plan['venue_distance_km']:.2f} km from the pre</span></p>
            {links}
          </div>
        </article>
        """)
    if not cards:
        return styled_html('<div class="p2p-empty-panel">No matching places yet. Try a different venue type or increase the distance.</div>')
    return styled_html('<div class="p2p-venue-grid">' + "".join(cards) + "</div>")



def venue_card_html(plan, index, selected_venue_id):
    """One card for a native interactive 'Show on map' button below it.

    The card displays factual venue data only. Marimo handles the click.
    """
    selected = plan["venue_id"] == selected_venue_id
    selected_class = " p2p-venue-selected" if selected else ""
    selected_label = '<span class="p2p-on-map">Selected on map</span>' if selected else ""
    links = venue_links_html(plan.get("website"), plan.get("osm_url"))
    return f"""
    <article class="p2p-venue-card p2p-venue-interactive{selected_class}">
      <div class="p2p-venue-art p2p-art-{index % 3}" aria-hidden="true">
        <span class="p2p-art-orb"></span><span class="p2p-art-icon">{index + 1}</span>
        <span class="p2p-art-label">OPTION {index + 1} · BOSTON</span>
      </div>
      <div class="p2p-venue-content">
        <div class="p2p-venue-top"><span class="p2p-option">{escape(str(plan['title']))}</span>{selected_label}</div>
        <h3>{escape(str(plan['venue_name']))}</h3>
        <p><span class="p2p-type-tag">{escape(str(plan['category']).title())}</span>
        <span>⌖ {float(plan['venue_distance_km']):.2f} km from the pre</span></p>
        {links}
      </div>
    </article>
    """

def chat_html(messages, current_user_id):
    """A one-device demo conversation. Messages are HTML-escaped."""
    rows = []
    for message in messages:
        name = str(message["name"])
        own = message["user_id"] == current_user_id
        class_name = " p2p-message-own" if own else ""
        author = "You · " + name if own else name
        initial = escape(name[:1].upper()) if name else "?"
        avatar = "" if own else f'<span class="p2p-avatar" aria-hidden="true">{initial}</span>'
        rows.append(f"""
        <div class="p2p-message-row{class_name}">
          {avatar}<div class="p2p-message-bubble">
            <div class="p2p-message-name">{escape(author)}</div>
            <div class="p2p-message-body">{escape(str(message['body']))}</div>
          </div>
        </div>
        """)
    if not rows:
        rows.append('''<div class="p2p-chat-empty"><span class="p2p-chat-empty-icon">✦</span><strong>Your group chat starts here</strong><span>Choose a demo member above, then send the first message.</span></div>''')
    return styled_html('''
    <div class="p2p-chat-frame p2p-wa-history">
      <div class="p2p-chat-topline"><strong>CONVERSATION</strong><span>ONE-DEVICE DEMO</span></div>
      <div class="p2p-chat" role="log" aria-label="Group conversation" aria-live="polite">''' + "".join(rows) + "</div></div>")


def vote_results_html(plan_rows, vote_counts):
    """Readable bars at zero votes, with amounts checked against SQL."""
    rows = plan_rows.to_dicts()
    if not rows:
        return styled_html('<div class="p2p-empty-panel">No options to vote on. Try changing the filters on the Map tab.</div>')
    totals = [int(vote_counts.get(row["plan_id"], 0)) for row in rows]
    maximum = max([1] + totals)
    total = sum(totals)
    leaders = set()
    if total:
        leaders = {row["plan_id"] for row in rows if int(vote_counts.get(row["plan_id"], 0)) == max(totals)}
    bars = []
    for row in rows:
        count = int(vote_counts.get(row["plan_id"], 0))
        percent = int(100 * count / maximum)
        share = round(100 * count / total) if total else 0
        lead = '<span class="p2p-leading">Leading</span>' if row["plan_id"] in leaders else ""
        label = escape(str(row["title"]))
        venue = escape(str(row["venue_name"]))
        plural = "vote" if count == 1 else "votes"
        bars.append(f'''
        <div class="p2p-result">
          <div class="p2p-result-top">
            <div class="p2p-result-name"><span class="p2p-result-index">{label}</span><strong title="{escape(str(row['venue_name']), quote=True)}">{venue}</strong>{lead}</div>
            <span class="p2p-result-count">{count} {plural} · {share}%</span>
          </div>
          <div class="p2p-result-track" role="progressbar" aria-label="{label}: {venue}" aria-valuemin="0" aria-valuemax="{maximum}" aria-valuenow="{count}">
            <div class="p2p-result-fill" style="width: {percent}%;"></div>
          </div>
        </div>
        ''')
    summary = 'Nobody has voted yet. Be the first!' if total == 0 else f'{total} vote' + ('' if total == 1 else 's') + ' so far · one per member'
    return styled_html('''
    <div class="p2p-results" aria-label="Voting results">
      <div class="p2p-results-heading"><strong>LIVE VOTE RESULTS</strong><span>''' + escape(summary) + '''</span></div>''' + "".join(bars) + "</div>")


def ai_status_html(available):
    if available:
        return styled_html('''<div class="p2p-ai-ready"><span class="p2p-ready-dot"></span>AI is ready · interpret your last message and review the suggestions before applying.</div>''')
    return styled_html('''<div class="p2p-ai-off"><strong>AI is optional in this demo.</strong><span>The map, chat and votes work without a key. Add your class OpenRouter key in a private <code>.env</code> file to enable AI.</span></div>''')


def footer_html(count, date):
    return styled_html(f"""
    <footer class="p2p-footer">
      <div class="p2p-footer-brand">Pre2Party<span>.</span></div>
      <p>{escape(str(count))} Boston venues · snapshot {escape(str(date))} · © <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener noreferrer">OpenStreetMap contributors</a></p>
      <p>Events, ticket prices and current opening hours are not verified. Example meeting points and single-session chat.</p>
    </footer>
    """)


def group_sidebar_html(group_name, members, current_user_id):
    """WhatsApp-style group information, not a second map or extra features."""
    members_html = []
    for member in members:
        name = escape(str(member["name"]))
        initial = escape(str(member["name"])[:1].upper())
        selected = " p2p-wa-member-selected" if member["user_id"] == current_user_id else ""
        you = ' <span class="p2p-wa-you">writing as</span>' if selected else ""
        members_html.append(
            f'<div class="p2p-wa-member{selected}"><span class="p2p-wa-avatar">{initial}</span>'
            f'<span class="p2p-wa-member-label">{name}{you}</span></div>'
        )
    return styled_html(f"""
    <aside class="p2p-wa-side" aria-label="Group information">
      <div class="p2p-wa-side-top"><span class="p2p-wa-side-icon">✦</span>
        <div><div class="p2p-wa-side-caption">YOUR GROUP</div>
        <h2>{escape(str(group_name))}</h2><p>Boston · demo conversation</p></div></div>
      <div class="p2p-wa-side-section">MEMBERS <span>{len(members)}</span></div>
      <div class="p2p-wa-members">{''.join(members_html)}</div>
      <div class="p2p-wa-side-bottom"><strong>One-device prototype</strong>
      <p>Choose a demo member in the chat to send messages or votes as that person. Changes last until the app restarts.</p>
      <p>To change venues or the meeting point, open <strong>Map</strong>.</p></div>
    </aside>
    """)


def conversation_header_html(group_name, number_of_members):
    initial = escape(str(group_name)[:1].upper())
    return styled_html(f"""
    <div class="p2p-wa-head" role="banner">
      <span class="p2p-wa-group-icon" aria-hidden="true">{initial}</span>
      <div class="p2p-wa-head-details"><strong>{escape(str(group_name))}</strong>
      <span>{number_of_members} demo members · Send messages and plan together</span></div>
      <span class="p2p-wa-head-badge">SESSION DEMO</span>
    </div>
    """)


def poll_message_html(plan_rows, vote_counts):
    """A poll sent to the group, with SQL-backed progress bars."""
    plans = plan_rows.to_dicts()
    if not plans:
        content = '<p class="p2p-wa-poll-empty">No proposals yet. Set the filters in Map to create a poll.</p>'
        total = 0
    else:
        total = sum(int(vote_counts.get(plan["plan_id"], 0)) for plan in plans)
        pieces = []
        for plan in plans:
            count = int(vote_counts.get(plan["plan_id"], 0))
            percent = round(100 * count / total) if total else 0
            name = escape(str(plan["venue_name"]))
            venue_type = escape(str(plan["category"]).title())
            distance = float(plan["venue_distance_km"])
            pieces.append(f'''<div class="p2p-wa-poll-option">
                <div class="p2p-wa-poll-option-head"><strong>{name}</strong>
                  <span>{count} {'vote' if count == 1 else 'votes'} · {percent}%</span></div>
                <div class="p2p-wa-poll-option-info">{venue_type} · {distance:.2f} km from pre</div>
                <div class="p2p-wa-poll-track" role="progressbar" aria-label="{name}: {count} votes"
                  aria-valuemin="0" aria-valuemax="100" aria-valuenow="{percent}">
                  <div class="p2p-wa-poll-fill" style="width:{percent}%"></div>
                </div></div>''')
        content = "".join(pieces)
    return styled_html(f'''
    <section class="p2p-wa-poll" aria-label="Group poll">
      <div class="p2p-wa-system-author"><span class="p2p-wa-bot-icon">▥</span>
        <strong>Group poll</strong><span class="p2p-wa-system-tag">LIVE VOTE</span></div>
      <div class="p2p-wa-poll-body"><h3>Where should we go tonight?</h3>
        <p>Vote for one of the three real venues in your shortlist. You can change your vote.</p>
        {content}
        <div class="p2p-wa-poll-footer">{total} {'vote' if total == 1 else 'votes'} · One vote per person · New filters reset the poll</div>
      </div>
    </section>''')


def ai_message_html(available, ai_result, recommendation_result, recommended_venue="", applied=False):
    """Show only verified AI replies. All model text is escaped."""
    if not available:
        body = '<p>AI is unavailable until you add your private class key. Messaging and voting still work.</p>'
    elif not ai_result:
        body = '<p>Send a message like <strong>We want a pub within 2 km</strong>, then ask me to interpret it.</p>'
    elif not ai_result.get("ok"):
        body = '<p>' + escape(str(ai_result.get("message", "Could not understand that request."))) + '</p>'
    else:
        values = ai_result["values"]
        category = escape(str(values.get("venue_type", "any")))
        distance = values.get("max_distance_km")
        distance_label = f'{float(distance):g} km' if distance is not None else 'unchanged'
        body = ('<p><strong>I understood your preferences:</strong></p>'
                f'<div class="p2p-wa-ai-pills"><span>Venue: {category}</span>'
                f'<span>Maximum distance: {escape(distance_label)}</span></div>')
        if values.get("unsupported_preferences"):
            unsupported = escape(', '.join(str(x) for x in values["unsupported_preferences"]))
            body += f'<p class="p2p-wa-ai-warning">Not in our dataset: {unsupported}</p>'
        if values.get("needs_clarification"):
            body += '<p>Could you clarify what kind of place you prefer?</p>'
        elif applied:
            body += '<p class="p2p-wa-ai-applied">✓ Reviewed filters applied to the map and venue shortlist.</p>'
        else:
            body += '<p>Review the interpretation before applying it.</p>'
        body += f'<div class="p2p-wa-ai-tokens">Request: {int(ai_result.get("input_tokens", 0))} input / {int(ai_result.get("output_tokens", 0))} output tokens</div>'
    if recommendation_result:
        if recommendation_result.get("ok"):
            message = escape(str(recommendation_result["values"].get("explanation", "")))
            selected = escape(str(recommended_venue))
            body += (f'<div class="p2p-wa-ai-recommend"><div>✦ MY SUGGESTION</div>'
                     f'<strong>{selected}</strong><p>{message}</p>'
                     '<span>Only venues from the current shortlist are considered.</span></div>')
        else:
            body += '<p class="p2p-wa-ai-warning">' + escape(str(recommendation_result.get("message", "No suggestion available."))) + '</p>'
    return styled_html(f'''
    <section class="p2p-wa-assistant" aria-label="AI assistant message">
      <div class="p2p-wa-system-author"><span class="p2p-wa-bot-icon">✧</span>
        <strong>Pre2Party AI</strong><span class="p2p-wa-system-tag">ASSISTANT</span></div>
      <div class="p2p-wa-assistant-body">{body}</div>
    </section>''')


def compose_hint_html(current_user_name):
    return styled_html(f'''
    <div class="p2p-wa-compose-hint">Message
      <span>Sending as <strong>{escape(str(current_user_name))}</strong></span>
    </div>''')
