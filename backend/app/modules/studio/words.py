"""Plain words for a process, written by code from its settings. Always true, always there: the AI
explanation (slice 1.4) comes on top of these, never in place of them."""

from app.modules.studio.graph import Station, Step, assignment

UNITS = {"nm": "Nm", "kn": "kN", "c": "°C", "mm": "mm", "bar": "bar", "kg": "kg", "s": "s"}


def _split(name: str) -> tuple[str, str]:
    """("fail count", "") or ("torque", "Nm")."""
    words = name.strip("_").split("_")
    if len(words) > 1 and words[-1].lower() in UNITS:
        return " ".join(words[:-1]), UNITS[words[-1].lower()]
    return " ".join(words), ""


def label(name: str) -> str:
    text = _split(name)[0]
    return text[:1].upper() + text[1:]


def unit(name: str) -> str:
    return _split(name)[1]


def _lower(name: str) -> str:
    return _split(name)[0]


def limits(s: Step) -> str | None:
    """ "43 to 47 Nm", "at least 165 kN", or None without limits."""
    low, high = s.settings.get("min"), s.settings.get("max")
    u = unit(s.settings.get("value", ""))
    tail = f" {u}" if u else ""
    if low is not None and high is not None:
        return f"{low} to {high}{tail}"
    if low is not None:
        return f"at least {low}{tail}"
    return f"at most {high}{tail}" if high is not None else None


def detail(s: Step) -> str:
    """The short line under a step's name."""
    a = s.settings
    match s.kind:
        case "scan":
            return f"reads the {_lower(a['sets'])}" if "sets" in a else "reads a code"
        case "read":
            return "asks the MES" if "query" in a else "from the machine"
        case "check":
            return limits(s) or ("asks the MES" if "service" in a else "pass or fail")
        case "screen":
            return f"up to {a['tries']} tries" if "tries" in a else "operator screen"
        case "send":
            return "to the MES"
        case "machine":
            return "starts the machine"
        case "hold":
            return "stops the station"
        case "release":
            return f"by a {a['role']}" if "role" in a else "starts the station"
    return "not understood"


def when(text: str) -> str:
    """ "fail_count >= 2" as "the fail count is 2 or more"; anything else word for word."""
    part = text.split()
    ends = {
        ">=": "{} or more",
        "<=": "{} or less",
        ">": "more than {}",
        "<": "less than {}",
        "==": "{}",
    }
    if len(part) == 3 and part[1] in ends and part[0].replace("_", "").isalpha():
        return f"the {_lower(part[0])} is {ends[part[1]].format(part[2])}"
    return f"“{text}” is true"


def does(name: str, how: str) -> str:
    return {
        "add": f"adds to the {_lower(name)}",
        "back": f"sets the {_lower(name)} back to zero",
        "set": f"sets the {_lower(name)}",
    }[how]


def says(station: Station, s: Step) -> list[str]:
    """What the step does, in one to three sentences."""
    a = s.settings
    out: list[str] = []
    match s.kind:
        case "scan":
            out.append(f"Scans the {_lower(a['sets'])}." if "sets" in a else "Scans a code.")
        case "read":
            what = _lower(a["sets"]) if "sets" in a else "a value"
            where = f"from “{a.get('tag', 'a machine')}”"
            if "query" in a:
                where = f"with the query “{a['query']}”"
            out.append(f"Reads the {what} {where}.")
        case "check":
            lim = limits(s)
            if lim and "value" in a:
                out.append(f"Checks that the {_lower(a['value'])} is {lim}.")
            elif "service" in a:
                out.append(f"Asks the MES with “{a['service']}”.")
            else:
                out.append("Checks the part.")
            for key, word in (("on_pass", "pass"), ("on_fail", "fail")):
                did = assignment(a[key]) if key in a else None
                if did:
                    out.append(f"On a {word} it {does(*did[0])}.")
            if not any(k.source == s.id and k.when == "fail" for k in station.links):
                out.append("If it fails, the part stops here.")
        case "screen":
            out.append(f"Shows the operator: “{a.get('text', 'a screen without text')}”.")
            if "sets" in a:
                out.append(f"The answer sets the {_lower(a['sets'])}.")
            if "tries" in a:
                out.append(f"The operator gets up to {a['tries']} tries.")
        case "send":
            out.append(f"Tells the MES with “{a.get('service', 'a service')}”.")
        case "machine":
            out.append(f"Starts the machine through “{a.get('tag', 'a signal')}”.")
        case "hold":
            cond = f" when {when(a['when'])}" if "when" in a else ""
            out.append(f"Stops the station{cond}.")
        case "release":
            who = f"A {a['role']}" if "role" in a else "Someone"
            back = f" and sets the {_lower(a['resets'])} back to zero" if "resets" in a else ""
            out.append(f"{who} starts the station again{back}.")
        case _:
            out.append("Studio doesn't know this kind of step yet. Its settings are under Rules.")
    return out


def operator_sees(s: Step) -> str | None:
    if s.kind == "screen":
        return s.settings.get("text")
    return None
