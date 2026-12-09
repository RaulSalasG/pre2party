"""Regression checks for the two-column Group and clickable venue map.

Run: uv run python checks/test_map_and_ai_layout.py
No API key is needed. Real browser/Leaflet interaction is still worth checking.
"""
import ast
import csv
import json
import py_compile
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from map_view import make_map, safe_link


class Rows:
    def __init__(self, records):
        self.records = records

    def to_dicts(self):
        return self.records


def main():
    count = 0

    def check(condition, message):
        nonlocal count
        assert condition, message
        count += 1
        print('PASS:', message)

    for fname in ('pre2party.py', 'map_view.py', 'views.py', 'planner.py', 'ai.py'):
        py_compile.compile(str(ROOT / fname), doraise=True)
    check(True, 'Python modules compile')

    code = (ROOT / 'pre2party.py').read_text(encoding='utf-8')
    check('marimo.App(width="full"' in code, 'The app remains full width')
    check('"Map": _map_tab, "Group": _group_tab' in code, 'Map and Group stay separate')
    check('mo.hstack([_thread, _right_panel]' in code and '_right_panel = mo.vstack([_poll_bubble, _ai_panel]' in code, 'Group has two columns: conversation and voting/AI')
    check('mo.hstack([_sidebar, _thread, _ai_panel]' not in code, 'No narrow three-column Group layout')
    check('_chat_window = mo.vstack([chat_panel, _composer], gap=0)' in code,
          'Chat box and message composer form one panel')
    check('get_selected_venues' not in code and 'venue_select_buttons' not in code,
          'Old nonworking Marimo map buttons have been removed')
    check('interactive=True' in code and 'mo.iframe(_map_html' in code,
          'Map and clickable venue cards share one interactive iframe')
    check('mo.accordion({"Project details & SQL checks"' in code,
          'Required SQL JOIN and independent checks are preserved')
    check('ask_ai_button' in code and 'recommend_button' in code and 'apply_ai_button' in code,
          'All existing AI actions are preserved')

    tree = ast.parse(code)
    exports = []
    imports = []
    for fn in tree.body:
        if not isinstance(fn, ast.FunctionDef):
            continue
        if not any(isinstance(dec, ast.Attribute) and dec.attr == 'cell'
                   for dec in fn.decorator_list):
            continue
        imports.extend(arg.arg for arg in fn.args.args if arg.arg != '_')
        for stmt in fn.body:
            if isinstance(stmt, ast.Return):
                value = stmt.value
                if isinstance(value, ast.Tuple):
                    exports.extend(x.id for x in value.elts if isinstance(x, ast.Name))
                if isinstance(value, ast.Name):
                    exports.append(value.id)
    check(len(exports) == len(set(exports)), 'Marimo cells do not duplicate exported variables')
    check(not (set(imports) - set(exports)), 'All Marimo cell dependencies have a producer')

    with (ROOT / 'db/data/venues.csv').open(encoding='utf-8', newline='') as stream:
        places = list(csv.DictReader(stream))
    for row in places:
        row['latitude'] = float(row['latitude'])
        row['longitude'] = float(row['longitude'])
    check(len(places) == 176, 'The original set of 176 real venue records is preserved')
    desired = ["Emmet's", 'Hub Pub', 'Good Life']
    shortlist = [next(p for p in places if p['name'] == name).copy() for name in desired]
    for index, item in enumerate(shortlist):
        item.update({
            'venue_name': item['name'], 'title': f'Option {index + 1}',
            'host_name': 'Sam', 'meeting_area': 'Boston Common demo point',
            'host_latitude': 42.3555, 'host_longitude': -71.063,
            'host_distance_km': 1.03, 'venue_distance_km': .31 + index * .04,
        })
    members = Rows([{'user_id': 2, 'name': 'Sam', 'latitude': 42.3555,
                     'longitude': -71.063, 'meeting_area': 'Boston Common demo point'}])
    html = make_map(Rows(places), members, shortlist[0], [2], 2,
                    compared_plans=shortlist, interactive=True)
    check(html.count('data-choice-button=') == 3, 'Three real clickable venue buttons are rendered')
    check(html.count('data-choice="') == 3, 'Each card has its own comparison selection')
    check('function setVenue(index, moveMap)' in html, 'Selection is handled directly in the map browser context')
    check('window.p2pSelectVenue = setVenue' in html, 'A selected venue updates map and details')
    check('routeLine.setLatLngs' in html, 'Clicking a venue changes the highlighted route')
    check('pin.setIcon(markerIcon(i,i===index))' in html,
          'Clicking a venue recolors the three numbered map markers')
    check('leafletMap.fitBounds' in html, 'Choosing a venue recenters the map')
    check("card.addEventListener('click'" in html, 'Cards respond to clicks as well as buttons')
    check("pin.on('click'" in html, 'Map pins can also select a venue')
    check('aria-pressed="true"' in html, 'The initial selection is accessible')
    check('p2p-current-venue' in html and 'p2p-current-distance' in html,
          'The selected venue name and distance are updated together')
    check("Emmet's" in html and 'Hub Pub' in html and 'Good Life' in html,
          'Real shortlisted venue names appear in the map')

    match = re.search(r'const venues = (\[.*?\]);', html)
    assert match, 'Missing venue data for the dynamic map'
    data = json.loads(match.group(1))
    check(len(data) == 3 and [x['name'] for x in data] == desired,
          'The in-browser list is the same SQL venue shortlist')
    check(all(isinstance(item['lat'], float) and isinstance(item['lng'], float) for item in data),
          'Map coordinates remain numeric and grounded')
    check(all(safe_link(item['osm']) for item in data),
          'Click-through OpenStreetMap provenance links are valid')

    malicious = dict(shortlist[0], venue_name='<img src=x onerror=alert(1)>',
                     name='<img src=x onerror=alert(1)>', website='javascript:alert(1)')
    mal_html = make_map(Rows([]), members, malicious, [2], 2,
                        compared_plans=[malicious], interactive=True)
    check('<img src=x onerror=alert(1)>' not in mal_html,
          'Unsafe venue names cannot inject markup into the cards')
    check('javascript:alert(1)' not in mal_html,
          'Unsafe links cannot be injected into venue cards')
    check('\\u003c' in mal_html and '&lt;img' in mal_html,
          'JavaScript data and visible HTML escape malicious venue names')

    nothing = make_map(Rows([]), members, None, [2], 2,
                       compared_plans=[], interactive=True)
    check('No venues match yet' in nothing, 'No-results state explains how to continue')
    check('data-choice-button' not in nothing, 'No-results state has no false selection buttons')
    old = make_map(Rows([]), members, None, [2], 2)
    check('leaflet' in old.lower(), 'Original plain map API stays backwards compatible')

    print(f'\n{count}/{count} new layout/map checks passed.')


if __name__ == '__main__':
    main()
