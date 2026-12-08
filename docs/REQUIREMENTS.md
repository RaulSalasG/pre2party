# Final project requirements

This checklist follows the seven-page assignment PDF supplied by the student, last updated December 1, 2026. A passing check means there is evidence. It does not predict a grade.

## Required evidence

| Requirement | Evidence and current status |
|---|---|
| Plan committed before implementation | The original plan text is preserved. Check the existing repository history; the downloaded ZIP does not contain commits. |
| Own relational database | `db/build.py` builds six tables with primary and foreign keys. The build passed. Each app session uses the same schema and CSV loader in memory. |
| Real data loaded by Python | `db/download_venues.py`, the raw snapshot and metadata preserve provenance. The download contains 178 records; 176 remain after removing two unnamed bars. Cleaning is reproducible. |
| SQL joins used by the product | The notebook joins plans to venues and hosts. The notebook check preserves 3 rows; the automated check preserves 6 rows across both groups. |
| Interactive Marimo interface and Altair chart | The two tabs, controls, map and chart are implemented. Marimo validation, notebook execution and 39 kernel interaction checks passed. Visual browser clicks remain pending. |
| Useful AI step | Extraction and constrained recommendation are implemented. All 24 offline validator checks passed. Real API responses and the live evaluation remain pending the class key. |
| Safe user parameters | Queries use `?` parameters. Invalid-input and SQL-injection cases passed. |
| Independent numerical check in a notebook cell | Python counts raw votes separately from SQL. A nonzero automated example agrees at 0, 2 and 0 votes. The notebook cell runs and asserts agreement. |
| README sections 2 through 7 | All sections are present with code links. Actual product/video links and the tester account still need completion. |
| Person outside this course | Pending a real test, recorded question and resulting change. Use `FEEDBACK.md`. |
| Going further | Implemented: interactive map, host-distance comparison, generated options and changeable voting. Limitations are explained in the README. |
| Public Render app | `render.yaml` is prepared. Deployment and opening the actual URL remain pending. |
| Video of at most three minutes | `VIDEO_SCRIPT.md` is a guide, not a recording. Record in WebEx with camera and screen, using actual evidence. |

The development gate passed dependency synchronization, database build, 15 data/planning checks, 24 offline AI checks, Marimo validation and notebook execution. `checks/verification_results.json` stores the data checks. `checks/notebook_event_results.json` records 39 passing kernel interaction checks with zero runtime errors. Its AI tests use predefined local replies and the missing-key path; there were zero live model calls. These checks do not replace a visual browser test, live AI evaluation or external feedback.

## README sections

1. The Plan, preserved from the submitted version.
2. How to use it, including the actual product and video links when ready.
3. The person who tried it, using real feedback.
4. How I know these numbers are right, with a runnable independent check.
5. Your SQL join and your AI step, with code links and explanations.
6. The verification question, with an observed check or correction.
7. Going further, with the work attempted.

Accounts, real-time chat, live location sharing, ticket inventory and payments remain future ideas.

## Remaining personal work

- Follow the two-minute browser check in `START_HERE.md`.
- Run the AI with the class key and inspect the real results.
- Ask someone outside OIM6301 to try the app; record what they asked and what changed.
- Deploy and test the public URL. If deployment actually fails, document the failure and demonstrate the local app as the assignment allows.
- Review the explanations in your own words, record the video and add both real links to the README.
- Submit the product and video links in Canvas by December 13, 2026, at 11:59 PM, according to the supplied assignment.

## Source

[OIM6301 Final Project](https://oim6301.github.io/assignments/final-project/), supplied PDF, seven pages. Later changes announced by the instructor take precedence over this copy.
