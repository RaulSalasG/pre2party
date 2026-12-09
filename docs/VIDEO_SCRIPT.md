# Pre2Party walkthrough

Target: about 2 minutes 45 seconds including clicks. Rehearse and stay below three minutes. Record in WebEx with your camera on and screen shared. Replace bracketed passages with actual evidence.

Before recording, choose Friday crew and Alex. Send a real preference, request the AI interpretation, apply its filters and request a suggestion. Then record one vote for Option 2 as Alex and keep that profile selected. Keep the app, query/AI code and numerical check ready. Changing filters clears votes, so change only Show on map during the first part. If deployment actually failed, use the local app and briefly explain why.

## 0:00–0:35 Use the product

Show Map, its filters and the place cards. Change Show on map. Switch to Group and show the message bubbles and horizontal voting results.

“Pre2Party helps friends decide where to meet before going out and which venue to visit afterwards. The venues come from OpenStreetMap; the people and meeting points are fictional examples.

Map puts filters above the map and suggested places below it. Here I change the selected place. Group contains messages, voting and AI help. Messages belong to this device's session; they are not shared between visitors.”

## 0:35–1:05 Explain the AI step

In the Group chat, find the **Pre2Party AI** message and show the actual message and validated result. Use the AI message inside the conversation and point to Ask AI about my last message, Apply reviewed filters and Suggest a place. Briefly show the call and validation code.

“Sending a message does not call AI. When requested, the model reads only my selected profile's latest message and extracts the venue type and distance. The code validates those values before I apply them.

The second call recommends an existing plan from the shortlist. It cannot invent a venue. Python calculates the distances.”

## 1:05–1:40 Explain the join

Show the main query and its keys in pre2party.py.

“This query joins plans to venues using venue_id and to users using the host's ID. Plans store references; the other tables supply the details shown in the map and cards.

Each key matches one row. The check reports [actual number] plans before and [actual number] after both joins. User choices are passed separately as question-mark parameters.”

## 1:40–2:10 Show the independent check

Open Project details & SQL checks below the tabs. Show Python, SQL and Agree.

“SQL groups votes by plan and counts them. An independent Python loop counts the individual vote records again. Both give [actual totals], and an assertion checks agreement.

Changing a vote replaces the previous choice instead of adding another vote. Updating plans clears outdated votes but keeps the messages.”

## 2:10–2:45 Feedback and future work

Show Group briefly and finish on Map. Complete this only after a real external test.

“[Tester description], who is not taking this course, tried [actual task]. They asked [actual question]. I changed [actual change] and checked [actual outcome].

For going further, I added the interactive map, host comparison, messages and voting. I want to continue after the course with accounts, shared real-time chat, transport coordination and Madrid.”

## Before recording

- Use actual AI results, vote totals and feedback.
- Keep the key and .env out of the recording.
- Share the WebEx recording with zli@babson.edu, add its link to the README and submit it in Canvas.
