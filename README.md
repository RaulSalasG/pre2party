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

I built Pre2Party to help a group of friends in Boston plan a night out. The public version is here: **https://pre2party.onrender.com/**. I have opened the Render link in an incognito browser and on my phone, and I have also tested the deployed application.

In **Map**, choose a venue type and a maximum distance, then click **Update map**. The app suggests a pre-party meeting point and shows three nearby venues. I can click a venue card to highlight it on the map and compare its location with the other options. The **Get Directions** button opens Google Maps to help me find the way to the selected venue. The distances shown in Pre2Party are straight-line estimates, not walking or driving times.

In **Group**, I can switch between example members, send messages and vote for one of the three proposed places. The chat is on the left; the poll and AI recommendations are on the right. This is a one-device demo: the messages and votes are temporary, and different visitors cannot chat with each other.

The AI can read a message such as *"We want a pub within 2 km"*, identify the preferences and recommend one of the available places. I review the extracted filters before applying them. Sending an ordinary message does not automatically call the AI.

To run the app locally, I use:

```bash
uv sync --locked
uv run python db/build.py
uv run marimo run pre2party.py
```

I can open the notebook code with `uv run marimo edit pre2party.py`. To use the AI locally, I set `OPENROUTER_API_KEY` in my `.env` file, which is excluded from GitHub. On Render, I set the same key in the environment variables.

**Walkthrough video (2:55):** [Watch my final Pre2Party demonstration on WebEx](https://babson.webex.com/babson/ldr.php?RCID=aec8bc65b59b1fdc7cf7388eda97da8c).

## The person who tried it

A friend of mine from Spain tested Pre2Party while he was visiting Boston. Because he did not know the area well, he wanted an easy way to see how to get to the places suggested by the app. He asked if I could add a button to open directions in Google Maps. Based on his feedback, I added the **Get Directions** button, which opens Google Maps for the selected venue. This makes the app more useful for people who are not familiar with Boston.

## How I know these numbers are right

The app shows the number of votes for each proposed venue. I wanted to make sure the SQL result was correct, so I calculated the votes in two different ways:

- SQL counts the votes by plan with `GROUP BY plan_id`.
- Python reads the individual vote records and counts them in a dictionary.

In **Project details & SQL checks**, the notebook shows the SQL and Python totals side by side and checks that they agree. The [verification results](checks/verification_results.json) include an example where both methods return **0, 2 and 0** votes.

I also checked that joining the six plans with venues and hosts still returns six plans, and that joining the eight membership records with users does not create extra rows. These checks help me catch duplicated or missing records.

To repeat the tests, I can run:

```bash
uv run python checks/verify.py
uv run python checks/check_ai.py
```

## My SQL join and AI step

**SQL join.** In [pre2party.py](pre2party.py), I join the `plans` table with `venues` using `venue_id`, then with `users` using the host's `user_id`. A plan stores IDs, and the joins bring in the venue name, coordinates, website and host name so that the app can display the proposed night out. I also use a separate SQL query to count votes. The notebook compares row counts before and after the joins.

**AI step.** In [ai.py](ai.py), `extract_preferences` turns a group message into a venue type and maximum distance. I review those values and apply them to the venue search. Then `recommend_plan` chooses among the actual plans already found by SQL and Python. The app checks that the plan ID returned by the model is in the current shortlist; the AI cannot invent a new venue and add it as a recommendation.

I use the OpenRouter class key and the model `deepseek/deepseek-v4.1-flash-1017`. The AI does not calculate distances or know real-time prices, crowd levels or events. Those are limitations of this prototype.

**What I tested:** On December 8, I ran `uv run python checks/check_ai.py --smoke`, and both live OpenRouter checks passed: **Extraction: PASS** and **Recommendation: PASS**. I also tried the AI inside Marimo. It understood *pub within 2 km*, applied the reviewed filters and suggested **Emmet's**, which was one of the three displayed places. Those specific OpenRouter checks were run on my computer. I have also tested the deployed application on Render.

## The verification question

I did not accept the AI recommendation without checking it. When it suggested **Option 1 - Emmet's**, I compared that name with the venues displayed after applying the pub and 2 km filters. Emmet's was present in the shortlist, so the suggestion was valid for that search. The code also rejects a recommendation if the model returns an ID that is not one of the available plans.

I also found a problem during the interface work: some venue-selection buttons did not update the map correctly. I changed how the cards interact with the map and added checks for the selected marker and route. I have also tested the deployed version on Render.

## Going further

I went beyond the basic class example by adding an interactive Folium map, a suggested pre-party host, venue comparison cards, group voting and a demo chat. I also designed two different screens: **Map** for exploring places and **Group** for making a decision together. The chat and voting are temporary and do not require real user accounts.

The venue data comes from [OpenStreetMap](https://www.openstreetmap.org/), downloaded with my [Python script](db/download_venues.py) using Overpass. The original data contained **178 records**. After removing two places without names, I kept **176 venues**: 113 bars, 52 pubs and 11 nightclubs. The real venue data is stored in [db/data](db/data), and the database is built by [db/build.py](db/build.py). The group members and their meeting locations are fictional examples.

I would like to develop Pre2Party further after the course with real group accounts, shared chat, more information about music and tickets, transport coordination and a version for Madrid. For this assignment, my priority is to keep the working prototype understandable and reliable.
