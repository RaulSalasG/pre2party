# Final project requirements

This follows the seven-page assignment PDF supplied by the student, last updated December 1, 2026. It records evidence, not a predicted grade.

## Required evidence

| Requirement | Current evidence and remaining work |
|---|---|
| Plan committed before code | The original plan is preserved. Check the existing GitHub history; the downloaded ZIP does not include commits. |
| Own relational database | db/build.py creates seven tables with primary and foreign keys. The original six remain; messages supports the session conversation. |
| Real data loaded by Python | The download script, raw snapshot and metadata preserve provenance. Cleaning keeps 176 of 178 records after removing two unnamed bars. |
| SQL joins used by the product | Plans join venues and hosts. Messages join their authors. Row counts are checked before and after joining. |
| Interactive Marimo interface and Altair chart | Map contains filters, a map and place cards. Group presents a wide chat with a nearby composer and poll on the left and optional AI on the right. The Altair chart remains in the Project details section. The 55 Marimo kernel checks passed for the previous layout; the WhatsApp-style interface passed 25 HTML and 30 chat-layout checks, plus a desktop/mobile static preview. A full new Marimo browser check remains pending. |
| Useful AI step | The user's latest message is interpreted only on request. Validated filters and constrained suggestions are implemented. All 24 offline validator checks and 9 fake-client request-path tests passed. The student already tested two live OpenRouter calls on Windows; the new chat controls need a fresh in-app check. |
| Safe user parameters | User choices and messages use `?` parameters. Invalid-input and SQL-like message cases passed. |
| Independent notebook check | Python counts individual votes independently of SQL GROUP BY. The nonzero test gives 0, 2 and 0 by both methods. |
| Required README sections | All seven sections are present. The real product/video links and tester account remain pending. |
| Person outside this course | Complete FEEDBACK.md after a real test, then describe the person's question and resulting change. |
| Going further | Map, host comparison, place cards, changeable voting and session messages are implemented. Shared real-time chat remains future work. |
| Public Render app | render.yaml is prepared; deployment and checking the actual URL remain pending. The assignment schedules deployment work in class on December 9. |
| Video of at most three minutes | VIDEO_SCRIPT.md is a guide. Record the actual walkthrough in WebEx with camera and screen. |

checks/verification_results.json records 19 passing data checks, including message constraints, group separation, join counts and retaining messages after replanning. checks/notebook_event_results.json records 55 interaction checks made with the **earlier** screen layout, using the actual Marimo kernel and session database. The AI portions used predefined local replies and the missing-key path; no live model calls were made. The nine request-path checks use a fake Anthropic client, independently of the already successful live OpenRouter smoke test on the student's computer. A redesigned HTML preview was inspected in Chromium at desktop and mobile sizes (no horizontal overflow). These tests do not replace running the new notebook in Marimo, live model evaluation or external feedback.

## Required README sections

1. The Plan, preserved from the submitted version.
2. How to use it, with the actual product and video links when ready.
3. The person who tried it, with real feedback.
4. How I know these numbers are right, with a runnable independent check.
5. Your SQL join and your AI step, with code links and explanations.
6. The verification question, with an observed check or correction.
7. Going further, with what was attempted.

## Remaining personal work

- Follow the browser check in START_HERE.md.
- The student already configured the class key and passed the live two-request AI smoke test. Keep `.env` private; verify the updated AI message controls in the redesigned Marimo chat.
- Ask someone outside OIM6301 to try the product and record what changed afterwards.
- Deploy and test the public URL. If deployment actually fails, document the failure and show the local app as permitted.
- Review the explanations in your own words and record the video.
- Add both links to the README and submit them in Canvas by December 13, 2026, at 11:59 PM, according to the supplied assignment.

## Source

[OIM6301 Final Project](https://oim6301.github.io/assignments/final-project/), supplied PDF, seven pages. Later changes announced by the instructor take precedence.
