from html import escape
import json
from math import isfinite
from urllib.parse import urlencode, urlsplit

import folium


def safe_link(url):
    if not isinstance(url, str):
        return ""
    try:
        parsed = urlsplit(url.strip())
    except ValueError:
        return ""
    if parsed.scheme not in ["http", "https"] or not parsed.hostname:
        return ""
    return url.strip()


def directions_url(latitude, longitude):
    """Google Maps directions to a real venue (origin is chosen by the visitor)."""
    try:
        lat = float(latitude)
        lon = float(longitude)
    except (ValueError, TypeError, OverflowError):
        return ""
    if not (isfinite(lat) and isfinite(lon) and -90 <= lat <= 90 and -180 <= lon <= 180):
        return ""
    return "https://www.google.com/maps/dir/?" + urlencode({
        "api": "1", "destination": f"{lat:.7f},{lon:.7f}"
    })


def venue_popup(venue):
    content = "<strong>" + escape(venue["name"]) + "</strong><br>"
    content += escape(venue["category"].title()) + "<br>"
    if venue.get("address"):
        content += escape(venue["address"]) + "<br>"
    directions = directions_url(venue.get("latitude"), venue.get("longitude"))
    if directions:
        content += ('<a href="' + escape(directions, quote=True) +
                    '" target="_blank" rel="noopener noreferrer">Get directions ↗</a><br>')
    website = safe_link(venue.get("website"))
    if website:
        content += ('<a href="' + escape(website, quote=True) +
                    '" target="_blank" rel="noopener noreferrer" title="Opens the venue website (entry prices may not be listed)">Visit website ↗</a><br>')
    content += '<a href="' + escape(venue["osm_url"], quote=True) + '" target="_blank" rel="noopener noreferrer">OpenStreetMap record</a>'
    return content


