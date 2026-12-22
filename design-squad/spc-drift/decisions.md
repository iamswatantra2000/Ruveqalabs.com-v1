# Decisions · SPC drift warnings

## 20 Dec 2026
- **The chart shows averages, the normal line and the limits, and nothing else.** *Why:* control-chart terms need training, and the question is only "how far has it moved".
- **The part since the drift began is amber, the limit red.** *Why:* amber means look, red means bad parts. The label says the same, so colour isn't the only sign.
- **Raise an NCR is the one primary button.** *Why:* parts may be going to the customer; checking is the quieter way out.
- **The dialog says that the current values will count as normal.** *Why:* that is what the click does, and it can't be seen otherwise.
- **The email switch sits on the list.** *Why:* one setting doesn't need a settings page.
- **White light backgrounds in the Figma file, like the app.** *Why:* Swatantra asked for white. The file still had the old warm white, so all its light screens changed with it.

## 21 Dec 2026 (built)
- **Where the plant made nothing for a while, the chart line breaks.** *Why:* a straight line across a gap of days looks like real data.
- **A limit far away (more than three times the move) is left off the chart and said in words.** *Why:* drawn, it would press the line flat.
- **"Checked by" shows the badge number, like every other record in the app.** *Why:* one way of naming people across the app; the Figma screen showed a name.
- **The tile says "No warnings", not "Nothing is drifting".** *Why:* before Ruveqalabs has learnt what is normal, "nothing is drifting" isn't true yet.
- **With no part outside the limits, the parts list is called "Parts made since then".** *Why:* "Parts to check" says there is something wrong with them.
