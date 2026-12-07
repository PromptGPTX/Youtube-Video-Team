---
name: deep-research
description: Fact-check every claim that will be spoken in the video. Produces fact-sheet.md with verdicts and sources.
---

# Deep Research (Fact & Depth) Skill

## Procedure
1. Extract every factual claim from script + topic brief into a table.
2. For each claim: search for a **primary source** (paper, docs, official
   stat page). Record: verdict (VERIFIED / PARTIAL / UNVERIFIED),
   corrected wording if needed, source URL, source date.
3. Collect 2-3 quotable expert lines if available (with attribution).
4. Mark anything older than 24 months that has likely changed as STALE.
5. Deliver `research/fact-sheet.md`. Any UNVERIFIED claim must be cut or
   hedged before voicing — this is a hard gate, enforced by QA.
