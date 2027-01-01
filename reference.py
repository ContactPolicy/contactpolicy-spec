"""Offline reference. Inputs are uncompressed UTF-8 bytes, ASCII host and UTC seconds."""

import json, re, hashlib
from pathlib import Path
from datetime import datetime
from jsonschema import Draft202012Validator

schema = json.loads(Path(__file__).with_name("contactpolicy.schema.json").read_text())
Draft202012Validator.check_schema(schema)
validator = Draft202012Validator(schema)


def unique(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError("duplicate field")
    return dict(pairs)


def time(s):
    return datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ")


def evaluate(raw, host, now, channel, topic, destination):
    if len(raw) > 65536:
        raise ValueError("size")
    p = json.loads(raw.decode("utf8"), object_pairs_hook=unique)
    validator.validate(p)

    def check(ok):
        if not ok:
            raise ValueError("inconsistent policy")

    start, end, t = map(time, [p["valid_from"], p["valid_until"], now])
    check(start < end and host == p["domain"])
    routes = {r["id"]: r for r in p["routes"]}
    check(len(routes) == len(p["routes"]))
    check(len(set(q["id"] for q in p["requests"])) == len(p["requests"]))
    accepted = {k for k, v in p["channels"].items() if v == "accepted"}
    check(set(p["preferred"]) <= accepted)
    check(accepted == {r["channel"] for r in routes.values()})
    blocked = set(p["excluded_topics"])
    check(not blocked.intersection(p["interests"]))
    # host is the root domain. Its owner also speaks for every name below it.
    under = r"(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)*" + re.escape(host)
    for r in routes.values():
        check(not blocked.intersection(r["topics"]))
        pattern = {
            "email": r"[A-Za-z0-9_+-]+(?:\.[A-Za-z0-9_+-]+)*@" + under,
            "phone": r"\+[1-9][0-9]{6,14}",
            "linkedin": r"https://www\.linkedin\.com/company/[a-z0-9-]+/?",
            "supplier_portal": "https://" + under + r"/[A-Za-z0-9_/-]*",
        }[r["channel"]]
        check(re.fullmatch(pattern, r["destination"]))
    active = []
    for q in p["requests"]:
        check(q["route"] in routes and q["topic"] in routes[q["route"]]["topics"])
        deadline = time(q["deadline"])
        check(start < deadline <= end)
        if q["status"] == "open" and t < deadline:
            active.append(q)

    def result(status, ids=None):
        return dict(
            status=status,
            requests=ids or [],
            sha256=hashlib.sha256(raw).hexdigest(),
            legal_consent="not_assessed",
        )

    if not start <= t < end:
        return result("outside_window")
    if topic in blocked or p["channels"][channel] == "declined":
        return result("declined")
    matches = [
        r["id"]
        for r in routes.values()
        if r["channel"] == channel
        and topic in r["topics"]
        and destination == r["destination"]
    ]
    if not matches:
        return result("no_match")
    return result(
        "route_match",
        [q["id"] for q in active if q["route"] in matches and q["topic"] == topic],
    )
