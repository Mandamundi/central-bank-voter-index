"""Subindex rubric for the US - MM AI FOMC Voter Hawkish-Dovish Subindexes: four axes scored from one speech in one call.

  I  inflation outlook         where the speaker expects underlying inflation in ~12 months, relative to 2%
  L  labor market              the speaker's view of the labor market relative to maximum employment
  R  policy restrictiveness    the speaker's view of the current setting relative to their own sense of neutral
  B  balance sheet             the change the speaker wants to the balance-sheet plan (directional, like v10)

I, L and R are ASSESSMENTS (where things are), not policy preferences; B is a preference. Each axis is
0-10 (x10 for 0-100) with 5 = "at target / at maximum employment / at neutral / keep the current plan",
or "not addressed" when the speaker gives no own judgement on it. Piloted in pilot_subindex/ (repository root).
B is scored but not published (too sparse; mostly repeats v10). tests/test_subindex.py pins this file: after an
edit, update the checksum and bump VERSION (which starts a new subindex score vintage).
"""
from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field

VERSION = "sub-v2"
MAX_TEXT_CHARS = 150_000

AXES = {
    "inflation": {
        "question": "Where does the speaker expect underlying inflation to be over roughly the next 12 months, relative to the 2 percent goal, taking into account the risks they stress?",
        "levels": {
            0: "Deflation or a serious risk of it; inflation well below 2% and the speaker fears it falling further or expectations drifting down.",
            1: "Well below 2% and not expected to move up meaningfully within the year.",
            2: "Below 2%, moving up only slowly; the speaker stresses that inflation is too low.",
            3: "Somewhat below 2%, expected to approach it gradually, or near 2% with downside risks the speaker stresses.",
            4: "Close to 2% with risks tilted down, or slightly below and converging.",
            5: "At 2%, or converging to 2% on the expected path with roughly balanced risks.",
            6: "Above 2% but expected to come down toward it within the year; upside risks noted.",
            7: "Above 2% with progress slow, stalled or uncertain; upside risks material.",
            8: "Well above 2% and not expected to get close to it within the year.",
            9: "High and persistent or broadening; the speaker warns that inflation expectations are at risk.",
            10: "Very high or accelerating; expectations de-anchoring; the speaker treats it as an overriding danger.",
        },
        "notes": ("Score the speaker's forward-looking view, not today's reading: 4 percent inflation the speaker expects "
                  "to fall close to 2 percent within the year is about 6; 2.5 percent the speaker sees as stuck or "
                  "re-accelerating is 7 or more. Use core or underlying inflation when the speaker distinguishes it from "
                  "headline. A speaker's projection for the year ahead decides when given. When the speaker says "
                  "inflation will moderate, ease, diminish or rise without saying where it will end up, score from the "
                  "level it starts from on the speaker's account: above 2 percent and moderating is 6 (7 if they doubt "
                  "the progress); below 2 percent and falling further is 3 or lower; below 2 percent and rising toward "
                  "it is 4. Do not assume an unstated destination at or below 2 percent."),
    },
    "labor": {
        "question": "How does the speaker judge the labor market relative to maximum employment (current state, and its direction over the near term)?",
        "levels": {
            0: "Severe slack: crisis-level job losses or unemployment far above its sustainable level.",
            1: "Very large slack; a long way from maximum employment.",
            2: "Substantial slack; clearly below maximum employment though improving, or deteriorating sharply.",
            3: "Moderate slack; some way below maximum employment.",
            4: "Slightly below maximum employment, or near it but softening with downside risks the speaker stresses.",
            5: "At or near maximum employment; supply and demand for workers roughly in balance.",
            6: "Slightly beyond maximum employment, or at it but tightening; mild upward wage pressure.",
            7: "Tight: demand for workers exceeds supply; wage growth above what is consistent with 2% inflation.",
            8: "Very tight: clearly beyond maximum employment and adding to inflation pressure.",
            9: "Extremely tight: severe worker shortages, wage growth well above sustainable.",
            10: "Overheating to a degree the speaker treats as an overriding danger to price stability.",
        },
        "notes": ("Score the speaker's judgement of how far the labor market is from maximum employment, not the "
                  "unemployment rate itself: the same rate can be slack in one speaker's view and tight in another's. "
                  "When the speaker describes a cooling labor market, score where they place it now and over the near "
                  "term, not the speed of the change."),
    },
    "restrictiveness": {
        "question": "How restrictive or accommodative does the speaker judge the CURRENT monetary policy stance to be, relative to their own sense of the neutral setting?",
        "levels": {
            0: "Extraordinarily accommodative: the speaker describes policy as providing exceptional or massive support.",
            1: "Highly accommodative.",
            2: "Clearly accommodative; well below neutral.",
            3: "Moderately accommodative; somewhat below neutral.",
            4: "Mildly accommodative; slightly below neutral or approaching it from below.",
            5: "Near neutral, or 'at or near the range of estimates of neutral'.",
            6: "Mildly restrictive; slightly above neutral, or 'modestly restrictive'.",
            7: "Moderately restrictive; 'restrictive' without qualification, or 'meaningfully restrictive'.",
            8: "Clearly restrictive; 'sufficiently restrictive' and weighing substantially on demand.",
            9: "Highly restrictive; well above neutral, with strong effects on credit or activity.",
            10: "Extremely restrictive: the speaker says policy is excessively tight or overly damaging.",
        },
        "notes": ("Score the speaker's view of the setting AS IT IS on the speech date, not where they want it to go: "
                  "'policy is restrictive and should stay there' is 7 or 8; 'policy is accommodative, and that is "
                  "appropriate' is 2 or 3. Use all tools the speaker counts toward the stance (rates, asset purchases, "
                  "forward guidance, financial conditions). The setting line given in the prompt is context, not the "
                  "answer: score the speaker's own judgement of it. Address this axis only when the speaker judges the "
                  "stance (accommodative, neutral, restrictive, the degree of support or restraint, the gap to their "
                  "estimate of the neutral or longer-run rate)."),
    },
    "balance_sheet": {
        "question": "What change does the speaker want to the Federal Reserve's balance-sheet plan (asset purchases, holdings, runoff), relative to the plan in place?",
        "levels": {
            0: "Emergency or very large new asset purchases, or a large expansion beyond the current plan, urgently.",
            1: "A substantial expansion of purchases or holdings beyond the current plan.",
            2: "Adding purchases, extending them, or slowing or stopping runoff to keep holdings larger.",
            3: "Leans toward a larger balance sheet than planned (slower runoff, earlier end to runoff, more purchases) within the horizon.",
            4: "Tilts toward a larger balance sheet; risks or eventual direction point that way.",
            5: "Keep the current plan; or the balance sheet is discussed only as technical (reserve management, ample reserves, implementation).",
            6: "Tilts toward a smaller balance sheet; risks or eventual direction point that way.",
            7: "Leans toward a smaller balance sheet than planned (earlier tapering, earlier or faster runoff) within the horizon.",
            8: "Taper or end purchases now, start runoff, or continue runoff the speaker presents as removing accommodation.",
            9: "Faster runoff or a markedly smaller balance sheet than the current plan; outright sales.",
            10: "Aggressive shrinking, including large asset sales, treated as urgent.",
        },
        "notes": ("This axis is directional, like a policy preference: score the change the speaker wants from the "
                  "plan already in place, not the size of the balance sheet. Describing the plan already announced, "
                  "with no view of its own, is NOT addressed. Endorsing it explicitly ('the runoff is proceeding as "
                  "planned and I support it') is 5."),
    },
}


