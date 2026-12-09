# Reading the code

The core follows the supplied examples: functions, loops, lists, dictionaries, parameterized SQL, Marimo inputs and Altair charts. Folium, HTML/CSS and Marimo state are additions; that does not mean they were taught in class.

| Piece | Plain explanation |
|---|---|
| Primary and foreign keys | Identify one row and require related IDs to exist. |
| `?` in SQL | Passes a user's value separately from the query text. |
| `GROUP BY plan_id` | Collects each plan's vote rows so SQL can count them. |
| `ORDER BY` and `LIMIT` | Select the latest messages and restrict how many are displayed. |
| JSON | Sends dictionaries and lists to and from the AI service as text. |
| Environment variable | Supplies settings such as the API key outside the source code. |
| `mo.state` | Keeps group settings/results and the current tab during the session. |
| `mo.ui.run_button` | Starts an AI request only when clicked. |
| Callback | Runs a function when a form is submitted or a button is clicked. |
| DuckDB `:memory:` | Holds a temporary database for this visitor. |
| Folium | Builds the interactive map from Python. |
| Haversine distance | Estimates straight-line distance over Earth's surface between coordinates. |
| HTML escaping | Displays a message or venue name as text rather than page code. |
| `assert` | Fails a check if its expected condition is false. |

## Joins and counts

A plan stores a venue ID and host ID. The main join finds their details in venues and users. Their primary keys allow one match each; counting before and after checks that the number of plans stays the same.

The message query joins messages to users to display an author's name. It checks the row count before displaying the latest 50. This display limit does not delete older messages.

Votes are counted separately with GROUP BY. A Python dictionary associates each total with an option and supplies zero for options with no votes. The independent check reads individual votes and counts them again in another dictionary.

## The AI step

Send stores a message without contacting the model. Ask AI about my last message sends only the current profile's latest message. The response is checked for fields, types and allowed values. Apply reviewed filters uses accepted values to rebuild plans.

Suggest a place makes a separate request using the applied message and the available plans. It must return an existing plan ID and an allowed reason. Numerical distance claims are checked. The user then finds that option in Map.

No coordinates or full chat history are sent. The suggestion receives venue names and types, example host names and calculated distances. Without a working key, manual filters, messaging and voting remain available.

## The map and display

Python chooses the attending volunteer with the smallest average group distance, then up to three closest venues matching the filters. These are straight-line comparisons, not routes or travel times.

views.py renders headings, chat bubbles and place cards. assets/style.css controls their appearance. map_view.py builds the Folium map. Keeping these helpers separate lets the notebook focus on inputs, queries and results.

## The session

The database has seven tables, including messages. db/build.py and the app use the same schema and loader. Each visitor gets a separate in-memory database. Notebook 08 also demonstrates a temporary database; coordinating the interactive session is the added part here.

Messages start empty. Demo member selects the example author for writing and voting, without authenticating a real account. Changing plans removes old votes but preserves messages. The session can end or reset, losing these changes. Shared real-time chat and persistent accounts remain future work.

## References

- [DuckDB SQL](https://duckdb.org/docs/stable/sql/introduction).
- [Marimo state](https://docs.marimo.io/api/state/).
- [Folium](https://python-visualization.github.io/folium/latest/).
- [OpenStreetMap data](https://www.openstreetmap.org/copyright).
