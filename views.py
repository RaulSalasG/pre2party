"""Small, escaped HTML components for the Pre2Party Marimo app.

All data-driven values are escaped. Each component includes its own CSS because
Marimo can render separate mo.Html elements in different style scopes.
"""

from html import escape
from pathlib import Path

from map_view import safe_link


_CSS = (Path(__file__).resolve().parent / "assets" / "style.css").read_text(encoding="utf-8")


def styled_html(fragment):
    """Keep visual styles next to the HTML element they belong to."""
    return "<style>" + _CSS + "</style>" + fragment


def header_html(css=None):
    css = css if css is not None else _CSS
    return "<style>" + css + "</style>" + """
    <header class="p2p-topbar">
      <div class="p2p-brand">Pre2Party<span class="p2p-brand-dot">.</span></div>
      <div class="p2p-topbar-meta">
        <span class="p2p-city">BOSTON</span>
        <span class="p2p-demo">Interactive course prototype</span>
      </div>
    </header>
    """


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
      <div class="p2p-section-headline"><h3>{escape(title)}</h3>{caption}</div>
      {desc}
    </div>
    """)


def venue_links_html(website, source):
    links = []
    website = safe_link(website)
    if website:
        links.append('<a href="' + escape(website, quote=True) + '" target="_blank" rel="noopener noreferrer">Website ↗</a>')
    source = safe_link(source)
    if source:
        links.append('<a href="' + escape(source, quote=True) + '" target="_blank" rel="noopener noreferrer">Map source ↗</a>')
    return '<div class="p2p-links">' + "".join(links) + "</div>"


def plan_html(plan, settings):
    links = venue_links_html(plan["website"], plan["osm_url"])
    return styled_html(f"""
    <div class="p2p-selected-plan">
      <div class="p2p-eyebrow">Your selected plan</div>
      <h3>{escape(str(plan['host_name']))}'s pre <span class="p2p-arrow">→</span> {escape(str(plan['venue_name']))}</h3>
      <p>{escape(str(plan['meeting_area']))} · example meeting point</p>
      <p class="p2p-plan-details">{len(settings['attendees'])} friends · {plan['host_distance_km']:.2f} km average to the pre · {plan['venue_distance_km']:.2f} km from pre to venue</p>
      {links}
    </div>
    """)


def venue_list_html(plan_rows, selected_plan_id):
    cards = []
    for plan in plan_rows.to_dicts()[:3]:
        selected_class = ""
        selected_label = ""
        if plan["plan_id"] == selected_plan_id:
            selected_class = " p2p-venue-selected"
            selected_label = '<span class="p2p-on-map">Selected</span>'
        links = venue_links_html(plan["website"], plan["osm_url"])
        cards.append(f"""
        <article class="p2p-venue-card{selected_class}">
          <div class="p2p-venue-top"><span class="p2p-option">{escape(str(plan['title']))}</span>{selected_label}</div>
          <h3>{escape(str(plan['venue_name']))}</h3>
          <p>{escape(str(plan['category']).title())} · {plan['venue_distance_km']:.2f} km from the pre</p>
          {links}
        </article>
        """)
    if not cards:
        return styled_html('<div class="p2p-empty-panel">No matching places yet. Try a different venue type or increase the distance.</div>')
    return styled_html('<div class="p2p-venue-grid">' + "".join(cards) + "</div>")


def chat_html(messages, current_user_id):
    """Show an easy-to-read single-session chat, with escaped user messages."""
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
          {avatar}
          <div class="p2p-message-bubble">
            <div class="p2p-message-name">{escape(author)}</div>
            <div class="p2p-message-body">{escape(str(message['body']))}</div>
          </div>
        </div>
        """)
    if not rows:
        rows.append('''<div class="p2p-chat-empty"><span class="p2p-chat-empty-icon">✉</span><strong>Your group chat starts here</strong><span>Pick a demo member below and send the first message.</span></div>''')
    return styled_html('''
    <div class="p2p-chat-frame">
      <div class="p2p-chat-topline"><strong>Conversation</strong><span>SESSION DEMO</span></div>
      <div class="p2p-chat" role="log" aria-label="Group conversation" aria-live="polite">''' + "".join(rows) + "</div></div>")


def vote_results_html(plan_rows, vote_counts):
    """A compact horizontal vote graphic with labels visible at zero votes.

    Bar widths reflect the number of votes; the minimum scale is one vote so an
    all-zero result still shows three labelled options instead of an empty plot.
    """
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
        lead = '<span class="p2p-leading">Leading</span>' if row["plan_id"] in leaders else ""
        label = escape(str(row["title"]))
        venue = escape(str(row["venue_name"]))
        plural = "vote" if count == 1 else "votes"
        bars.append(f'''
        <div class="p2p-result">
          <div class="p2p-result-top">
            <div class="p2p-result-name"><span class="p2p-result-index">{label}</span><strong title="{escape(str(row['venue_name']), quote=True)}">{venue}</strong>{lead}</div>
            <span class="p2p-result-count">{count} {plural}</span>
          </div>
          <div class="p2p-result-track" role="progressbar" aria-label="{label}: {venue}" aria-valuemin="0" aria-valuemax="{maximum}" aria-valuenow="{count}">
            <div class="p2p-result-fill" style="width: {percent}%;"></div>
          </div>
        </div>
        ''')
    summary = 'Nobody has voted yet. Be the first!' if total == 0 else f'{total} vote' + ('' if total == 1 else 's') + ' so far · one per member'
    return styled_html('''
    <div class="p2p-results" aria-label="Voting results">
      <div class="p2p-results-heading"><strong>Live vote results</strong><span>''' + escape(summary) + '''</span></div>''' + "".join(bars) + "</div>")


def ai_status_html(available):
    if available:
        return styled_html('''<div class="p2p-ai-ready"><span class="p2p-ready-dot"></span>AI is ready. Send a message with your preferences, then request a suggestion.</div>''')
    return styled_html('''<div class="p2p-ai-off"><strong>AI is optional in this demo.</strong><span>Chat, the map and votes work without a key. To enable AI, add your class OpenRouter key in a local <code>.env</code> file and restart.</span></div>''')


def footer_html(count, date):
    return styled_html(f"""
    <footer class="p2p-footer">
      <p>{escape(str(count))} Boston venues · snapshot {escape(str(date))} · © <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener noreferrer">OpenStreetMap contributors</a></p>
      <p>Verify events, prices and entry details with the venue. This is a one-device demonstration, not live group chat.</p>
    </footer>
    """)
