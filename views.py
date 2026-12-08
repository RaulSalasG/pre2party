from html import escape

from map_view import safe_link


def header_html(css):
    return "<style>" + css + "</style>" + """
    <div class="p2p-hero">
      <div class="p2p-kicker">Boston · A night worth getting together for</div>
      <h1>Pre2Party<span style="color:#b89ae9">.</span></h1>
      <p>Find the pre. Pick the place. Get everyone on the same plan.</p>
    </div>
    """


def plan_html(plan, settings):
    website = safe_link(plan["website"])
    links = '<a href="' + escape(plan["osm_url"], quote=True) + '" target="_blank" rel="noopener noreferrer">View source ↗</a>'
    if website:
        links = '<a href="' + escape(website, quote=True) + '" target="_blank" rel="noopener noreferrer">Visit venue website ↗</a> · ' + links
    return f"""
    <div class="p2p-card">
      <span class="p2p-badge">{escape(plan['category'].upper())}</span>
      <h3>{escape(plan['host_name'])}'s pre → {escape(plan['venue_name'])}</h3>
      <p>{escape(plan['meeting_area'])} · fictional host location</p>
      <p>{escape(plan['address'] or 'Street address not listed')}</p>
      <div class="p2p-stat-row">
        <div class="p2p-stat"><strong>{len(settings['attendees'])}</strong><span>friends joining</span></div>
        <div class="p2p-stat"><strong>{plan['host_distance_km']:.2f}</strong><span>mean km to the pre</span></div>
        <div class="p2p-stat"><strong>{plan['venue_distance_km']:.2f}</strong><span>km from pre to venue</span></div>
      </div>
      <p>{links}</p>
      <p>Check the venue website for current events, prices and entry requirements.</p>
    </div>
    """


def footer_html(count, date):
    return f"""
    <div class="p2p-footer">
      {count} named Boston venues · OpenStreetMap snapshot downloaded {escape(date)}.
      Names and listings may change. Opening hours, prices and tickets are not verified live.<br>
      Map/data: © <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener noreferrer">OpenStreetMap contributors</a>;
      Pre2Party is a student prototype.<br>
      Next: private groups, live chat, shared rides, shopping lists, tickets and Madrid.
    </div>
    """
