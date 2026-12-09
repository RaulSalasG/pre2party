# Pre2Party

## The Plan

Pre2Party is a web application for groups of friends who want to organize a night out together. I want to make it easier to decide where to meet before going out and which nightclub, bar or pub to visit afterwards. I plan to ask students from different master's programs that I have met in Boston to test the application and give me feedback. When I expand Pre2Party to Madrid, I would also like to ask friends and colleagues in Spain who regularly go out to try the application and share their suggestions.

The first version will focus on Boston. Users will be able to select a group, enter their preferences and indicate who is willing to host the pre-party. The application will have two main tabs: Plan & Map, where users can explore locations and compare suggested plans, and Group, where they can manage preferences and vote on proposals. Users will be able to filter venues by the information available and open their websites when links are provided.

The venues table will contain real data from [OpenStreetMap](https://www.openstreetmap.org/), obtained through the Overpass API using a Python script. I explored the data using [Overpass Turbo](https://overpass-turbo.eu/) and found 178 records for nightclubs, bars and pubs in Boston before cleaning the data. I will use venue names, categories, coordinates and other details when available. The initial group members and their preferences will be fictional example data.

The database will include users, groups, group_members, venues, plans and votes. The group_members table will connect users and groups through user_id and group_id. The plans table will connect each proposed plan with a group, a potential host and a venue. A SQL join between plans and venues using venue_id will allow users to see the details of the places included in each plan. Python will calculate distances between the example locations to help compare possible hosts and venues.

The AI step will interpret the group's preferences in natural language, extract relevant information such as preferred venue type and location preferences, and recommend plans based on the available data. The application will validate the AI output and use SQL and Python to retrieve venues and calculate distances. This will help users compare options without having to manually search through every venue.

### Future development

I would like to continue developing Pre2Party after this course. The current project is a first version of a larger application that I would eventually like to build. Some features I would like to add in the future are:

- Mobile applications for iOS and Android.
- User accounts, private groups and real-time group chat.
- Optional location sharing and smarter recommendations for where to host the pre-party.
- More detailed filters for ticket prices, music, opening hours and events.
- Direct links to ticket purchases and tracking of who has purchased tickets.
- Coordination of drinks and other purchases, including non-alcoholic options.
- Shared transportation and coordination of rides home.
- Shared expenses and payment tracking.
- Venue recommendations, reviews and group voting improvements.
- Personalized recommendations based on previous plans and group preferences.
- Support for more cities and integration with event and ticketing platforms.

## How to use it

Choose a group. In **Map**, set the venue type and radius and press **Update map**. The map and its three venue cards share a single interactive panel. **Click a card or Show on map** to highlight that venue, its numbered marker, its straight-line route from the proposed pre and the venue details. Purple marks the selected venue; blue marks the other options. Choosing a card does **not** cast a group vote. Venue links lead to source or venue websites, not verified ticket purchases.

In **Group**, the layout has **two columns**: a larger conversation on the left, with the message form attached to the bottom of the same chat card, and **the group poll plus AI recommendations on the right**. The group poll uses the existing SQL-backed votes. The separate narrow member sidebar was removed. The AI interprets the selected demo member's latest message, lets them review/apply filters and suggests one of the existing options. Sending a chat message does not automatically call AI. On narrow screens, the columns wrap. Chats and votes are temporary one-device demonstrations, not a real-time multi-user service.

Public app: pending deployment and verification of the real Render URL.

Video: pending the student's WebEx recording, maximum three minutes.

Run locally:

```bash
uv sync --locked
uv run python db/build.py
uv run marimo run pre2party.py
```

Inspect the cells with `uv run marimo edit pre2party.py`. For the AI, follow the **[Spanish setup and test guide](docs/AI_SETUP_ES.md)**: copy `.env.example` to `.env`, add the OpenRouter Class Key from Canvas locally, and restart Marimo. Do not commit the key. The model is `deepseek/deepseek-v4.1-flash-1017`, using the same Anthropic-client pattern as Notebook 9. The manual map and votes work without an API key. [START_HERE.md](docs/START_HERE.md) covers the rest of setup and the later Render deployment using [render.yaml](render.yaml).

**AI progress (December 8, 2026 — verified with the class key):** The student ran `uv run python checks/check_ai.py --smoke` on Windows and got **`Extraction: PASS`** and **`Recommendation: PASS`** from live OpenRouter requests, using `deepseek/deepseek-v4.1-flash-1017`. The terminal displayed 641 input and 50 output tokens for the reported recommendation, and saved `checks/ai_smoke_results.json` locally without storing the API key. The report is not included in this ZIP. The Group screen was also tested with a message asking for a **pub within 2 km**; the AI extracted the expected values, the reviewed filters were applied, and **Suggest a place** recommended **Option 1 — Emmet’s**, a venue visible in the filtered shortlist. The live AI tests can be kept in their own commit. For this later redesign, use `feat: select venues on map and improve group layout`.

Each visitor has a separate temporary database. The original six tables are joined by `messages`; all use the schema built by db/build.py. Messages start empty and the latest 50 are displayed; earlier messages remain in the session. Choosing a demo profile is not authentication. Different visitors do not share messages or votes. Updating plans clears votes but preserves messages.

The [Python download script](db/download_venues.py) obtained OpenStreetMap venues within Boston through Overpass on December 6, 2026. The [raw snapshot](db/data/venues_raw.json) contains 178 records. Removing two unnamed bars leaves 176: 113 bars, 52 pubs and 11 nightclubs. All coordinate pairs became numbers; 155 use node coordinates and 21 use geometry centers. There are 93 websites, 76 opening-hours values and no music values or ticket prices. Missing values remain empty; websites are not verified ticket checkouts.

[Metadata](db/data/venues_metadata.json) records the query, endpoint, source timestamp, hash and cleaning counts. OpenStreetMap data uses the [ODbL](https://www.openstreetmap.org/copyright). The eight people, two groups and meeting points are fictional, as planned; no conversations are prefilled.

### Screen design and testing status

The corrected design uses full-width Marimo, dark styling and OpenStreetMap tiles (no separate commercial map key). **Map** renders the three clickable cards *inside the same Folium iframe as the Leaflet map*, rather than relying on the earlier `mo.ui.array` callbacks which did not respond in the student's browser. Choosing a card updates the selected numbered marker, the route from the pre, and the local venue summary together, without an app rerun. **Group** uses two columns: a tall, scrollable chat with its message form inside the same card on the left; the SQL-backed poll and AI results/buttons on the right. The old separate member sidebar is gone. The AI buttons are still native Marimo controls and contact OpenRouter only when pressed. The Altair chart and independent SQL check remain under **Project details & SQL checks**.

The [UI checks](checks/check_ui.py) cover HTML safety and zero-vote presentation, and [chat layout checks](checks/check_chat_layout.py) now check the two-column layout. The [map regression checks](checks/test_map_and_ai_layout.py) cover the actual Folium HTML, safe links, three buttons and matching markers. In addition, automated Chromium DOM tests clicked the second and third cards: the displayed selection changed. A separate browser test with mock Leaflet markers confirmed that selecting a card changes all three marker icons, the highlighted route and the map bounds. **The test browser could not load public Leaflet CDN files, so the full tile map and real Marimo notebook still need a final check on the student's computer.** Live OpenRouter extraction and recommendation were already verified in an earlier version. See [REDESIGN_NOTES.md](docs/REDESIGN_NOTES.md).

## The person who tried it

Pending a real test with someone outside OIM6301. Complete [FEEDBACK.md](docs/FEEDBACK.md), then describe the tester, tasks, question or difficulty, and resulting change. Intended testers remain students from other master's programs in Boston, followed by friends in Spain for a later Madrid version. No external feedback is claimed yet.

## How I know these numbers are right

The [notebook check](pre2party.py), under **Project details & SQL checks** below the tabs, independently recounts the votes shown by the horizontal results bars. SQL counts votes by plan. An independent Python loop reads individual vote records and counts their IDs in a dictionary. The cell displays both answers and asserts agreement.

The [verification report](checks/verification_results.json) records 19 passing data and planning checks. Its vote example gives 0, 2 and 0 by both methods. Six plans across two groups remain six after joining venues and hosts; the membership join preserves eight rows. A message test preserves 53 rows through its author join and displays the latest 50. Two geographic formulas also agree at approximately 1.033982 km for the default host's mean group distance.

Re-run checks with:

```bash
uv run python checks/verify.py
uv run python checks/check_ai.py
uv run python pre2party.py
```

The 24 offline AI validation cases passed. Nine additional local checks in [test_ai_client.py](checks/test_ai_client.py) exercise the actual `ask_json` calling path with a simulated Anthropic client: they check the model ID, system and user messages, token counts, allowed answers, invented-plan rejection, malformed replies and safe handling of rejected keys, rate limits and timeouts. They do **not** contact OpenRouter and do not demonstrate model accuracy.

**Live AI check completed on the student's computer before this visual redesign:** `uv run python checks/check_ai.py --smoke` made two OpenRouter requests (preference extraction and a recommendation among test candidates); both returned PASS. The JSON report was saved locally but is not included in this ZIP. The user also tested both AI actions in the running Marimo app: it understood `pub` and `2 km`, then selected Emmet’s after the filters were applied. An optional broader evaluation is `uv run python checks/check_ai.py --live` (12 further API calls; **not yet performed**). An exhaustive UI test, external-user test and Render deployment remain pending.

## Your SQL join and your AI step

The [main SQL cell](pre2party.py) joins `plans` to `venues` on `venue_id`, then to `users` on `host_id = user_id`. Plans store IDs; the other tables supply names, coordinates and websites for the interface. Primary keys allow exactly one venue and host per plan. The cell counts before and after both joins and asserts equal row counts.

A separate query counts votes with `GROUP BY plan_id`. Python associates totals with options, displaying zero for options without votes. [messages_of](planner.py#L185) joins messages to users to show the author's name and checks row counts before limiting the display. User values enter queries through `?` parameters, separate from SQL text.

In Group, Send saves a message without calling AI. The **group poll** and **AI recommendations** panels share the right-hand column beside the tall chat; [Ask AI about my last message](pre2party.py) sends only the current demo profile's latest message to [extract_preferences](ai.py#L148), through OpenRouter using the class's Anthropic-client pattern. The response contains venue type, optional distance, unsupported preferences and a clarification flag. Validation checks exact fields, allowed categories, types and a finite distance from 0.1 to 30 km. Apply reviewed filters uses the result after review.

Python chooses the attending volunteer with the lowest mean straight-line distance from the group, then offers up to three closest matching venues. [Suggest a place](pre2party.py) sends those candidates and the applied request to [recommend_plan](ai.py#L191). The reply must name an existing plan ID and an allowed reason; distance claims are checked. Choose the suggested option in Map using Show on map.

The model receives no coordinates or full chat history. Suggestions include venue names and types, fictional host names and calculated distances. AI generates no SQL or distance calculations. Missing keys, invalid replies and API errors leave manual controls available. Requests show token usage. Prices, music, current opening status and tickets cannot be reliably filtered from this snapshot. **The student has now tested both live AI actions** with the class key and checked the in-app result against the displayed shortlist. [AI_SETUP_ES.md](docs/AI_SETUP_ES.md) explains how to reproduce the tests and interpret failures.

## The verification question

AI helped draft the code. Independent vote counts and row-count assertions check that plausible outputs have not duplicated or lost records. A Marimo kernel test also exposed an empty-search error: disabled dropdowns still required a selection. [The selectors](pre2party.py) now allow no selection when there are no options.

The [interaction report](checks/notebook_event_results.json) records 55 passing Marimo kernel checks on an **earlier screen layout**, including messages, profile changes, voting and requested AI actions. The data and AI logic remains unchanged. For the updated Group tab, the [offline UI checks](checks/check_ui.py) passed, covering zero-vote labels, proportions and safe chat text. The [chat-layout script](checks/check_chat_layout.py) checks the enlarged conversation, attached composer, right-hand poll/AI column, SQL data references and mobile styles. The [map selection test](checks/test_map_and_ai_layout.py) checks that the cards and their map markers are emitted together, with safe data and valid in-browser selection logic. Headless Chromium click tests verified the HTML selection and mocked Leaflet marker/route updates. This does **not** replace checking the full notebook in a real Marimo browser. These offline checks and the nine fake-client API tests are separate from the **live OpenRouter smoke test**, which the student subsequently ran successfully. Screenshots from the earlier Marimo app also show both AI actions working. A systematic browser test of all controls, the outside-user trial and the public Render deployment remain pending.

**Live AI verification:** I first reviewed the extracted values before applying them: `venue_type = pub` and `max_distance_km = 2`. After applying these filters, the three options displayed were **Emmet’s, Hub Pub and Good Life**. The AI recommended **Option 1 — Emmet’s**. I checked that Emmet’s was actually in the filtered shortlist, rather than accepting a new or invented venue from the model. The app also validates the returned plan ID against the available options. This confirms that the response was constrained to the displayed data; it does not independently verify live venue hours or prices.

## Going further

This version adds a Folium map, host comparison, place cards, changeable voting and a conversation entered during the session. The seventh table stores messages with a group, member and timestamp. Database keys constrain related records; messages survive replanning, while outdated votes are removed.

The two screens follow the project idea: Map puts filters above the interactive map, with three selectable venue cards in the same browser frame. Group uses a WhatsApp-inspired two-column layout: a large scrollable conversation and attached message field on the left, with the group poll and AI recommendations stacked on the right. The notebook follows inputs, SQL and outputs; Folium, HTML/CSS and Marimo state extend the supplied basic example.

Distances are straight-line comparisons, not routes or travel times. Source geometry centers may not be entrances, and venue data is a dated snapshot. This is a session demonstration without accounts or communication between different devices. I want to continue after the course with the original roadmap, including shared chat and Madrid.

[EXPLAIN_THE_PROJECT.md](docs/EXPLAIN_THE_PROJECT.md) explains the flow in Spanish; [NEW_CONCEPTS.md](docs/NEW_CONCEPTS.md) is a glossary. [REQUIREMENTS.md](docs/REQUIREMENTS.md) tracks remaining tests, feedback, deployment and video evidence.
