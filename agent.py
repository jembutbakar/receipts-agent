#!/usr/bin/env python3
"""Receipts — personal money-lane scout agent for Fly.io Hack-mas.
Runs on a Sprite. Uses a Sprites connector (key stays off the Sprite)
to call an LLM/search service via the connector gateway when configured;
falls back to direct official-page checks so it always produces receipts.
Hard rule: it never posts, submits, or spends. It prepares, human approves.
"""
import json, os, re, sys, urllib.request
from datetime import datetime, timezone

LANES = [
    {"name": "Fly.io Hack-mas", "url": "https://fly.io/hackmas/", "prize": "$2,500 grand"},
    {"name": "Injective Treasure Hunt", "url": "https://injective.com/blog/2026-multichain-treasure-hunt", "prize": "$5,000 draw"},
]

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "receipts-agent/1.0"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read().decode("utf-8", "ignore")

def connector_call(prompt):
    """Call the Sprites connector gateway. Key never enters the Sprite:
    the gateway injects it. Env is set by Sprites when a connector is attached."""
    gw = os.environ.get("SPRITES_CONNECTOR_GATEWAY")
    if not gw:
        return None
    req = urllib.request.Request(gw, data=json.dumps({"prompt": prompt}).encode(),
        headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())

def scout():
    out = {"agent": "receipts", "checked_at": datetime.now(timezone.utc).isoformat(), "lanes": []}
    for lane in LANES:
        try:
            html = fetch(lane["url"])
            text = re.sub(r"<[^>]+>", " ", html)
            deadlines = sorted(set(re.findall(r"(January \d|Jan \d|December \d|Dec \d)[^<]{0,40}", text)))[:3]
            out["lanes"].append({**lane, "live": True, "deadline_hints": deadlines,
                                 "regional_block": "only open for people in" in text.lower()})
        except Exception as e:
            out["lanes"].append({**lane, "live": False, "error": str(e)})
    summary = connector_call("Summarize these lanes for approval: " + json.dumps(out["lanes"]))
    out["connector_used"] = summary is not None
    out["approval_gate"] = "human approves before any post, submit, or spend"
    return out

if __name__ == "__main__":
    print(json.dumps(scout(), indent=2))
