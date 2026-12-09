# Pre2Party — latest screen redesign

This is an improved version of the user's original two-screen sketch. The project remains a Marimo notebook with one in-memory DuckDB database per visitor.

## What changed

- **Map:** bigger map, type/distance filters above it, place selector and cards below it; the friend/host settings are in one collapsible section.
- **Group chat:** distinct, left/right bubbles and a visible empty-chat prompt. Messages are attributed to the selected demo member. The composer is at the bottom of Group, as in the sketch.
- **Votes:** three full-width horizontal bars; each shows its venue and vote count even when nobody has voted. When there is a tie, both leading venues are marked. The optional Altair chart and the original SQL/Python cross-check remain under Project details & SQL checks.
- **AI:** a separate optional accordion, instead of a large disabled gray button. Without a key, the manual product still works. With a key, the user opens the accordion, reviews the AI interpretation and optionally asks for a venue recommendation.
- **Appearance:** style rules accompany each HTML component, so dark Marimo theme or isolated style scopes should not leave text unreadable. Color contrast and mobile widths were checked in a static browser preview.

## How to try it

1. In VS Code, stop the previous app with `Ctrl + C`.
2. Update the project files from this ZIP. **Keep your `.git` folder** and your local `.env` if you have one.
3. Run `uv sync --locked`, `uv run python db/build.py` and `uv run marimo run pre2party.py`, in that order.
4. Open Group. Choose a demo member, send a message, vote and change your choice. Check that every venue has a readable count and all votes sum correctly.
5. Open Project details & SQL checks to compare the Python count and the SQL `GROUP BY`. Test a different group and return to the first.
6. If you have the class OpenRouter key, configure `.env`, restart the app, open the optional AI section and request a suggestion. Never commit or send your key.

## Verification and limits

- The new HTML components passed **25/25 offline UI tests** in `checks/check_ui.py`, including zero votes, ties, escaping user messages, links and missing keys.
- A static **layout preview**, not a running Marimo app, was rendered at desktop and 375 px mobile widths with Chromium. The mobile version had no horizontal overflow.
- The previously supplied reports for database (19 tests), AI validation (24) and Marimo interactions (55) were made **before** this redesign. They remain useful regression evidence but are **not a claim that the new layout was run end-to-end here**.
- The current environment could not install Python 3.14 and its packages, so real Marimo runtime and API checks need to be performed on the user's computer. See `START_HERE.md` for exact steps.
- This is a **one-device demo**, not shared chat. Changing a group's plan resets its votes. Host locations are fictional, and distances are straight-line. Venue hours, prices and music are not guaranteed.
