# Reading the code

The core uses functions, lists, dictionaries, loops, parameterized SQL, Marimo inputs and Altair charts, as in the class examples. These pieces support the map and session behavior.

| Piece | Plain explanation |
|---|---|
| `Path` | Builds file paths that work on Windows and Linux. |
| Primary and foreign keys | Identify one row and require related IDs to exist. |
| `?` in SQL | Passes a user's value separately from the query text. |
| Correlated subquery | Counts votes for the current plan, using that plan's group and ID. It returns one count without adding extra plan rows. |
| JSON | A text format for sending dictionaries and lists to the AI service. |
| Environment variable | Supplies settings such as the API key outside the source code. |
| `mo.state` | Keeps a value in the active Marimo session so an action can update it. |
| Callback function | Runs when someone clicks a button or changes an input. |
| DuckDB `:memory:` | Holds a temporary database for the current visitor. |
| Folium | Builds an interactive Leaflet map using Python. |
| Haversine distance | Estimates straight-line distance over Earth's surface from two coordinate pairs. |
| HTML escaping | Displays a venue name as text instead of interpreting it as page code. |
| `assert` | Fails a check when its expected condition is false. |

## The main join

Each plan stores a venue ID and host ID. The join finds that venue's details in `venues` and that person's details in `users`. Their primary keys allow one match each, so the number of plan rows should stay the same. The notebook counts before and after to check this.

Votes are counted in a separate subquery for each plan. Joining every individual vote directly could repeat a plan's details. The independent check reads the raw vote rows and counts them again with a Python dictionary.

## The AI step

The model interprets the sentence. The code checks the reply's fields, types and allowed values. After the user reviews it, supported values become filters. SQL retrieves records and Python calculates distances. A second model call must choose an ID from the existing shortlist and an allowed reason. Numerical distance claims are checked against the shortlist.

No coordinates are sent to the model. The recommendation receives venue names and types, fictional host names and calculated distances. API failures leave manual controls available.

## The map and hosts

The host comparison uses the average distance from all attending friends to each volunteer. The host's own distance is zero. The smallest average wins; ties use the longest individual distance and then the host ID. Up to three closest venues of the requested type and within the chosen radius become plans.

The lines are straight-line comparisons. They are not walking routes or estimates of travel time. Missing venue prices, music and opening status are not invented.

## The demo session

`db/build.py` creates the project's database file. The app uses the same schema and CSV loader to create a separate in-memory database for each visitor. This avoids sharing votes between unrelated visitors. Closing or resetting the session can lose the changes. A real shared chat and persistent accounts belong to the future plan.

## References

- [DuckDB SQL](https://duckdb.org/docs/stable/sql/introduction).
- [Marimo state](https://docs.marimo.io/api/state/).
- [Folium](https://python-visualization.github.io/folium/latest/).
- [OpenStreetMap data](https://www.openstreetmap.org/copyright).
