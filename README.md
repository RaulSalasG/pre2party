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

In Plan & Map, choose a group, change the filters and press Update plans. Explore an option on the map or open its website. In Group, use Save vote and compare the chart.

Public app: pending deployment and a check of the real Render URL.

Video: pending the student's WebEx recording, at most three minutes.

Run locally from this folder:

```bash
uv sync --locked
uv run python db/build.py
uv run marimo run pre2party.py
```

Inspect cells with `uv run marimo edit pre2party.py`. Copy `.env.example` to `.env`; set `OPENROUTER_API_KEY` to the OpenRouter class key from Canvas. Keep it out of Git. `OPENROUTER_MODEL` selects the model. [render.yaml](render.yaml) configures deployment; [START_HERE.md](docs/START_HERE.md) covers setup and remaining delivery steps.

Each visitor gets a temporary in-memory database using the same six-table schema and CSV loader as db/build.py. Votes use example members on one device. Plan updates clear old votes; shared chat and live locations remain future work.

The [Python download script](db/download_venues.py) obtained OpenStreetMap bars, pubs and nightclubs within Boston through Overpass on December 6, 2026. The committed [raw snapshot](db/data/venues_raw.json) contains 178 records; cleaning removed two unnamed bars and kept 176: 113 bars, 52 pubs and 11 nightclubs. All 176 coordinate pairs became numbers; 155 use node coordinates and 21 use geometry centers. Missing values stay empty. There are 93 website links, 76 opening-hours values and no music values or ticket prices. Websites are source links, not verified ticket checkouts.

The [metadata](db/data/venues_metadata.json) records the exact query, endpoint, source timestamp, hash and cleaning counts. OpenStreetMap data is available under the [ODbL](https://www.openstreetmap.org/copyright). The eight people, two groups and meeting points are fictional, as planned.

## The person who tried it

Pending a real test with someone outside OIM6301. Complete [FEEDBACK.md](docs/FEEDBACK.md), then describe the tester, what they tried, their question or difficulty, and the change made or outcome confirmed. Intended testers remain students from other master's programs in Boston, followed by friends in Spain for a later Madrid version.

## How I know these numbers are right

The [notebook check](pre2party.py#L428), shown under Group → Check the numbers, recalculates the chart's vote totals. SQL counts votes for each plan. Separately, a Python loop reads individual vote rows and counts their plan IDs in a dictionary. The cell displays both answers and asserts that they agree; this is an independent calculation of the same displayed result.

The saved [verification report](checks/verification_results.json) contains a nonzero example: Option 1 has 0 votes, Option 2 has 2 and Option 3 has 0 in both calculations. It also records six plans across two groups before the venue join, six afterwards and six after the host join. A fresh notebook run checks three plans in its selected group, with zero votes initially. The membership join preserves all eight membership rows across both groups.

The report records 15 passing checks covering cleaning, keys, input validation, votes and replanning. Two independent distance formulas also give approximately 1.033982 km for the default host's mean group distance.

Re-run the checks with:

```bash
uv run python checks/verify.py
uv run python checks/check_ai.py
uv run python pre2party.py
```

The AI command passed 24 offline validation cases. Live model accuracy remains untested: run `uv run python checks/check_ai.py --live` with the class key and retain the actual results in `checks/ai_results.json`. A visual browser test is also pending.

## Your SQL join and your AI step

The [main SQL cell](pre2party.py#L165) joins `plans` to `venues` on `venue_id`, then to `users` on `host_id = user_id`. Plans store IDs; the other tables supply names, coordinates and websites for the interface.

Each venue and user ID is a primary key, so each plan matches exactly one venue and host. The cell counts plans before and after both joins and asserts equal row counts. Votes are counted separately for each plan using a subquery, avoiding extra plan rows from joining individual votes. Group and filter values use `?` parameters, so input is passed as data rather than inserted into SQL text.

The [AI input cell](pre2party.py#L271) calls [extract_preferences](ai.py#L148) through OpenRouter using the class's Anthropic-client pattern. Ask AI returns a venue type, optional distance, unsupported preferences and a clarification flag. Validation requires exact fields, allowed categories, correct types and a finite distance from 0.1 to 30 km. Apply reviewed filters uses the interpretation after review. Prices, music, current opening status and tickets cannot be reliably filtered.

Python chooses the attending volunteer with the smallest average straight-line distance from the group, then offers up to three closest matching venues. The [second AI cell](pre2party.py#L335), Suggest an option with AI, supplies those candidates to [recommend_plan](ai.py#L191). The reply must name an existing plan ID and an allowed reason; numerical distance claims are checked. The app creates the explanation from validated values. Coordinates are not sent: the request includes the sentence, venue names and types, fictional host names and calculated distances. AI generates no SQL and calculates no distances.

Missing keys, invalid replies and API errors produce an explanation while manual controls remain available. Requests display input and output tokens. Live AI results remain pending.

## The verification question

AI helped draft the code. Development checks covered duplicate votes, joins that multiply rows, stale plans and invented venue information. The independent vote calculation and row-count assertions provide runnable evidence, including a nonzero vote case.

A notebook run exposed a CartoDB tile-provider warning. [The map code](map_view.py) now uses OpenStreetMap tiles; the warning disappeared on rerun. This correction came from development checks. The [verification script](checks/verify.py) also checks escaped map labels and rejection of unsafe website schemes.

Run the supplied live AI evaluation and discuss its actual successes and failures before submission.

## Going further

Beyond the minimum interface, this version adds an interactive Folium map, comparison of volunteer hosts, three generated plans and changeable group votes with an Altair chart. Database constraints connect six tables and enforce one vote per group member. Empty searches produce a clear message, and changing plans clears votes for outdated options.

Distances are straight-line comparisons, not routes or travel times; geometry centers may not be entrances. OpenStreetMap is a dated, community-maintained snapshot. The session design demonstrates group decisions without accounts or persistent shared messages.

I want to keep developing Pre2Party after this course. The original plan remains my roadmap for private groups, chat, location sharing, tickets, shared transport, shopping coordination and Madrid.

[NEW_CONCEPTS.md](docs/NEW_CONCEPTS.md) explains the extra map and session concepts. Setup uses the official [Marimo CLI](https://docs.marimo.io/cli/) and [Render Python](https://render.com/docs/python-version) documentation. [REQUIREMENTS.md](docs/REQUIREMENTS.md) tracks the remaining live AI test, external feedback, deployment and video evidence.
