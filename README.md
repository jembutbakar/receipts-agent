# Receipts — personal money-lane scout agent

Built for Fly.io Hack-mas 2026. Runs on a Sprite, uses a Sprites connector
(key stays off the Sprite) to summarize lanes; falls back to direct
official-page checks.

What it does: every run it checks official contest/bounty pages live,
extracts deadline hints, flags regional eligibility blocks (the exact
trap that killed our Superteam entry), and outputs a shortlist with
receipts. Hard approval gate: it never posts, submits, or spends —
the human approves each finishing action.

Run: `python3 agent.py`
Deploy: create a Sprite, attach one connector (e.g. Box/Pinecone partner),
copy this folder in, set the connector gateway env Sprites provides.
