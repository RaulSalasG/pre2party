"""Offline regression checks for the WhatsApp-style Group screen.

Run from the repository root:
    uv run python checks/check_chat_layout.py

These check the real source and rendered HTML fragments, not a live Marimo
browser session. They do not contact OpenRouter.
"""

import ast
from pathlib import Path
import py_compile
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from views import (
    ai_message_html, chat_html, compose_hint_html, conversation_header_html,
    group_sidebar_html, poll_message_html,
)
from map_view import make_map


class Rows:
    def __init__(self, rows):
        self.rows = rows
    def to_dicts(self):
        return self.rows


def main():
    passed = 0
    def check(condition, description):
        nonlocal passed
        assert condition, description
        passed += 1
        print('PASS:', description)

    for file in ('pre2party.py', 'views.py', 'map_view.py', 'planner.py', 'ai.py'):
        py_compile.compile(str(ROOT / file), doraise=True)
    check(True, 'Main Python files compile')

    code = (ROOT / 'pre2party.py').read_text(encoding='utf-8')
    css = (ROOT / 'assets/style.css').read_text(encoding='utf-8')
    map_code = (ROOT / 'map_view.py').read_text(encoding='utf-8')
    check('marimo.App(width="full"' in code, 'Marimo uses full page width')
    check('"Map": _map_tab, "Group": _group_tab' in code, 'Map and Group remain separate tabs')
    part = code[code.index('# Group: a wide chat with an attached composer'):code.index('# The required SQL JOINs')]
    check('mo.hstack([_thread, _right_panel]' in part and '_sidebar' not in part,
          'Group has a broad chat on the left and the right-hand voting/AI panel')
    check('group_map_panel' not in code and '_group_left' not in code, 'No duplicated map in Group')
    check('height: clamp(370px, 48vh, 540px)' in css and 'overflow-y: auto' in css,
          'Conversation is taller and its message list scrolls')
    check('rows=1, max_length=500' in code and '_compose_items' in part,
          'One-row message input is attached to the same chat card')
    check(part.index('_poll_bubble =') < part.index('_right_panel =') and
          part.index('_right_panel =') < part.index('_group_tab ='),
          'Poll is included in the right column before the Group tab is assembled')

    check('_chat_window = mo.vstack([chat_panel, _composer], gap=0)' in part and
          '_right_panel = mo.vstack([_poll_bubble, _ai_panel]' in part,
          'Chat and composer share a card; poll and AI are grouped on the right')
    check('vote_form' in part and 'message_form' in part and 'ask_ai_button' in part and
          '_composer' in part and '_poll_bubble' in part,
          'Chat, voting, and AI forms remain present and interactive')
    check('filter_form,' in code[code.index('_map_tab = mo.vstack'):code.index('# Group: a wide chat with an attached composer')],
          'Map still has working native filters')
    check('mo.accordion({"Project details & SQL checks"' in code,
          'Required SQL and independent checks remain accessible')

    tree = ast.parse(code)
    cells = [n for n in tree.body if isinstance(n, ast.FunctionDef) and
             any(isinstance(d, ast.Attribute) and d.attr == 'cell' for d in n.decorator_list)]
    exports = []
    inputs = []
    for cell in cells:
        inputs.extend(a.arg for a in cell.args.args if a.arg != '_')
        for expr in (stmt.value for stmt in cell.body if isinstance(stmt, ast.Return)):
            if isinstance(expr, ast.Name):
                exports.append(expr.id)
            if isinstance(expr, ast.Tuple):
                exports.extend(n.id for n in expr.elts if isinstance(n, ast.Name))
    check(len(exports) == len(set(exports)), 'No duplicated Marimo cell names')
    check(not (set(inputs) - set(exports)), 'All Marimo dependencies have a producer')

    members = [{'user_id':1,'name':'Alex'}, {'user_id':2,'name':'Maya'}]
    sidebar = group_sidebar_html('Friday crew <img>',members,2)
    check('Friday crew &lt;img&gt;' in sidebar and 'Friday crew <img>' not in sidebar,
          'The group name is safely escaped')
    check('p2p-wa-member-selected' in sidebar and 'writing as' in sidebar,
          'Current member is highlighted in sidebar')
    header = conversation_header_html('Friday crew',2)
    check('2 demo members' in header and 'SESSION DEMO' in header, 'Chat header identifies session demo')
    hint = compose_hint_html('<Alex>')
    check('&lt;Alex&gt;' in hint and '<Alex>' not in hint, 'Compose hint escapes member names')
    history = chat_html([{'user_id':2,'name':'Maya','body':'<script>oops</script>'}],1)
    check('p2p-wa-history' in history and '&lt;script&gt;' in history and '<script>oops</script>' not in history,
          'Messages display in themed chat and are escaped')

    choices = Rows([
        {'plan_id':7,'title':'Option 1','venue_name':'Emmet\'s','category':'pub','venue_distance_km':.12},
        {'plan_id':8,'title':'Option 2','venue_name':'Hub Pub','category':'pub','venue_distance_km':.49},
        {'plan_id':9,'title':'Option 3','venue_name':'<Bad HTML>','category':'bar','venue_distance_km':.55},
    ])
    poll_zero = poll_message_html(choices,{})
    check('Group poll' in poll_zero and poll_zero.count('<span>0 votes · 0%</span>') == 3,
          'Group poll is visible as a chat message with zero votes')
    check(poll_zero.count('role="progressbar"') == 3 and 'width:0%' in poll_zero,
          'All zero-vote poll bars remain visible and empty')
    poll = poll_message_html(choices,{7:2,8:1,9:0})
    check('2 votes · 67%' in poll and '1 vote · 33%' in poll and '0 votes · 0%' in poll,
          'Poll percentages use total votes')
    check('&lt;Bad HTML&gt;' in poll and '<Bad HTML>' not in poll,
          'Venue names in the poll are escaped')
    check('No proposals yet' in poll_message_html(Rows([]),{}),
          'Empty poll has an explicit state')

    offline = ai_message_html(False,None,None)
    check('unavailable until you add your private class key' in offline,
          'Missing AI key has a helpful reply inside the chat')
    ready = ai_message_html(True,None,None)
    check('We want a pub within 2 km' in ready,
          'AI assistant starts with a simple example')
    result = {'ok':True,'values':{'venue_type':'pub','max_distance_km':2,
              'unsupported_preferences':[], 'needs_clarification':False},
              'input_tokens':336,'output_tokens':29}
    picked = {'ok':True,'values':{'plan_id':7,'explanation':'Pick <script> now.'}}
    answer = ai_message_html(True,result,picked,"Emmet's",applied=True)
    check('Venue: pub' in answer and 'Maximum distance: 2 km' in answer and
          "Emmet&#x27;s" in answer and 'Reviewed filters applied' in answer,
          'Verified AI preferences and suggested venue show as assistant message')
    check('&lt;script&gt;' in answer and '<script>' not in answer,
          'AI-generated explanation is escaped')
    check('--p2p-bg: #0b0918' in css and '.p2p-wa-poll' in css and '.p2p-wa-history' in css,
          'The same dark design styles the chat and poll')
    check('@media(max-width:600px)' in css.replace(' ',''),
          'Small screen layout has responsive rules')

    check('tiles="OpenStreetMap"' in map_code and 'API_KEY' not in map_code,
          'Basemap does not require a commercial API key')
    data = Rows([{'name':'Test venue','category':'bar','latitude':42.34,'longitude':-71.07,
                  'address':'Boston','website':None,'osm_url':'https://openstreetmap.org'}])
    html = make_map(data, Rows([]), None, [], 2)
    check('openstreetmap.org' in html and 'leaflet-tile-pane' in html,
          'Folium map renders map tiles with the new style')

    readme = (ROOT/'README.md').read_text(encoding='utf-8')
    check(readme.index('## The Plan') < readme.index('## How to use it'),
          'Previously submitted The Plan remains the first README section')
    print(f'\n{passed}/{passed} WhatsApp-layout checks passed.')


if __name__ == '__main__':
    main()
