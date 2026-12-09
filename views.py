from html import escape

from map_view import safe_link


def header_html(css):
    return "<style>" + css + "</style>" + """
    <header class="p2p-topbar">
      <div class="p2p-brand">Pre2Party<span class="p2p-brand-dot">.</span></div>
      <div class="p2p-topbar-meta">
        <span class="p2p-city">Boston</span>
        <span class="p2p-demo">Session demo</span>
      </div>
    </header>
    """


def heading_html(group_name, subtitle):
    return f"""
    <div class="p2p-heading">
      <h2>{escape(str(group_name))}</h2>
      <p>{escape(str(subtitle))}</p>
    </div>
    """


def venue_links_html(website, source):
    links = []
    website = safe_link(website)
    if website:
        links.append('<a href="' + escape(website, quote=True) + '" target="_blank" rel="noopener noreferrer">Website ↗</a>')
    source = safe_link(source)
    if source:
        links.append('<a href="' + escape(source, quote=True) + '" target="_blank" rel="noopener noreferrer">Source ↗</a>')
    return '<div class="p2p-links">' + "".join(links) + "</div>"


def plan_html(plan, settings):
    links = venue_links_html(plan["website"], plan["osm_url"])
    return f"""
    <div class="p2p-selected-plan">
      <div class="p2p-eyebrow">Current plan</div>
      <h3>{escape(str(plan['host_name']))}'s pre <span class="p2p-arrow">→</span> {escape(str(plan['venue_name']))}</h3>
      <p>{escape(str(plan['meeting_area']))} · example meeting point</p>
      <p class="p2p-plan-details">{len(settings['attendees'])} friends · {plan['host_distance_km']:.2f} km average to the pre · {plan['venue_distance_km']:.2f} km from pre to venue</p>
      {links}
    </div>
    """


def venue_list_html(plan_rows, selected_plan_id):
    cards = []
    for plan in plan_rows.to_dicts()[:3]:
        selected_class = ""
        selected_label = ""
        if plan["plan_id"] == selected_plan_id:
            selected_class = " p2p-venue-selected"
            selected_label = '<span class="p2p-on-map">On map</span>'
        links = venue_links_html(plan["website"], plan["osm_url"])
        cards.append(f"""
        <article class="p2p-venue-card{selected_class}">
          <div class="p2p-venue-top"><span class="p2p-option">{escape(str(plan['title']))}</span>{selected_label}</div>
          <h3>{escape(str(plan['venue_name']))}</h3>
          <p>{escape(str(plan['category']).title())} · {plan['venue_distance_km']:.2f} km from pre</p>
          {links}
        </article>
        """)
    if not cards:
        return '<div class="p2p-empty-panel">No venues match these filters. Try a wider distance or another venue type.</div>'
    return '<div class="p2p-venue-grid">' + "".join(cards) + "</div>"


def chat_html(messages, current_user_id):
    rows = []
    for message in messages:
        own_class = ""
        if message["user_id"] == current_user_id:
            own_class = " p2p-message-own"
        rows.append(f"""
        <div class="p2p-message-row{own_class}">
          <div class="p2p-message-bubble">
            <div class="p2p-message-name">{escape(str(message['name']))}</div>
            <div class="p2p-message-body">{escape(str(message['body']))}</div>
          </div>
        </div>
        """)
    if not rows:
        rows.append('<div class="p2p-chat-empty">No messages yet. Start the plan.</div>')
    return '<div class="p2p-chat" role="log" aria-label="Group messages" aria-live="polite">' + "".join(rows) + "</div>"


def footer_html(count, date):
    return f"""
    <footer class="p2p-footer">
      <p>{escape(str(count))} Boston venues · snapshot {escape(str(date))} · © <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener noreferrer">OpenStreetMap contributors</a></p>
      <p>Check venue websites for current events, prices and entry details. Changes stay in this demo session.</p>
    </footer>
    """
