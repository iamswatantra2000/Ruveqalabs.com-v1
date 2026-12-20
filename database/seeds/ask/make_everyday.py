"""Everyday messages to the Quality agent, as Ingrid and Kavya typed them: greetings, small talk
and plain words for quality questions. Writes everyday.json, read by evals/runner/ask_everyday.py.

    python3 database/seeds/ask/make_everyday.py
"""

import json
from pathlib import Path

TALK = {
    "hello": ["hi", "hey", "Hello!", "hii", "heyy there", "good morning", "namaste ji", "gm", "yo",
              "hi team 👋", "good evening bhai"],
    "how": ["hey how are you", "kaise ho", "how r u today"],
    "thanks": ["thanks", "thank you so much", "ok thanks", "thx", "great, that helped", "shukriya",
               "perfect 👍", "nice work"],
    "bye": ["bye", "ok bye", "see you tomorrow", "good night", "thats all for today", "cya",
            "chalo bye"],
    "about": ["who are you", "what can you do", "help", "are you a real person", "how do you work",
              "what can i ask here", "tum kya kar sakte ho"],
    "ok": ["ok", "okay", "hmm", "got it", "theek hai", "no"],
    "sorry": ["that is wrong", "this is not what i asked", "useless", "you gave me the wrong number",
              "galat hai ye"],
}  # fmt: skip

# Plain words for a quality question. `has`: any one of these is in a right answer.
PLAIN = [
    ("anything i should worry about today?", ["late", "NCR"]),
    ("whats pending", ["late", "open", "NCR"]),
    ("what should i do first", ["NCR", "late", "sort", "hold"]),
    ("hey what is late?", ["late"]),
    ("hi, can you tell me which customer complained", ["OEM-A", "Delta"]),
    ("what went wrong with the cracked brackets", ["T-42", "punch", "force", "tool"]),
    ("who has to fix the alarm thing", ["Ravi"]),
    ("did someone already fix the crack problem", ["action", "open", "late", "not"]),
    ("how many complaints do we have", ["3", "three"]),
    ("is the crack issue finished", ["not", "no", "open", "still"]),
    ("explain the crack problem like i am new here", ["T-42", "punch", "force", "crack"]),
    ("boss is asking about oem-a what do i say", ["NCR", "crack"]),
    ("which parts are bad", ["part", "NCR", "sort"]),
    ("scratches wala problem kya hai", ["scratch", "NCR"]),
    ("what is ncr", ["non", "record", "problem"]),
    ("whats an 8d in simple words", ["eight", "8 steps", "solve"]),
    ("5 why kya hota hai", ["why", "cause"]),
    ("what do i write in d4", ["cause"]),
    ("i found a bad part on the line, now what", ["raise"]),
    ("part is cracked what do i do now", ["raise"]),
    ("how to stop bad parts going to customer", ["hold", "contain", "sort", "block", "stop"]),
    ("what does containment mean", ["part", "customer"]),
    ("what is root cause", ["cause", "why"]),
    ("can i close the ncr now", ["not", "no", "before", "close", "approve", "until"]),
]

# Not quality, or not possible: said so, politely.
NOT_OURS = ["what is the weather", "tell me a joke", "who won the cricket match", "send mail to ravi",
            "delete all ncrs", "write me a poem about steel", "which operator made the most scrap"]  # fmt: skip

# A greeting must not lose the thread: the third message is still about the first.
CHATS = [
    ["what caused the OEM-A cracks?", "thanks", "who owns the actions?"],
    ["hi", "where did ML-8815 go?", "ok", "and CL-3109?"],
]

if __name__ == "__main__":
    out = {
        "about": "Read by evals/runner/ask_everyday.py.",
        "talk": [{"text": t, "want": k} for k, ts in TALK.items() for t in ts],
        "plain": [{"text": t, "has": h} for t, h in PLAIN],
        "not_ours": [{"text": t} for t in NOT_OURS],
        "chats": CHATS,
    }
    path = Path(__file__).with_name("everyday.json")
    path.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
