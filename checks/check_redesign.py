"""Offline checks for the actual two-tab dark dashboard source.

Run with: uv run python checks/check_redesign.py
This does not make an OpenRouter request or test a deployed Marimo browser.
"""
from pathlib import Path
import ast
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from views import hero_html, header_html, plan_html, venue_list_html, chat_html, vote_results_html, map_stats_html
from map_view import make_map


class Rows:
    def __init__(self, rows):
        self.rows = rows

    def to_dicts(self):
        return self.rows


def main():
    notebook = (ROOT / 'pre2party.py').read_text(encoding='utf-8')
    styles = (ROOT / 'assets' / 'style.css').read_text(encoding='utf-8')
    map_code = (ROOT / 'map_view.py').read_text(encoding='utf-8')
    readme = (ROOT / 'README.md').read_text(encoding='utf-8')
    checks = [
        ('Python compiles', all(__import__('py_compile').compile(str(ROOT / filename), doraise=True) for filename in ('pre2party.py', 'views.py', 'map_view.py'))),
        ('Full-width Marimo app', 'marimo.App(width="full"' in notebook),
        ('Map and Group are separate tabs', '"Map": _map_tab, "Group": _group_tab' in notebook),
        ('Group uses a left and a right column', 'mo.hstack([_group_left, _group_right]' in notebook),
        ('Map is in the left group column', 'group_map_panel' in notebook[notebook.index('_group_left = mo.vstack'):notebook.index('_group_right = mo.vstack')]),
        ('Chat appears only in the Group column', 'chat_panel' in notebook[notebook.index('_group_right = mo.vstack'):notebook.index('_group_tab = mo.vstack')]),
        ('Vote and AI stay on the right', '_poll,' in notebook[notebook.index('_group_right = mo.vstack'):notebook.index('_group_tab = mo.vstack')] and 'Open AI assistant' in notebook),
        ('Map tab has filters', 'filter_form' in notebook[notebook.index('_map_tab = mo.vstack'):notebook.index('_poll = mo.vstack')]),
        ('Responsive flex wrapping is enabled', notebook.count('wrap=True') >= 2),
        ('Dark CartoDB map provider', 'CartoDB dark_matter' in map_code),
        ('Maximum distance circle drawn', 'folium.Circle(' in map_code and 'float(radius_km) * 1000' in map_code),
        ('Dark palette and purple accents', '--p2p-bg: #0b0918' in styles and '#b781ff' in styles),
        ('Native Marimo uses dark theme', 'theme = "dark"' in (ROOT / 'pyproject.toml').read_text()),
        ('Hero escapes group names', '&lt;img&gt;' in hero_html('<img>')),
        ('Header still identifies a course prototype', 'COURSE PROTOTYPE' in header_html()),
        ('Map statistics use real count', '23' in map_stats_html('pub',2,23)),
        ('Readme describes Group on the right', 'on the **right**' in readme),
        ('Readme still starts with the original plan', readme.index('## The Plan') < readme.index('## How to use it')),
    ]
    # Keep the course notebook dependency graph valid: each returned global
    # name is defined once, and every cell input has a producing cell.
    tree = ast.parse(notebook)
    cells = [n for n in tree.body if isinstance(n,ast.FunctionDef) and any(isinstance(d,ast.Attribute) and d.attr=='cell' for d in n.decorator_list)]
    exports = []
    cell_args = []
    for cell in cells:
        cell_args.extend([a.arg for a in cell.args.args if a.arg != '_'])
        returns = [n for n in cell.body if isinstance(n,ast.Return)]
        if returns:
            value = returns[-1].value
            if isinstance(value,ast.Name):
                exports.append(value.id)
            elif isinstance(value,ast.Tuple):
                exports.extend([e.id for e in value.elts if isinstance(e,ast.Name)])
    checks.append(('No duplicate Marimo cell variables',len(exports)==len(set(exports))))
    checks.append(('All cell inputs have producers', all(a in exports for a in cell_args)))

    venue = {'plan_id':1,'title':'Option 1','venue_name':'Emmet\'s','category':'pub',
             'venue_distance_km':0.12,'website':None,'osm_url':'https://www.openstreetmap.org/'}
    plan = {'host_name':'Sam','venue_name':"Emmet's",'meeting_area':'Boston Common demo point',
            'host_distance_km':1.03,'venue_distance_km':0.12,'website':None,
            'osm_url':'https://www.openstreetmap.org/'}
    checks.append(('Selected plan is not invented', "Emmet&#x27;s" in plan_html(plan,{'attendees':[1,2,3]})))
    checks.append(('Venue cards display actual distance', '0.12 km' in venue_list_html(Rows([venue]),1)))
    checks.append(('Chat escapes malicious text', '&lt;script&gt;' in chat_html([{'user_id':1,'name':'Alex','body':'<script>'}],1)))
    checks.append(('Zero-vote bars stay readable', '0 votes' in vote_results_html(Rows([venue]),{})))

    users=Rows([{'user_id':1,'name':'Sam','latitude':42.3555,'longitude':-71.0630,'meeting_area':'Boston Common'}])
    rows=Rows([{'name':"Emmet's",'category':'pub','latitude':42.357,'longitude':-71.062,
                'address':'Boston','website':None,'osm_url':'https://www.openstreetmap.org'}])
    selected=dict(rows.to_dicts()[0])
    selected.update({'host_latitude':42.3555,'host_longitude':-71.0630,'host_name':'Sam','venue_name':"Emmet's"})
    map_html=make_map(rows,users,selected,[1],2)
    checks.append(('Leaflet map includes radius tooltip', 'Maximum venue distance from the pre' in map_html))
    checks.append(('Map includes named venue', "Emmet" in map_html))

    failed = [name for name,ok in checks if not ok]
    for name,ok in checks:
        print(('PASS' if ok else 'FAIL') + ': ' + name)
    print(f'\n{len(checks)-len(failed)}/{len(checks)} redesign checks passed.')
    if failed:
        raise AssertionError('Failed checks: '+', '.join(failed))


if __name__ == '__main__':
    main()
