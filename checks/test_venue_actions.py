"""Check venue-website and directions actions without an API key.

Run from the project root: uv run python checks/test_venue_actions.py
"""
import csv
import json
import math
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from map_view import directions_url, make_map, safe_link, venue_popup


class Rows:
    def __init__(self, rows):
        self.rows = rows

    def to_dicts(self):
        return self.rows


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []

    def handle_starttag(self, tag, attrs):
        if tag == 'a':
            self.links.append(dict(attrs))


def main():
    total = 0

    def verify(condition, label):
        nonlocal total
        assert condition, label
        total += 1
        print(f'PASS: {label}')

    destination = directions_url(42.358149, -71.0617226)
    parts = urlparse(destination)
    verify(parts.netloc == 'www.google.com' and parts.path == '/maps/dir/',
           'Directions open Google Maps directions, not a place search')
    verify(parse_qs(parts.query) == {'api': ['1'], 'destination': ['42.3581490,-71.0617226']},
           'Destination uses the actual venue coordinates')
    verify(all(not directions_url(a, b) for a, b in [
        (None, -71), (float('nan'), -71), (float('inf'), -71), (91, -71), (42, -181),
        ('javascript:alert(1)', -71),
    ]), 'Invalid coordinates never form a directions link')
    verify(not safe_link('javascript:alert(1)'), 'Unsafe venue website schemes remain blocked')

    with (ROOT / 'db/data/venues.csv').open(encoding='utf-8', newline='') as stream:
        places = {row['name']: row for row in csv.DictReader(stream)}
    names = ["Emmet's", 'Liberty Bar', 'Good Life']
    shortlist = []
    for index, name in enumerate(names):
        item = dict(places[name])
        item['latitude'] = float(item['latitude'])
        item['longitude'] = float(item['longitude'])
        item.update({'venue_name': name, 'plan_id': f'plan-{index}', 'title': f'Option {index + 1}',
                     'host_name': 'Sam', 'meeting_area': 'Demo meeting point',
                     'host_latitude': 42.3555, 'host_longitude': -71.063,
                     'host_distance_km': 1.0, 'venue_distance_km': 0.3 + index * 0.2})
        shortlist.append(item)
    verify(bool(shortlist[0]['website']) and not shortlist[1]['website'],
           'Test shortlist includes both a website and a missing website')
    map_html = make_map(Rows([]), Rows([]), shortlist[0], [], 5,
                        compared_plans=shortlist, interactive=True)
    verify(map_html.count('data-choice-button=') == 3,
           'Three existing venue selection buttons remain')
    verify(map_html.count('p2p-directions-action') == 3,
           'All three cards offer directions with real coordinates')
    verify(map_html.count('p2p-website-action') == 2,
           'Only venues with a website show a clickable venue website action')
    verify('Website unavailable' in map_html,
           'Missing websites are labeled unavailable instead of inventing prices')
    verify('Entry prices are not in our database' in map_html and 'Venue websites may not list prices.' in map_html,
           'Website and price limitations are clearly stated')
    verify('routeLine.setLatLngs' in map_html and 'pin.setIcon(markerIcon(i,i===index))' in map_html,
           'Changing selected venue still updates line and marker')
    verify("if(event.target.closest('a')) return" in map_html,
           'Clicking a link does not accidentally select another venue')
    match = re.search(r'const venues = (\[.*?\]);', map_html)
    verify(match is not None, 'Client receives comparison data')
    data = json.loads(match.group(1))
    verify(all(parse_qs(urlparse(row['directions']).query)['destination'][0] ==
               f"{row['lat']:.7f},{row['lng']:.7f}" for row in data),
           'Each direction action is tied to its own venue, not the selected pre-party')
    verify(data[1]['website'] == '' and data[0]['website'].startswith('http'),
           'Website links follow the venue website availability')

    popup = venue_popup(shortlist[0])
    parser = Links()
    parser.feed(popup)
    verify(any(link.get('href', '').startswith('https://www.google.com/maps/dir/')
               for link in parser.links), 'Map pin popup includes Google Maps directions')
    verify(any(link.get('href') == shortlist[0]['website'] for link in parser.links),
           'Map pin popup includes the real venue website when available')
    verify(all(link.get('target') == '_blank' and 'noopener' in link.get('rel', '')
               for link in parser.links), 'External links use safe new-tab targets')
    verify('Get directions ↗' in map_html and 'Visit website ↗' in map_html,
           'Selected venue summary has both actions')
    verify('Check prices' not in map_html and 'Prices unavailable' not in map_html,
           'No interface button falsely claims to check entry prices')
    verify('height:auto!important;min-height:0!important' in map_html and
           'overflow:visible' in map_html,
           'Map layout removes fixed-height summary scrolling')
    verify('padding:8px 14px 18px' in map_html,
           'Caption has readable horizontal and bottom spacing')
    verify('resizeContainingFrame' in map_html,
           'Map iframe can resize to prevent nested scrollbars')

    unsafe = dict(shortlist[1], website='javascript:alert(1)')
    hostile_html = make_map(Rows([]), Rows([]), unsafe, [], 5,
                            compared_plans=[unsafe], interactive=True)
    verify('javascript:alert(1)' not in hostile_html,
           'Unsafe website link is never rendered in HTML or embedded JSON')
    print(f'\n{total}/{total} venue-action checks passed.')


if __name__ == '__main__':
    main()
