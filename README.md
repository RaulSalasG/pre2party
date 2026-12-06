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

1. Open this folder in a terminal.
2. `uv sync`
3. `uv run marimo run <your-notebook>.py`, with the path to your notebook in place of `<your-notebook>.py`, angle brackets included.