def make_map(venues, members, selected_plan, attendee_ids, radius_km=None, compared_plans=None, interactive=False):
    map_object = folium.Map(
        location=[42.3505, -71.0705], zoom_start=13,
        tiles="OpenStreetMap", control_scale=True, height=470,
        prefer_canvas=True, scroll_wheel_zoom=False,
    )
    # OpenStreetMap's standard tiles need no API key. Darken only the tile images;
    # our colored venue and meeting-point markers remain readable.
    map_object.get_root().header.add_child(folium.Element("""
    <style>
    .leaflet-tile-pane .leaflet-tile {filter: grayscale(.85) invert(.9) hue-rotate(175deg) brightness(.78) contrast(1.05);}
    </style>
    """))
    locations = []
    selection_markers = []
    selected_line = None
    comparisons = compared_plans or []
    compared_ids = {plan["venue_id"] for plan in comparisons}
    for venue in venues.to_dicts():
        if venue.get("venue_id") in compared_ids:
            continue  # The three numbered markers are rendered separately below.
        folium.CircleMarker(
            location=[venue["latitude"], venue["longitude"]],
            radius=4, color="#b68efc", fill_color="#b68efc", weight=1, fill=True, fill_opacity=0.7,
            tooltip=escape(venue["name"]), popup=folium.Popup(venue_popup(venue), max_width=260),
        ).add_to(map_object)
    for member in members.to_dicts():
        if member["user_id"] in attendee_ids:
            point = [member["latitude"], member["longitude"]]
            locations.append(point)
            folium.CircleMarker(
                location=point, radius=7, color="#50d8d1", weight=2, fill=True,
                fill_color="#ffffff", fill_opacity=1,
                tooltip=escape(member["name"]) + " · example meeting point",
                popup=escape(member["name"]) + "<br>" + escape(member["meeting_area"]),
            ).add_to(map_object)
    if selected_plan:
        host_point = [selected_plan["host_latitude"], selected_plan["host_longitude"]]
        venue_point = [selected_plan["latitude"], selected_plan["longitude"]]
        if radius_km is not None:
            # Filter circle is a straight-line radius, not a travel-time estimate.
            folium.Circle(
                location=host_point, radius=float(radius_km) * 1000,
                color="#c183f9", weight=1.5, fill=True,
                fill_color="#b781ff", fill_opacity=0.07,
                tooltip="Maximum venue distance from the pre",
            ).add_to(map_object)
        locations.extend([host_point, venue_point])
        folium.Marker(
            host_point, tooltip="Pre-party: " + escape(selected_plan["host_name"]),
            popup=escape(selected_plan["host_name"]) + "'s example meeting point",
            icon=folium.Icon(color="orange", icon="home", prefix="fa"),
        ).add_to(map_object)
        # Show all three shortlist venues as numbered markers. Clicking a card
        # changes which one is highlighted; it never changes the source data.
        for index, plan in enumerate(comparisons):
            is_selected = plan["venue_id"] == selected_plan["venue_id"]
            color = "#b45af7" if is_selected else "#45bdd7"
            size = 38 if is_selected else 30
            number = index + 1
            marker_html = (
                '<div style="display:grid;place-items:center;width:' + str(size) + 'px;'
                'height:' + str(size) + 'px;border-radius:50%;'
                'border:3px solid #ffffff;box-shadow:0 4px 17px #0009;'
                'background:' + color + ';color:#fff;font-size:15px;font-weight:900;">'
                + str(number) + '</div>'
            )
            pin_venue = dict(plan)
            pin_venue["name"] = plan["venue_name"]
            comparison_pin = folium.Marker(
                location=[plan["latitude"], plan["longitude"]],
                icon=folium.DivIcon(html=marker_html, icon_size=(size,size), icon_anchor=(size//2,size//2)),
                tooltip=("SELECTED · " if is_selected else "Option " + str(number) + " · ")
                        + escape(str(plan["venue_name"])),
                popup=folium.Popup(venue_popup(pin_venue), max_width=260),
                z_index_offset=600 if is_selected else 300,
            )
            comparison_pin.add_to(map_object)
            selection_markers.append(comparison_pin)
            locations.append([plan["latitude"], plan["longitude"]])
        if not comparisons:
            pin_venue = dict(selected_plan)
            pin_venue["name"] = selected_plan["venue_name"]
            folium.Marker(
                venue_point, tooltip=escape(selected_plan["venue_name"]),
                popup=folium.Popup(venue_popup(pin_venue), max_width=260),
                icon=folium.Icon(color="purple", icon="music", prefix="fa"),
            ).add_to(map_object)
        selected_line = folium.PolyLine(
            [host_point, venue_point], color="#cb86ff", weight=3, opacity=0.9,
            dash_array="7 8", tooltip="Straight-line comparison, not a walking route",
        )
        selected_line.add_to(map_object)
    if comparisons and not interactive:
        map_object.get_root().html.add_child(folium.Element('''<div style="position:fixed;bottom:24px;left:14px;z-index:999;
          border-radius:11px;background:#201631e9;color:white;padding:8px 11px;
          font:12px system-ui;box-shadow:0 3px 15px #0009;">
          <strong style="color:#eab9ff;">●</strong> Selected venue &nbsp;
          <strong style="color:#45bdd7;">●</strong> Other options &nbsp;⌂ Pre-party</div>'''))
    if locations:
        map_object.fit_bounds(locations, padding=(45, 45), max_zoom=14)
    output = map_object.get_root().render()
    if interactive:
        output = _make_clickable_explorer(output, map_object, selection_markers,
                                           selected_line, selected_plan, comparisons)
    return output


def _make_clickable_explorer(document, folium_map, markers, route, host_plan, comparisons):
    """The map AND its venue cards share one browser context.

    Native marimo controls were not reliably updating nested Folium iframes.
    Instead, each real venue card updates its Leaflet
    marker and the comparison route in place. Nothing is sent to a server.
    """
    css = """
<style>
html,body{margin:0!important;height:auto!important;min-height:0!important;background:#171420;color:#f8f3ff;
 font-family:Inter,ui-sans-serif,system-ui,-apple-system,'Segoe UI',sans-serif;}
body{box-sizing:border-box;min-height:0;padding:0 0 12px!important;display:grid;
 grid-template-columns:minmax(0,1.85fr) minmax(320px,1fr);
 grid-template-areas:"map summary" "list list";column-gap:14px;row-gap:14px;
 align-items:stretch;overflow-x:hidden;}
.leaflet-container{background:#262039!important;}
#MAP_ID{grid-area:map;width:100%!important;height:520px!important;min-height:520px;
 position:relative!important;top:auto!important;left:auto!important;
 border:1px solid #46325c;border-radius:16px;overflow:hidden;box-sizing:border-box;}
.p2p-explorer-summary{grid-area:summary;box-sizing:border-box;position:relative;
 top:auto;right:auto;min-width:0;width:auto;height:auto;min-height:520px;
 border:1px solid #4d3964;border-radius:16px;padding:24px 25px;
 background:linear-gradient(140deg,#291a42,#1c162d 72%);overflow:visible;}
.p2p-explorer-kicker{font-size:10px;text-transform:uppercase;color:#d8b3fa;letter-spacing:.13em;font-weight:800;}
.p2p-explorer-summary h2{font-size:clamp(20px,2.3vw,28px);line-height:1.22;letter-spacing:-.5px;margin:17px 0 12px;}
.p2p-explorer-summary p{font-size:13px;line-height:1.55;color:#c9bddc;margin:11px 0;}
.p2p-explorer-summary strong{color:#fff;}
.p2p-explorer-metrics{display:grid;grid-template-columns:1fr 1fr;gap:9px;margin:18px 0;
 padding:17px 0;border-top:1px solid #49345f;border-bottom:1px solid #49345f;}
.p2p-explorer-metrics strong{display:block;font-size:19px;line-height:1.3;}
.p2p-explorer-metrics span{font-size:11px;color:#bfaecc;}
.p2p-explorer-note{font-size:11px!important;color:#a998c3!important;}
.p2p-explorer-link{font-size:12px;color:#e7bcff;text-decoration:none;margin-right:12px;}
.p2p-explorer-link:hover{text-decoration:underline;}
.p2p-explorer-list{grid-area:list;position:relative;top:auto;left:auto;right:auto;min-width:0;}
.p2p-explorer-list-head{display:flex;align-items:center;justify-content:space-between;gap:14px;
 border:1px solid #46325e;border-radius:12px;background:linear-gradient(90deg,#281a3f,#1e192d);
 padding:12px 16px;margin-bottom:11px;}
.p2p-explorer-list-head h3{font-size:17px;color:#fff;margin:0 0 3px;}
.p2p-explorer-list-head p{font-size:12px;color:#b9aacc;margin:0;}
.p2p-explorer-cards{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;}
.p2p-explorer-card{background:#221a33;border:1px solid #4a375d;border-radius:15px;
 overflow:hidden;cursor:pointer;transition:border-color .15s,transform .15s,box-shadow .15s;min-width:0;}
.p2p-explorer-card:hover{border-color:#b674ec;transform:translateY(-1px);}
.p2p-explorer-card.p2p-is-selected{border-color:#c487ff;box-shadow:0 0 0 1px #b36afa80;}
.p2p-explorer-card-top{background:linear-gradient(110deg,#4c2466,#322148);padding:11px 15px;
 font-weight:850;font-size:23px;color:#d8a2ff;}
.p2p-explorer-card:nth-child(2) .p2p-explorer-card-top{background:linear-gradient(110deg,#56314d,#33203b);}
.p2p-explorer-card:nth-child(3) .p2p-explorer-card-top{background:linear-gradient(110deg,#24425b,#292041);}
.p2p-explorer-card-body{padding:10px 14px 12px;}
.p2p-explorer-card-title{display:flex;align-items:center;gap:8px;justify-content:space-between;
 font-size:16px;color:#fff;font-weight:750;overflow-wrap:anywhere;}
.p2p-explorer-card-tag{display:none;font-size:10px;background:#684087;color:#f4dcff;
 padding:4px 7px;border-radius:8px;white-space:nowrap;}
.p2p-is-selected .p2p-explorer-card-tag{display:inline-block;}
.p2p-explorer-card-meta{font-size:12px;color:#c6b8da;margin:8px 0 11px;}
.p2p-explorer-button{border:1px solid #8556a9;background:#413157;color:#fff;border-radius:8px;
 padding:9px 13px;font-weight:750;font-family:inherit;font-size:12px;cursor:pointer;min-height:36px;}
.p2p-explorer-button:hover,.p2p-explorer-button:focus-visible{background:#7446a7;outline:2px solid #c99cff;outline-offset:1px;}
.p2p-is-selected .p2p-explorer-button{background:#9251d7;}
.p2p-explorer-actions{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:7px;margin-top:9px;}
.p2p-explorer-action{display:flex;align-items:center;justify-content:center;text-align:center;
 border:1px solid #6a517f;background:#302541;color:#ead5ff;text-decoration:none;border-radius:8px;
 font-size:11px;font-weight:700;min-height:33px;line-height:1.35;padding:4px 6px;box-sizing:border-box;}
.p2p-explorer-action:hover,.p2p-explorer-action:focus-visible{background:#55406f;border-color:#ae8dca;outline:2px solid #c99cff;outline-offset:1px;}
.p2p-explorer-action-muted{opacity:.65;color:#bcaec8;border-style:dashed;cursor:default;}
.p2p-explorer-source{margin-top:8px;font-size:11px;}
.p2p-explorer-source a{color:#c0afd5;text-decoration:none;}
.p2p-explorer-source a:hover{text-decoration:underline;}
.p2p-explorer-summary-links{display:flex;gap:9px;flex-wrap:wrap;margin-top:12px;}
.p2p-explorer-summary-links .p2p-explorer-link{display:inline-flex;align-items:center;
 border:1px solid #72548d;border-radius:8px;padding:8px 10px;font-size:11px;
 color:#ead0ff;text-decoration:none;}
.p2p-explorer-summary-links .p2p-explorer-link:hover{background:#4d3566;}
.p2p-explorer-summary-links .p2p-explorer-link-muted{color:#a99bbb;border-style:dashed;}
.p2p-explorer-caption{box-sizing:border-box;font-size:11px;color:#afa1c4;
 margin:6px 0 0;padding:8px 14px 18px;line-height:1.65;overflow-wrap:break-word;}
.p2p-number-pin{display:grid;place-items:center;border:3px solid #fff;color:white;font:900 15px system-ui;
 border-radius:50%;box-shadow:0 5px 18px #000a;background:#45bdd7;}
.p2p-number-pin.selected{background:#b45af7;}
@media(max-width:770px){
 body{display:flex;flex-direction:column;gap:12px;min-height:0;padding:0 0 16px!important;}
 #MAP_ID{position:relative!important;top:auto!important;width:100%!important;
 height:300px!important;min-height:300px;flex:none;}
 .p2p-explorer-summary{position:relative;top:auto;width:100%;height:auto;min-height:0;
 margin-top:0;padding:19px 20px;}
 .p2p-explorer-summary h2{font-size:20px;margin:9px 0;}
 .p2p-explorer-metrics{margin:11px 0;padding:9px 0;}
 .p2p-explorer-list{position:relative;top:auto;margin-top:0;}
 .p2p-explorer-cards{grid-template-columns:1fr;gap:8px;}
 .p2p-explorer-card-top{padding:6px 12px;font-size:19px;}
 .p2p-explorer-card-body{padding:8px 12px;}
 .p2p-explorer-card-meta{margin:5px 0;}
 .p2p-explorer-list-head{padding:10px 12px;}
}
</style>
""".replace('MAP_ID', folium_map.get_name())

    if host_plan is None or not comparisons:
        aside = ('<aside class="p2p-explorer-summary"><div class="p2p-explorer-kicker">YOUR PLAN</div>'
                 '<h2>No venues match yet</h2><p>Change the venue type, the maximum distance, '
                 'or the friends who are attending.</p></aside>')
        body_ui = aside + '<div class="p2p-explorer-list"><div class="p2p-explorer-list-head"><h3>No places to compare</h3></div></div>'
        return document.replace('</head>', css + '</head>').replace('</body>', body_ui + '</body>')

    host_name = escape(str(host_plan['host_name']))
    meeting_area = escape(str(host_plan['meeting_area']))
    host_mean = float(host_plan['host_distance_km'])
    initial = comparisons[0]
    cards = []
    data = []
    for index, plan in enumerate(comparisons[:3]):
        name = escape(str(plan['venue_name']))
        kind = escape(str(plan['category']).title())
        distance = float(plan['venue_distance_km'])
        website = safe_link(plan.get('website'))
        osm = safe_link(plan.get('osm_url'))
        directions = directions_url(plan.get('latitude'), plan.get('longitude'))
        directions_action = ''
        if directions:
            directions_action = (f'<a class="p2p-explorer-action p2p-directions-action" '
                                 f'href="{escape(directions, quote=True)}" target="_blank" '
                                 'rel="noopener noreferrer">Get directions ↗</a>')
        else:
            directions_action = '<span class="p2p-explorer-action p2p-explorer-action-muted">Directions unavailable</span>'
        if website:
            website_action = (f'<a class="p2p-explorer-action p2p-website-action" '
                            f'href="{escape(website, quote=True)}" target="_blank" '
                            'rel="noopener noreferrer" title="Opens the venue website (entry prices may not be listed)">Visit website ↗</a>')
        else:
            website_action = '<span class="p2p-explorer-action p2p-explorer-action-muted">Website unavailable</span>'
        source_link = (f'<div class="p2p-explorer-source"><a href="{escape(osm, quote=True)}" '
                       'target="_blank" rel="noopener noreferrer">OSM record ↗</a></div>') if osm else ''
        selected = index == 0
        cards.append(f'''<article class="p2p-explorer-card{' p2p-is-selected' if selected else ''}"
          data-choice="{index}" aria-label="Venue option {index + 1}: {escape(str(plan['venue_name']), quote=True)}">
          <div class="p2p-explorer-card-top">{index + 1}</div>
          <div class="p2p-explorer-card-body"><div class="p2p-explorer-card-title">{name}
            <span class="p2p-explorer-card-tag">Selected</span></div>
            <div class="p2p-explorer-card-meta">{kind} · {distance:.2f} km from the pre</div>
            <button type="button" class="p2p-explorer-button" data-choice-button="{index}"
                    aria-pressed="{'true' if selected else 'false'}">
              {'✓ Selected on map' if selected else 'Show on map'}</button>
            <div class="p2p-explorer-actions">{directions_action}{website_action}</div>
            {source_link}
          </div></article>''')
        data.append({
            'name': str(plan['venue_name']), 'type': str(plan['category']).title(),
            'distance': round(distance, 2), 'lat': float(plan['latitude']),
            'lng': float(plan['longitude']), 'website': website, 'osm': osm,
            'directions': directions,
        })

    initial_link = safe_link(initial.get('website'))
    initial_osm = safe_link(initial.get('osm_url'))
    initial_directions = directions_url(initial.get('latitude'), initial.get('longitude'))
    aside = f'''<aside class="p2p-explorer-summary" aria-live="polite">
      <div class="p2p-explorer-kicker">SUGGESTED PRE-PARTY</div>
      <h2>{host_name}'s meeting point</h2>
      <p>{meeting_area} · example location</p>
      <p>Afterwards: <strong id="p2p-current-venue">{escape(str(initial['venue_name']))}</strong>
        <span id="p2p-current-kind">({escape(str(initial['category']).title())})</span></p>
      <div class="p2p-explorer-metrics"><div><strong>{host_mean:.2f} km</strong>
        <span>Average friend-to-pre distance</span></div>
        <div><strong id="p2p-current-distance">{float(initial['venue_distance_km']):.2f} km</strong>
        <span>Pre to selected venue</span></div></div>
      <p class="p2p-explorer-note">Distances are straight-line estimates. Meeting points are fictional,
         not live locations.</p>
      <div id="p2p-current-links" class="p2p-explorer-summary-links">{_chosen_links(initial_link, initial_osm, initial_directions)}</div>
      <p class="p2p-explorer-note">Entry prices are not in our database. Visit the venue website for possible details.</p>
    </aside>'''
    listing = ('<section class="p2p-explorer-list" aria-label="Compare venues">'
               '<div class="p2p-explorer-list-head"><div><h3>Three places to compare</h3>'
               '<p>Click a venue or Show on map. The map, route and details change together.</p></div>'
               '<strong id="p2p-choice-label">Option 1 selected</strong></div>'
               '<div class="p2p-explorer-cards">' + ''.join(cards) + '</div>'
               '<div class="p2p-explorer-caption">Purple pin = selected venue · Blue = other shortlisted venues '
               '· Orange = suggested pre-party. The selection does not count as a group vote. '
               'Venue websites may not list prices.</div></section>')

    # Safe JSON: prevent markup or user-supplied names from terminating the script.
    venues_js = json.dumps(data, ensure_ascii=True).replace('<', '\\u003c').replace('>', '\\u003e').replace('&', '\\u0026')
    pin_names_js = json.dumps([pin.get_name() for pin in markers])
    map_name_js = json.dumps(folium_map.get_name())
    line_name_js = json.dumps(route.get_name() if route else '')
    host_js = json.dumps([float(host_plan['host_latitude']), float(host_plan['host_longitude'])])
    js = '''<script>
(function(){
'use strict';
const venues = __VENUES__;
const pinNames = __PINS__;
const host = __HOST__;
const leafletMap = window[__MAP__];
const routeLine = window[__LINE__];
const pins = pinNames.map(name => window[name]);
function safeHref(url) {return (typeof url === 'string' && /^https?:\\/\\//i.test(url)) ? url : '';}
function markerIcon(i, selected) {
  const size = selected ? 38 : 30;
  return L.divIcon({html:'<div class="p2p-number-pin '+(selected ? 'selected' : '')+
    '" style="width:'+size+'px;height:'+size+'px">'+(i+1)+'</div>',
    iconSize:[size,size],iconAnchor:[size/2,size/2],className:''});
}
function setVenue(index, moveMap) {
  if(index < 0 || index >= venues.length) return;
  const selected = venues[index];
  document.getElementById('p2p-current-venue').textContent = selected.name;
  document.getElementById('p2p-current-kind').textContent = '('+selected.type+')';
  document.getElementById('p2p-current-distance').textContent = selected.distance.toFixed(2)+' km';
  document.getElementById('p2p-choice-label').textContent = 'Option '+(index+1)+' selected';
  const linkBox = document.getElementById('p2p-current-links');
  linkBox.replaceChildren();
  [['Get directions ↗',selected.directions],['Visit website ↗',selected.website],['OSM record ↗',selected.osm]].forEach(function(row){
    const url = safeHref(row[1]);
    if(!url) return;
    const a=document.createElement('a');a.href=url;a.target='_blank';a.rel='noopener noreferrer';
    a.className='p2p-explorer-link';a.textContent=row[0];linkBox.appendChild(a);
  });
  if(!safeHref(selected.website)) {
    const note=document.createElement('span');note.className='p2p-explorer-link p2p-explorer-link-muted';
    note.textContent='Website unavailable';linkBox.appendChild(note);
  }
  document.querySelectorAll('.p2p-explorer-card').forEach(function(card,i){
    const isSelected = i === index;
    card.classList.toggle('p2p-is-selected', isSelected);
    const button=card.querySelector('button');
    button.textContent = isSelected ? '✓ Selected on map' : 'Show on map';
    button.setAttribute('aria-pressed', isSelected ? 'true' : 'false');
  });
  if(typeof L !== 'undefined') {
    pins.forEach(function(pin,i){if(pin && typeof pin.setIcon === 'function') pin.setIcon(markerIcon(i,i===index));});
    if(routeLine && typeof routeLine.setLatLngs === 'function')
      routeLine.setLatLngs([host,[selected.lat, selected.lng]]);
    if(moveMap && leafletMap && typeof leafletMap.fitBounds === 'function')
      leafletMap.fitBounds([host,[selected.lat,selected.lng]],{padding:[55,55],maxZoom:15});
  }
}
document.querySelectorAll('.p2p-explorer-card').forEach(function(card,i){
  card.addEventListener('click', function(event){
    if(event.target.closest('a')) return;
    setVenue(i,true);
  });
});
pins.forEach(function(pin,i){
  if(pin && typeof pin.on === 'function') pin.on('click', function(){setVenue(i,false);});
});
window.p2pSelectVenue = setVenue;
// Grow the containing iframe to the actual content height when allowed.
// On sandboxed cross-origin frames, leave the safe height set in the notebook.
function resizeContainingFrame() {
  try {
    const frame = window.frameElement;
    if(!frame) return;
    const needed = Math.ceil(document.body.scrollHeight + 12);
    if(needed > 0 && Math.abs(frame.getBoundingClientRect().height-needed)>2)
      frame.style.height = needed + 'px';
  } catch(error) { /* A sandbox may disallow access to the embedding frame. */ }
}
if (typeof ResizeObserver !== 'undefined') {
  new ResizeObserver(() => requestAnimationFrame(resizeContainingFrame)).observe(document.body);
}
window.addEventListener('load',resizeContainingFrame);
requestAnimationFrame(resizeContainingFrame);
})();
</script>'''
    js = js.replace('__VENUES__', venues_js).replace('__PINS__', pin_names_js)
    js = js.replace('__HOST__', host_js).replace('__MAP__', map_name_js).replace('__LINE__', line_name_js)
    document = document.replace('</head>', css + '</head>')
    document = document.replace('</body>', aside + listing + '</body>')
    # Folium initializes its Leaflet map in a script placed AFTER </body>.
    # Append ours after that script, so Leaflet objects and pins already exist.
    return document.replace('</html>', js + '</html>')


def _chosen_links(website, osm, directions=""):
    links = []
    if directions:
        links.append('<a class="p2p-explorer-link" href="' + escape(directions, quote=True) +
                     '" target="_blank" rel="noopener noreferrer">Get directions ↗</a>')
    if website:
        links.append('<a class="p2p-explorer-link" href="' + escape(website, quote=True) +
                     '" target="_blank" rel="noopener noreferrer">Visit website ↗</a>')
    else:
        links.append('<span class="p2p-explorer-link p2p-explorer-link-muted">Website unavailable</span>')
    if osm:
        links.append('<a class="p2p-explorer-link" href="' + escape(osm, quote=True) +
                     '" target="_blank" rel="noopener noreferrer">OSM record ↗</a>')
    return ''.join(links)
