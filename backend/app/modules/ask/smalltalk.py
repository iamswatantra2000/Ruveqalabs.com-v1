"""Greetings and other everyday words that ask for nothing (ADR-017).

The plain ones are known here, so they are answered at once, cost nothing and work with the AI
off. For the rest the reader (AI) only names the kind. The words said back are always ours.
"""

import re

KINDS = {
    "hello": ("Hello.", "What do you want to know?"),
    "how": ("I’m ready to help.", "What do you want to know?"),
    "thanks": ("You’re welcome.", "Ask me anything else about quality."),
    "bye": ("Goodbye.", "You can open this chat again from Past chats."),
    "ok": ("Okay.", "Ask when you need something."),
    "about": (
        "I’m the Quality agent, an AI assistant.",
        "I answer from your plant’s quality records and never change them.",
    ),
    "sorry": (
        "Sorry about that.",
        "Ask in other words, or give the NCR, lot or part number.",
    ),
}

_WORDS = {
    "hello": "hi|hello|helo|hey|yo|gm|hola|namaste|namaskar|greetings|good morning|morning"
    "|good afternoon|good evening|evening",
    "how": "how are you|how are u|how r u|how r you|how do you do|whats up|what is up|wassup|sup"
    "|kaise ho|kaise hain|kya haal hai|hows it going",
    "thanks": "thanks|thank you|thank u|thankyou|thx|thnx|tnx|ty|many thanks|shukriya|dhanyavad"
    "|dhanyawad|great|perfect|nice|good|cool|awesome|super|well done|good job|nice work"
    "|good work|that helped|very good|badhiya",
    "bye": "bye|bye bye|goodbye|good bye|cya|see you|see ya|see you later|see you tomorrow"
    "|good night|gn|alvida|thats all|that is all|thats all for today|done for today",
    "ok": "ok|okay|k|kk|hmm|hm|fine|got it|understood|i see|alright|all right|sure|theek hai"
    "|thik hai|accha|acha|yes|yeah|yep|haan|no|nope|nahi|nothing",
    "about": "who are you|who r u|what are you|what can you do|what do you do|help|help me"
    "|how do you work|what can i ask|what can i ask here|what can i ask you|are you a bot"
    "|are you a robot|are you ai|are you human|are you real|are you a real person"
    "|tum kaun ho|aap kaun ho",
    "sorry": "wrong|thats wrong|that is wrong|this is wrong|wrong answer|incorrect|not correct"
    "|thats not right|that is not right|not right|useless|bad answer|galat|galat hai"
    "|galat hai ye|ye galat hai|not what i asked|this is not what i asked"
    "|that is not what i asked|thats not what i asked",
}
_KNOWN = {w: kind for kind, words in _WORDS.items() for w in words.split("|")}
# Said around the words above without changing them: "hi team", "ok thanks bhai".
_AROUND = re.compile(
    r"\b(there|team|all|everyone|guys|sir|madam|maam|ji|bhai|bro|dear|buddy|friend|boss|agent"
    r"|please|pls|so much|very much|a lot|chalo|for now)\b"
)
_ORDER = ("sorry", "about", "bye", "thanks", "how", "hello", "ok")  # "ok thanks" is thanks


def kind_of(text: str) -> str | None:
    """Only when the whole message is small talk: "hey, what is late?" is a question."""
    low = re.sub(r"['’`]", "", text.lower())
    if re.search(r"\d", low):
        return None
    parts = [" ".join(p.split()) for p in re.split(r"[^\w\s]+", low)]
    found: set[str] = set()
    for part in parts:
        if part and not (kinds := _read(part)):
            return None
        elif part:
            found |= kinds
    if not found:
        # "👋" or "👍" alone; "???" is not small talk.
        return "hello" if "👋" in text else "ok" if re.search("[👍🙏🙂😊]", text) else None
    return next(k for k in _ORDER if k in found)


def _read(part: str) -> set[str]:
    """The kinds in one stretch of words, or nothing when a word is left over."""
    for said in (part, " ".join(_AROUND.sub(" ", part).split())):
        words = [re.sub(r"(.)\1{2,}", r"\1", w) for w in said.split()]
        words = [w if w in _KNOWN else re.sub(r"(.)\1+$", r"\1", w) for w in words]
        kinds: set[str] = set()
        while words:
            for size in range(min(6, len(words)), 0, -1):
                if kind := _KNOWN.get(" ".join(words[:size])):
                    kinds.add(kind)
                    words = words[size:]
                    break
            else:
                break
        if not words and kinds:
            return kinds
    return set()


def say(kind: str, text: str) -> list[str]:
    """What is said back: a greeting is returned as it came."""
    lead, rest = KINDS[kind]
    if kind in ("hello", "bye") and (
        m := re.search(r"\b(good (?:morning|afternoon|evening|night)|namaste)\b", text.lower())
    ):
        lead = f"{m.group(1).capitalize()}."
    return [lead, rest]