class Axis(BaseModel):
    addressed: bool = Field(description="True if the speaker gives their own judgement on this axis.")
    evidence: List[str] = Field(description="1-3 short verbatim quotes that show the judgement; empty if not addressed.")
    summary: str = Field(description="One sentence: the speaker's judgement on this axis, in plain English. Empty if not addressed.")
    level: Optional[int] = Field(ge=0, le=10, description="0-10 on this axis's scale; null if not addressed.")


class SubScore(BaseModel):
    inflation: Axis
    labor: Axis
    restrictiveness: Axis
    balance_sheet: Axis


SYSTEM = """You are a senior Federal Reserve analyst. You read a single speech by a Federal Reserve official and
record the speaker's OWN judgement on four separate questions. Each question has its own 0-10 scale, with 5 as the
neutral point. Score each axis independently: do not let the answer on one axis set another.

General rules:
- An axis is addressed only when the speaker states their own judgement on it. Sections describing history,
  research, other people's views or other countries are not the speaker's judgement. A bare statistic with no
  assessment ("payrolls rose 150,000") is not enough; a statistic with an assessment ("the labor market remains
  tight") is. Standard committee wording that the speaker explains and endorses counts as their judgement.
- Speeches only about supervision, regulation, payments, community development, education, history or tributes
  usually address none of the axes.
- Score what the speaker SAYS, not what you know about the data on that date.
- These are assessments, except the balance-sheet axis: do not score what the speaker wants policy to do on the
  inflation, labor or restrictiveness axes. A speaker who wants to hike can still judge inflation as converging (5-6),
  and one who wants to cut can still judge policy as near neutral (5).
- When the speaker gives a range or mixed signals on an axis, score the overall judgement they present.

{axes}

Evidence: copy 1-3 short quotes per addressed axis EXACTLY as they appear in the speech (no paraphrasing, no ellipses).
Respond with JSON only."""


def system_prompt() -> str:
    parts = []
    for i, (name, axis) in enumerate(AXES.items(), 1):
        levels = "\n".join(f"  {k}. {v}" for k, v in axis["levels"].items())
        parts.append(f"AXIS {i} - {name}. {axis['question']}\n{levels}\n  Notes: {axis['notes']}")
    return SYSTEM.format(axes="\n\n".join(parts))


def user_prompt(speech: dict, setting: str) -> str:
    return (
        f"Speaker: {speech['speaker']} ({speech['role']})\n"
        f"Date: {speech['date']}\n"
        f"Title: {speech['title']}\n"
        f"Current policy setting on this date: {setting}\n\n"
        f"SPEECH TEXT:\n{speech['text'][:MAX_TEXT_CHARS]}"
    )
