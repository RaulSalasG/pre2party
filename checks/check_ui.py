"""Fast offline tests for the HTML group screen.

Run from the project root:
    uv run python checks/check_ui.py

These test the rendered fragments; they do not replace a real browser test of
Marimo or a live call to the model.
"""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from views import ai_status_html, chat_html, header_html, section_html, vote_results_html, venue_list_html, footer_html


class Rows:
    def __init__(self, rows):
        self.rows = rows

    def to_dicts(self):
        return self.rows


def main():
    tested = 0

    def check(condition, description):
        nonlocal tested
        assert condition, description
        tested += 1
        print('PASS:', description)

    rows = Rows([
        {'plan_id': 1, 'title': 'Option 1', 'venue_name': 'Bleacher Bar'},
        {'plan_id': 2, 'title': 'Option 2', 'venue_name': 'Wig Shop'},
        {'plan_id': 3, 'title': 'Option 3', 'venue_name': "Yvonne's"},
    ])
    empty = vote_results_html(rows, {})
    check('0 votes' in empty and empty.count('0 votes') == 3, 'All options display zero votes initially')
    check(empty.count('role="progressbar"') == 3, 'All three results have accessible bars')
    check('Nobody has voted yet' in empty and 'Leading' not in empty, 'The empty state identifies no leader')
    check('width: 0%' in empty and 'width: 100%' not in empty, 'Empty results have no misleading filled bars')

    changed = vote_results_html(rows, {1: 2, 2: 0, 3: 1})
    check(changed.count('role="progressbar"') == 3, 'Updated votes retain three bars')
    check('2 votes' in changed and '1 vote' in changed and '0 votes' in changed, 'Vote amounts display correctly')
    check('width: 100%' in changed and 'width: 50%' in changed and 'width: 0%' in changed, 'Bar proportions use one scale')
    check(changed.count('Leading') == 1, 'One leader is highlighted')
    check('Wig Shop' in changed and "Yvonne&#x27;s" in changed, 'Venue names remain readable')
    tied = vote_results_html(rows, {1: 1, 2: 1})
    check(tied.count('Leading') == 2, 'Tied leaders are both highlighted')
    no_options = vote_results_html(Rows([]), {})
    check('No options to vote on' in no_options, 'No-options state is explicit')

    malicious = vote_results_html(Rows([{'plan_id': 17, 'title': 'Option 1', 'venue_name': '<img src=x onerror=alert(1)>'}]), {17: 0})
    check('<img src=x' not in malicious and '&lt;img' in malicious, 'Venue names are escaped')
    chat = chat_html([
        {'user_id': 1, 'name': 'Alex', 'body': 'Hi'},
        {'user_id': 2, 'name': 'Maya', 'body': 'A bar, please!'},
        {'user_id': 1, 'name': 'Alex', 'body': '<script>alert(1)</script>'},
    ], current_user_id=2)
    check(chat.count('<div class="p2p-message-row') == 3, 'Chat displays both sides of the conversation')
    check('p2p-message-own' in chat and 'You · Maya' in chat, 'Current member is identified')
    check('<script>alert(1)</script>' not in chat and '&lt;script&gt;' in chat, 'Message text is safely escaped')
    check('p2p-chat-frame' in chat and '<style>' in chat, 'Conversation includes scoped visual styles')
    fresh = chat_html([], current_user_id=2)
    check('Your group chat starts here' in fresh, 'Empty chat has helpful guidance')
    check('<style>' in section_html('Group chat'), 'Section cards include their own styles')
    check('Interactive course prototype' in header_html(), 'Header identifies the demo')
    check('AI is optional' in ai_status_html(False), 'Missing API key has a friendly explanation')
    check('AI is ready' in ai_status_html(True), 'Connected AI status is clear')
    urls = Rows([{
        'plan_id': 6, 'title': 'Option 1', 'venue_name': 'Cafe <Private>',
        'category': 'bar', 'venue_distance_km': 0.25,
        'website': 'javascript:alert(1)', 'osm_url': 'https://www.openstreetmap.org/node/6'
    }])
    venue = venue_list_html(urls, 6)
    check('javascript:' not in venue and 'openstreetmap.org/node/6' in venue, 'Unsafe links are removed; source links remain')
    check('&lt;Private&gt;' in venue and '<Private>' not in venue, 'Venue cards escape text')
    check('p2p-venue-selected' in venue and 'Selected' in venue, 'Selected venue remains highlighted')
    foot = footer_html(176, '2026-12-06')
    check('176 Boston venues' in foot and '2026-12-06' in foot, 'The OSM provenance footer remains visible')

    print(f'\n{tested}/{tested} offline UI checks passed.')


if __name__ == '__main__':
    main()
