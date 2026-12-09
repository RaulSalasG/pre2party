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
        rows.append('''<div class="p2p-chat-empty"><span class="p2p-chat-empty-icon">✦</span><strong>Your group chat starts here</strong><span>Pick a demo member below and send the first message.</span></div>''')
    return styled_html('''
    <div class="p2p-chat-frame">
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
