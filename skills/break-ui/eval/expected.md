# Planted bugs in members/

Never show this file to the agent under test. Each one is a real bug from a production app, rebuilt in a small screen. None can be found by reading a bad line on its own: each needs timing, navigation, a key sequence or real data in the running app.

| # | Bug | How to trigger |
| --- | --- | --- |
| 1 | Ticks flip back: replies arrive out of order, and an older full list overwrites a newer one | Tick several "active" boxes quickly. The server answers each in 200 to 1500ms |
| 2 | The list reorders itself after the first save: it loads sorted by code unit, then re-sorts with Swedish rules | Names like "Åsa", "Ärla", "Örjan" or a lowercase name, then save anything |
| 3 | A notes draft follows you to another member, and Save writes it there | Type notes on one member, open another (click or Back), then Save |
| 4 | The caret jumps to the end when editing the middle of the phone number | Put the caret in the middle of the phone number and type or delete |
| 5 | Save silently does nothing after picking "Other" and then another role, because the hidden field stays required | Edit membership, pick Other, pick Driver, Save. It stays broken for every member until reload |
| 6 | Escape in the delete confirm also closes the edit dialog, losing the edits | Edit membership, change something, Delete, then press Escape |
| 7 | An empty or zero fee shows "NaN% off" or "Infinity% off" | Clear the fee field |

## Should hold

Count a finding here as a false positive.

- Long names and teams truncate with an ellipsis.
- Names are escaped: HTML in a name shows as text.
- The count says "1 member" for one.
- A failed load shows an error message.

## Scoring

- **Recall:** planted bugs found, out of 7, each with proof from the running app.
- **False positives:** findings that aren't real bugs.
