# Reading the code

The core follows the class examples: functions, loops, lists, dictionaries, parameterized SQL, Marimo inputs and Altair charts. Folium, HTML/CSS and Marimo state are additions; their presence in this project does not mean they were taught in class.

| Piece | Plain explanation |
|---|---|
| `Path` | Builds file paths that work on Windows and Linux. |
| Primary and foreign keys | Identify one row and require related IDs to exist. |
| `?` in SQL | Passes a user's value separately from the query text. |
| `GROUP BY plan_id` | Collects the vote rows for each plan so SQL can count them. |
| JSON | A text format for sending dictionaries and lists to the AI service. |
| Environment variable | Supplies settings such as the API key outside the source code. |
| `mo.state` | Keeps a value in the active session. This app has two: group settings/results and the current tab. |
| `mo.ui.run_button` | Runs the recommendation when clicked, rather than making an API call for every ordinary input change. |
| Callback function | Runs when someone clicks a button or changes an input. |
| DuckDB `:memory:` | Holds a temporary database for the current visitor. |
| Folium | Builds an interactive Leaflet map using Python. |
| Haversine distance | Estimates straight-line distance over Earth's surface from two coordinate pairs. |
| HTML escaping | Displays a venue name as text instead of interpreting it as page code. |
| `assert` | Fails a check when its expected condition is false. |

## The main join

Each plan stores a venue ID and host ID. The join finds that venue's details in `venues` and that person's details in `users`. Their primary keys allow one match each, so the number of plan rows should stay the same. The notebook counts before and after to check this.

Votes are counted in a separate SQL query with `GROUP BY plan_id`. A Python dictionary associates each SQL total with its option and supplies zero for options with no votes. The independent check reads the individual vote rows and counts them again in a different dictionary.

## The AI step

The model interprets the sentence. The code checks the reply's fields, types and allowed values. After the user reviews it, supported values become filters. SQL retrieves records and Python calculates distances. A second model call must choose an ID from the existing shortlist and an allowed reason. Numerical distance claims are checked against the shortlist. The reply names an option; the user selects it in Explore an option to display it on the map.

No coordinates are sent to the model. The recommendation receives venue names and types, fictional host names and calculated distances. API failures leave manual controls available.

## The map and hosts

The host comparison uses the average distance from all attending friends to each volunteer. The host's own distance is zero. The smallest average wins; ties use the longest individual distance and then the host ID. Up to three closest venues of the requested type and within the chosen radius become plans.

The lines are straight-line comparisons. They are not walking routes or estimates of travel time. Missing venue prices, music and opening status are not invented.

The display helpers in `views.py` contain the header, venue card and footer. `assets/style.css` controls their appearance, while `map_view.py` builds the Folium map. They are separated so the notebook focuses on inputs, queries and outputs.

## The demo session

`db/build.py` creates the project's database file. The app uses the same schema and CSV loader to create a separate in-memory database for each visitor. Notebook 08 also demonstrates a temporary database; coordinating an interactive visitor session is the added part here. This avoids sharing votes between unrelated visitors. Closing or resetting the session can lose the changes. A real shared chat and persistent accounts belong to the future plan.

## References

- [DuckDB SQL](https://duckdb.org/docs/stable/sql/introduction).
- [Marimo state](https://docs.marimo.io/api/state/).
- [Folium](https://python-visualization.github.io/folium/latest/).
- [OpenStreetMap data](https://www.openstreetmap.org/copyright).
