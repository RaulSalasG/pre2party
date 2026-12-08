# Pre2Party walkthrough

Target: 2 minutes 45 seconds, including clicks. Rehearse with a timer and stay below three minutes. Record in WebEx with your camera on and screen shared. Replace every bracketed passage with real evidence.

Before recording, run a real AI request, review and apply its filters, then request a suggestion. Record two votes for Option 2 in Group. Keep those results ready to show; do not change filters afterwards because that clears votes. Open the app, SQL/AI code and numerical check in advance. If the public deploy actually failed, use the local app and briefly explain the failure.

## 0:00–0:35 Use the product

Show Plan & Map. Change Explore an option so the marker and card visibly update. Show the website link and the two tabs.

“Pre2Party helps friends decide where to meet before going out and which venue to visit afterwards. This first version covers Boston. The venues come from OpenStreetMap; people and meeting points are fictional examples.

The app compares willing hosts and offers three nearby venues. Here I change the option on the map. I can open the venue's website. Distances are straight-line comparisons, not travel times.”

## 0:35–1:05 Show the AI step

Show the actual Ask AI result, Apply reviewed filters and the result of Suggest an option with AI. Choose the suggested option in Explore an option. Show the notebook call and the validator in ai.py.

“I described the night in a sentence. The model extracted a venue type and distance. The program checked the fields, types and allowed values, and I reviewed them before applying the filters.

The second call chose an existing plan from our shortlist. It cannot create a new venue. Missing prices and music remain unknown.”

## 1:05–1:40 Explain the join

Show the main query in pre2party.py and point to venue_id, host_id and the parameters.

“This query joins plans to venues using venue_id and to users using the host's ID. Plans store these IDs; the other tables supply names and coordinates for the interface.

Each ID matches one row. The check reports [actual number] plans before and [actual number] after both joins. Question-mark parameters pass user choices as values.”

## 1:40–2:10 Show an independent check

Open Group → Check the numbers and show the Python/SQL columns and Agree. Use the actual displayed vote totals.

“SQL uses GROUP BY to count votes for each plan. A separate Python loop counts individual vote records again, using a dictionary. Both give [actual totals], and the assertion confirms agreement.

This is independent of SQL's counting method. The row-count check also checks that the joins preserve the plans.”

## 2:10–2:45 Feedback and future work

Show Group and finish on the map. Fill this passage only after the external test.

“[Tester description], who is not taking this course, tried [actual task]. They asked [actual question]. I changed [actual change] and checked [actual outcome].

For going further, I added the interactive map, host comparison and changeable votes. Changes belong to this demo session. I want to continue after the course with private groups, chat, shared transport and Madrid.”

## Before recording

- Use actual AI output and vote totals.
- Complete the tester account and show the same change described in the README.
- Keep the key and .env out of the recording.
- Share the WebEx recording with zli@babson.edu, add its link to the README and submit it in Canvas.
