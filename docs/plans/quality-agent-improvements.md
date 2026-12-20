# Quality agent: improvements from the joint test session

20 Dec 2026 · Testers: Ingrid (senior quality engineer), Kavya (junior quality engineer) · Notes: Nikhil (AI, chair for this), Vikram, Kiran, Elena

**How it was tested:** 78 everyday messages and two short chats, typed the way people talk ("whats pending", "scratches wala problem kya hai", "hey", "bye"), on fake data, with the real AI. Claude played the testers, so this doesn't replace a real engineer trying it. Set: `database/seeds/ask/everyday.json`. Every answer: `evals/reports/ask-everyday-haiku-5-5.md`.

| | Before | After |
|---|---|---|
| Greetings, thanks, bye, "who are you", "that's wrong" | 0 of 46 | 47 of 47 |
| Plain words for quality questions | 18 of 21 | 24 of 24 |
| Not about quality, or not allowed | 7 of 7 | 7 of 7 |

The set grew, and one expected answer was corrected, during the session.

## Fixed in this session
| Found by | What was wrong | Now |
|---|---|---|
| Kavya | "hi", "thanks" and "bye" all got the same reply or a refusal | Each gets its own short reply, at once |
| Ingrid | **"That is wrong" got an answer about something else** | It says sorry and asks for the number or other words |
| Kavya | "What's an 8D" began in the middle: "It starts with…" | Full answer. The check had taken "8D" for a part number |
| Ingrid | "I found a cracked part, what now?" sometimes listed tasks of an old NCR | Steps: hold it, raise an NCR |
| Ingrid | "How many complaints do we have" had no count | Counted by code |
| Kavya | "Which parts are bad" and "have we had scratches before" asked for days | Answered from the NCRs |
| Kavya | A chat that began with "hi" was called "hi" in Past chats | Named after the first real question |
| Kavya | The same guide showed as two buttons | One button per guide |

## Done after the quality engineers' five suggestions (20 December)
| What | Done when |
|---|---|
| **Download list (Excel)** on every answer with a list | ML-8815 gives all 4,874 parts with the part, where it is now and its dispatch note; the total matches the screen |
| **"Which parts failed?" without days** takes the last 7 days of data | The answer says so, and "all days" is one click away in the agent |

## To improve next, in this order
| # | Improvement | Why | Owner | Size |
|---|---|---|---|---|
| 1 | **Security review of what goes to the AI** (masked NCR and 8D text) | Must pass before real plant data, 22 January | Elena | M |
| 2 | **Real engineers try it.** Two or three people, 20 minutes, no help | Everything so far was tested by us | Kiran, Ingrid | S |
| 3 | **A "This is wrong" button** that keeps the question and answer for review | "That's wrong" gets an apology now, but nobody learns from it | Kiran, Aman | M |
| 4 | **Show the answer as it is written** | Answers about NCRs take about 6 seconds, up to 10 | Nikhil, Naina | M |
| 5 | **Decide how long chats are kept**, and whether an admin may ever see them | They can hold names and opinions about people | Elena | S |
| 6 | **Show the AI allowance, and warn before it runs out** | About 270 NCR questions a month per company. Then typing stops for everyone | Nikhil, Yash | S |
| 7 | **Full Hindi and Hinglish** | It understands the questions, but answers in English | Nikhil, Tara | M |
| 8 | **Raise an NCR from an answer.** Failed parts: filled in for the engineer to check. A lot: only the lot number | Saves typing, but traced parts are *suspect*, not *bad* | Kiran, Naina | M |
| 9 | Say who can explain a new place name such as "WH-2" | It tells Kavya there is a gap, but not what to do | Maya, Naina | S |

**Not planned:** jokes, weather, general chat, and changing records from the chat. *Why:* it is a work tool, and it only reads.

## Where the architects disagreed
- **Nikhil** wants 4 (speed) before 3. **Kiran** wants 3 first: a pilot needs to show us wrong answers. *Kept as 3, then 4.*
- **Vikram** asked if the AI should write the greetings. **Decided no:** fixed words are instant, free, work with the AI off and can't say anything odd.

## Decisions
- **Plain greetings are recognised by code, unusual ones by the AI. The reply is always our own words.** *Why:* speed, cost, and safety.
- **A greeting never loses the thread.** "Thanks" in between, and "who owns the actions?" still means the same NCR. *Why:* people are polite in the middle of work.
- **If the first sentence of an answer fails the check, the AI is asked once more.** *Why:* the rest rarely makes sense alone.

- **A list is never cut short.** Over 50,000 rows there is no download, and if new data arrives in between, the person is asked to try again. *Why:* a warehouse that blocks half the parts thinks it is safe.
- **Each download is recorded** (who, which question, how many rows), and the file holds no operators. *Why:* Elena's conditions: a file leaves our access control.
- **Seven days, counted back from the newest data,** not from today. *Why:* exports arrive late; "today" is often empty.

## Learnings
- The reading score sits on its limit for follow-ups: 16, 17 and 16 of 18 in three runs on 20 December, needed 17, with an unchanged prompt. "8815 kitne parts mein gaya" comes and goes. When it misses, the agent asks back; it doesn't answer wrongly. Score more than once before trusting a pass.
- On the screen "Customer" is enough. In a file someone acts on, it must say which one.
- Test a complaint, not only a question. "That is wrong" was the worst reply, and no test had tried it.
- A safety check can throw away good answers without anyone seeing. Look at what it removes, not only at what it lets through.
