from html import escape
from urllib.parse import urlsplit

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


def venue_popup(venue):
    content = "<strong>" + escape(venue["name"]) + "</strong><br>"
    content += escape(venue["category"].title()) + "<br>"
    if venue.get("address"):
        content += escape(venue["address"]) + "<br>"
    website = safe_link(venue.get("website"))
    if website:
        content += '<a href="' + escape(website, quote=True) + '" target="_blank" rel="noopener noreferrer">Visit website</a><br>'
    content += '<a href="' + escape(venue["osm_url"], quote=True) + '" target="_blank" rel="noopener noreferrer">OpenStreetMap record</a>'
    return content


def make_map(venues, members, selected_plan, attendee_ids, radius_km=None):
    map_object = folium.Map(
        location=[42.3505, -71.0705], zoom_start=13,
        tiles="CartoDB dark_matter", control_scale=True, height=470,
        prefer_canvas=True,
    )
    locations = []
    for venue in venues.to_dicts():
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
        venue = dict(selected_plan)
        venue["name"] = selected_plan["venue_name"]
        folium.Marker(
            venue_point, tooltip=escape(selected_plan["venue_name"]),
            popup=folium.Popup(venue_popup(venue), max_width=260),
            icon=folium.Icon(color="purple", icon="music", prefix="fa"),
        ).add_to(map_object)
        folium.PolyLine(
            [host_point, venue_point], color="#cb86ff", weight=3, opacity=0.9,
            dash_array="7 8", tooltip="Straight-line comparison, not a walking route",
        ).add_to(map_object)
    if locations:
        map_object.fit_bounds(locations, padding=(45, 45), max_zoom=14)
    return map_object.get_root().render()
