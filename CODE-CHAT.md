**You**

you can see how I constructed some indices using LLMs to score text data automatically.

I've made these for central bank committee voter individual speeches (ex-actual decision statements). this is pretty much an ideal case as it's daily time series for a set group of sources that produce something that has no real equivalent, in this case a leading indicator.

I am trying to evaluate other ideas now, given that I have experience with the engineering of an index like this and have already tested different scoring methods (like straight classification and ELO comparison rating, etc.).

I want to float some ideas to you and I want us to think extremely hard in terms of concrete terms of feasibility like sources, index structure, usefulness, novely compared to its components and other data that people already look to anyway.

1. FOMC voter sub-indexes

* this would be for either the decision statement or the voters, where it would use LLMs to score the sub-considerations for policy decision. another AI suggested:

a. Inflation Assessment (Cooling / Disinflationary ↔︎ Heating / Sticky)

* Measures where voters think inflation is heading relative to target.
* Because it is isolated from labor, its meaning never flips across decades.

b. Labor Market Assessment (Softening / Slack ↔︎ Tight / Overheating)

* Measures where voters think employment/wage pressure sits—independent of whether inflation is high or low.

3. Policy Restrictiveness / Neutral Rate

* Measures whether voters think the current interest rate level is actually biting (referencing financial conditions, credit tightness, or a higher/lower neutral rate).
* Hard economic data exists for inflation (CPI/PCE) and jobs (NFP/U3), but there is no hard observable statistic for r* or how restrictive voters feel policy is. Yet that exact judgment often decides whether a central bank cuts or holds even when CPI and jobs are calm.


but I am thinking about how to justify this compared to just the raw data itself (obviously the index allows standardization and comparison across history, and I am thinking what each individual subcomponent would be structured as in terms of the values, like what does the scale represent. the AI suggested the above but I am not sure how valid, reasonable, and defensible this actually is.

2. Balance Sheet / QT Stance (for the Fed, for either the statement or the voters)

* just what would be the other aspect of fed communications.


3. Yen interention index

* it's the BOJ/MOF communications I guess. I am wondering if there is enough of actual communications to be scored and if there are central channels for communications. I am wondering if this would be distinct enough from just looking at exchange rates or something else like a volatility index. also, if this should be LLM scoring only or also adding something else in the calculation.


4. US Congress Disagreement index

* this is a bit harder to pin down what the sources would be as this would be an index for how much bipartisan butting of heads is happening (like how the recent midterms had the democrats sweep, seeing an index of this might be useful in the future).


I want no ambiguity or rambling in your response. don't just say what could be, investigate, research online and confirm what is actually possible, especially when it comes to formulas and construction

---

**Claude**

Still researching: I have prior-art papers for ideas 1 and 4 and am checking the remaining sources (BdE polarization method, MOF transcripts, Fed balance-sheet comms).

---

**Claude**

## Verdict

| Idea | Build it? | Why |
|---|---|---|
| 1. FOMC voter sub-indexes | **Yes, for voters only, with the scale redefined** | Fits your current pipeline. Its value comes from the gap between what voters say and the data, so build it to measure that gap. |
| 2. Balance sheet / QT stance | **Not on its own. Add it as a 4th axis of idea 1, blank when not mentioned** | It's only live in some periods, and decisions get telegraphed through the minutes. It is live again in 2026, though. |
| 3. Yen intervention | **Only as a ladder tracker plus intervention probability, not a sentiment index** | The most important speaker has no official transcript, and the remarks mostly follow how fast USDJPY moves. |
| 4. Congress disagreement | **Drop it as framed** | Already covered monthly by two central-bank indexes, and exactly by roll-call votes. The only gap left (fiscal deadline risk) is already priced by prediction markets. |

---

## 1. FOMC voter sub-indexes

**Prior art (checked):**
- Kansas City Fed RWP 25-18 (Ahn, Cook, Doh et al., Nov 2025) scores sentiment on labor slack, inflation and financial conditions in FOMC transcripts from 1976 to 2019. Negative sentiment is read as the distance between the data and the members' own reference level. A state-space model then recovers that reference level (implied full employment, implied inflation target) and a Taylor rule whose weights change over time.
- An SSRN paper (Crane, Lee, Soto et al., "Reading between the Lines") reportedly scores labor, inflation and policy sentiment in statements. It reportedly predicts unemployment and inflation beyond the professional forecasters' consensus. I couldn't open it (HTTP 403), so this part is unverified.

**Statement vs voters:** voters only. A statement comes out 8 times a year, its wording is formulaic, and every sell-side desk already diffs it phrase by phrase. An LLM adds nothing there.

**The suggested scale has a problem.** "Cooling ↔ Sticky" mixes the level of inflation with its direction. If inflation is 3% and falling, it's unclear which end it belongs at, so repeated runs won't agree. Score one construct per axis, from 0 to 100 in steps of 10 like v10 (50 = no gap), and mark the axis "not addressed" when the text doesn't cover it:

| Axis | What is scored | 0 | 50 | 100 |
|---|---|---|---|---|
| I: inflation | Where the speaker expects underlying inflation to be in about 12 months, relative to 2% | Well below / deflation risk | At target, or converging as projected | Well above, not converging, expectations at risk |
| L: labor | The speaker's view of the labor market relative to maximum employment | Substantial slack | At max employment | Clearly beyond it, adding to inflation |
| R: restrictiveness | The speaker's view of the current setting relative to their own sense of neutral | Clearly accommodative | Near neutral | Clearly restrictive |

Rate what the speaker *says*, not the data. Each axis goes through your existing Kalman filter, which already handles gaps in a voter's readings. Index = mean across voters, as now.

**What makes it worth more than raw CPI or payrolls.** Your v9 diagnosis applies here directly: every axis that scores a level will mostly copy its hard data. So the products are the gaps, not the raw axes:
1. **Inflation the data doesn't explain:** I_t minus the fitted value from a regression on core PCE minus 2% and the latest SEP median. This is voters being more or less worried than the numbers alone justify.
2. **Implied neutral rate from speeches:** regress R on the real funds rate (fed funds minus 1-year inflation expectations) over a rolling window. Implied r* is the real rate at which the fitted R equals 50. The same method on L against the unemployment rate gives implied u*.
3. **Changing reaction weights:** regress your v10 directional score on I, L and R over rolling windows. The weights show which mandate is driving the committee. A low R² here also tells you whether the sub-axes are coherent.

**Correction to the other AI's pitch:** "no hard observable for r*" is wrong. The SEP longer-run funds rate (quarterly), the NY Fed's Holston-Laubach-Williams and Lubik-Matthes estimates, and the NY Fed survey's question on longer-run rates all exist. What none of them give you is a **daily, named-voter** reading. SEP dots are unattributed, and individual projections only come out years later with no names. That is the defensible claim, and these series are your validation targets.

**Acceptance test before building:** repeat the v10 pilot on the three axes (about 140 texts, each scored twice). Require about 80% exact agreement per axis, and agreement on "not addressed". R will be the noisiest axis and come back blank most often, especially before 2008.

## 2. Balance sheet / QT

**Confirmed facts:**
- The Treasury runoff cap was cut from $25bn to $5bn starting April 2025.
- On Oct 29, 2025 the FOMC announced the end of runoff, effective Dec 1.
- In December 2025 the FOMC started reserve management purchases (RMPs). A July 29, 2026 implementation note continues them.
- Warsh, as chair, wants a smaller balance sheet and has set up a task force. Bowman agrees; Logan argues that demand for reserves is what keeps it large.

**Assessment:** the balance sheet is a stance variable only during 2009–14, 2017–19, 2020–25, and again in 2026. In between, nearly every speech would be "not addressed". Hard data and market-expectation measures already exist: the weekly H.4.1 balance-sheet release, and the NY Fed Survey of Market Expectations, which asks when holdings stop falling and at what size.

**Construction:** add a fourth axis B (0–100, 50 = keep the current plan / purely technical; below 50 = slower runoff or larger holdings; above 50 = faster runoff or a smaller balance sheet). Show it only in the periods when it's live. It's worth adding now because the Warsh debate makes 2026 a live period.

## 3. Yen intervention

**Who and where (checked):**
- The MOF decides intervention. The BOJ only executes it as the MOF's agent, so BOJ communications don't belong here.
- **Finance minister's post-cabinet press conferences:** official Japanese summaries are posted on mof.go.jp. FX comes up only when reporters ask.
- **Vice Minister for International Affairs (currently Mimura):** this is the key escalation channel, and it has **no official transcript**. It exists only in wire reports (Reuters, Bloomberg, Jiji, Nikkei), which means a paid, licensed news feed.
- **Actual intervention:** the MOF publishes monthly totals and the daily breakdown only once a quarter. Secondary sources mention a historical CSV going back to 1991; I didn't verify it.

**Why it's not a sentiment index:** the officials' wording is a known, ordered ladder, and they explicitly respond to how fast the yen moves, not its level. An LLM score of the text would mostly be a function of USDJPY's 1-month change. Use the LLM as a classifier into a fixed set of rungs:

| Rung | Signal |
|---|---|
| 0 | "markets decide" / no comment |
| 1 | watching with a sense of urgency |
| 2 | excessive / speculative moves, won't rule out any options |
| 3 | will take appropriate action |
| 4 | decisive / bold action, ready at any time |
| 5 | a meeting of MOF, BOJ and FSA, or a rate check is reported |
| 6 | confirmed intervention (filled in later from MOF data) |

- **Verbal index:** V_t = the highest rung reached in the last k days, decaying with time since it was said.
- **Market pressure, kept separate:** P_t = z-score of the 10-day USDJPY change, plus 1-month implied volatility.
- **Combined product:** a logit of the probability of intervention within 5 days on V, the speed of the move and volatility, fitted on yen-buying days. There are only about a dozen since 2022, so keep it to 2–3 variables or it will overfit.
- Publish V and P side by side. Blending them hides the one new thing, which is the gap between what officials say and what the market is doing.

The novelty is a systematic daily history of a ladder that desks currently track by hand. That's modest, and it depends on the news licence.

## 4. Congress disagreement

**Already exists (checked):**
- **Partisan Conflict Index:** moved from the Philadelphia Fed to the Richmond Fed in July 2025. Monthly, built from how often major newspapers report disagreement. Next update Dec 10, 2026.
- **Banco de España DT 2636 (Oct 2026):** separate polarization and legislative-gridlock indexes for 7 countries, built from newspapers via Factiva. The US series starts in 2003.
- **Votes:** DW-NOMINATE and party unity scores from Voteview.
- **Speech:** Gentzkow, Shapiro and Taddy measure partisanship in the Congressional Record. Their series trends upward; it doesn't cycle.

**Free daily sources:**
- House roll calls: the congress.gov API `house-vote` endpoint (from the 118th Congress), plus the House Clerk's XML.
- Senate roll calls: XML on senate.gov.
- Floor speeches: the Congressional Record via GovInfo.

You don't need an LLM for daily conflict: the share of party-line roll calls (a majority of each party on opposite sides) over a rolling window is exact. Floor speeches only exist on session days and are performative.

The one gap with market value is **fiscal-deadline risk**: shutdown, debt limit, reconciliation, each tied to its deadline. Shutdown and debt-limit contracts on prediction markets already price that directly. Low priority.

---

**Cross-cutting rule from your own v9 lesson:** any axis that scores a level will copy its hard data. For each new index, decide up front what the text-minus-data gap is and how you'll validate it, before you write the rubric.

I can also publish this as a shareable page if you want to circulate it.

**Sources:**
- [KC Fed RWP 25-18](https://www.kansascityfed.org/documents/13336/rwp25-18ahncookdohkastritiswedewer.pdf)
- [SSRN: Reading between the Lines (not opened)](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7513339)
- [Fed policy normalization page](https://federalreserve.gov/monetarypolicy/policy-normalization.htm)
- [Bloomberg: runoff ends Dec 1](https://www.bloomberg.com/news/articles/2025-10-29/fed-to-end-balance-sheet-runoff-dec-1-amid-rising-funding-costs)
- [July 2026 MPR](https://www.federalreserve.gov/monetarypolicy/files/20260710_mprfullreport.pdf)
- [NY Fed SME Sep 2026](https://www.newyorkfed.org/medialibrary/media/markets/survey/2026/sep-survey-sme.pdf)
- [Axios: Warsh balance sheet](https://axios.com/2026/05/20/warsh-federal-reserve-balance-sheet)
- [Kitco/Reuters: Warsh balance sheet](https://www.kitco.com/news/off-the-wire/2026-06-16/chair-warsh-finally-has-chance-put-stamp-fed-balance-sheet)
- [BOJ FAQ on intervention data](https://www.boj.or.jp/en/about/education/oshiete/intl/g20.htm)
- [MOF Q3 2026 intervention](https://www.mof.go.jp/english/policy/international_policy/reference/feio/quarter/2026_3Qe.html)
- [MOF minister press conference example](https://www.mof.go.jp/public_relations/conference/my20240917.html)
- [Reuters explainer on the intervention ladder](https://kfgo.com/2026/04/30/explainer-what-would-japanese-intervention-to-boost-a-weak-yen-look-like-2/)
- [Japan Times on "decisive action"](https://www.japantimes.co.jp/business/2026/07/18/yen-verbal-intervention-threat-weakness/)
- [Japanese vocal intervention study](https://www.sciencedirect.com/science/article/abs/pii/S0922142506000442)
- [Richmond Fed PCI](https://www.richmondfed.org/research/national_economy/partisan_conflict_index)
- [Philadelphia Fed PCI sunset](https://www.philadelphiafed.org/surveys-and-data/macroeconomic-data/partisan-conflict-index)
- [BdE DT 2636](https://www.bde.es/f/webbe/SES/Secciones/Publicaciones/PublicacionesSeriadas/DocumentosTrabajo/26/Files/dt2636e.pdf)
- [Voteview data](https://voteview.com/data)
- [LoC: House votes in the congress.gov API](https://blogs.loc.gov/law/2025/05/introducing-house-roll-call-votes-in-the-congress-gov-api/)
- [Gentzkow, Shapiro, Taddy (NBER w22423)](https://www.nber.org/papers/w22423.pdf)

Want me to run the 140-text repeatability pilot for the I/L/R(+B) axes, like the v10 pilot?

---

**You**

1. so this would be largely good to go? the thing I asked about before is just have a simple LLM call classification via a rubric, or if we should use that ELO method we tested before but abandoned after finding that the result is almost entirely correlated with the first way.
2. so the limitation here is that the statement itself is set for what it says, so the index on it wouldn't be valuable, and then that voters themselves don't talk about the balance sheet themselves very often?
3. my intention with this is an index of "likelihood" for intervention. I don't mean a probability that resets upon the event but that shows a level for stress of sorts, albeit with this I wonder if already existing metrics already serve this in a way. I don't mean a sentiment index.
4. the other already existing indices are monthly only, and they are sourced from news material, rather than direct congress statements. so you're saying it's still not worth doing?

---

**Claude**

I re-checked my balance-sheet claim against your own Fed speech data. It was partly wrong, and I've corrected it below.

## 1. Sub-indexes: keep the rubric classification, skip the comparison (Elo) method. Not quite ready to build yet.

**Rubric, not comparisons.** Your [comparative_pilot/README.md](../../comparative_pilot/README.md) results decide it:
- **What comparisons add:** finer resolution within a level. On pairs that v10 scores equal, they picked the more hawkish speaker 72% of the time; the combined model got 87% held-out accuracy against 78% for v10 alone.
- **What they don't change:** the shape of the index. You saw that as "almost entirely correlated".
- **Where they break:** wherever a fixed reference point matters. Crisis texts scored 40–51 until you added a crisis rule.

The sub-axes depend on fixed reference points even more than v10 does:
- 50 must mean "at target" for inflation, "at maximum employment" for labor, and "at neutral" for restrictiveness.
- The implied-r* and implied-u* series are read off where the fitted score crosses 50. Pairwise comparisons only give relative positions, so that crossing point wouldn't mean anything.
- Cost: comparisons on 3–4 axes would run about 2–3 times a full v10 rescore, while the rubric reads all axes in one call.

**Three checks before "good to go":**
1. **Repeatability:** about 140 texts, each scored twice. Each axis needs about 80% exact agreement and agreement on "not addressed".
2. **Coverage:** count how many voter-days actually have a fresh restrictiveness reading. I expect it's the thinnest axis. If most voters go months without one, implied r* is mostly the filter's carry-forward.
3. **Incremental value:** does the inflation axis minus what the data explains, or implied r*, predict the next 6 months' rate change or SEP revisions *beyond v10*? If not, the sub-indexes explain v10 but add no signal.

One plus: outlook speeches that v10 marks not relevant still say a lot about inflation and labor, so the sub-axes will get more readings than v10 does.

## 2. Balance sheet: the statement part is right; the "voters rarely talk about it" part was wrong

**Statement:** right. It's 8 texts a year in fixed wording. Balance-sheet decisions sit in implementation notes and separate plan documents, and they're discrete and announced. An index of the statement only re-encodes the announcement.

**Voters:** they talk about it a lot. This is the share of v10-relevant Fed texts that mention it (balance sheet, asset purchases, QE/QT, runoff, RMPs):

| Year | Any mention | 3+ mentions |
|---|---|---|
| 2009–14 | 69–86% | 39–61% |
| 2017 | 73% | 47% |
| 2022 | 81% | 43% |
| 2024 | 51% | 19% |
| 2025 | 36% | 19% |
| 2026 | 16% | 7% |

These are keyword counts. Before 2008, "balance sheet" mostly means bank or household balance sheets, so ignore those years.

So the volume is there. The real limitations are:
- **Most mentions describe the announced plan** ("runoff is proceeding as planned"). That's 50 on a stance scale, not a view.
- **The Fed's own framing makes it secondary.** Its 2022 principles make the funds rate the primary tool for setting stance.
- **The 2026 Warsh debate is barely in speeches:** 7% substantive. It's happening in hearings and press interviews, which you deliberately exclude.

That's why it should be a fourth axis, blank when not addressed, rather than its own index. The data says it'd be filled about half the time in 2009–14, 2017 and 2022, and nearly empty now.

## 3. Intervention-stress level

The right shape is the log-odds from a fitted model, published as a continuous level, not the probability itself:

**S_t = b₁·V_t + b₂·Speed_t + b₃·Vol_t**

- **V_t, the verbal rung:** the 0–6 ladder from before, decayed by time since it was said (e.g. a 10-trading-day half-life).
  - It never resets after an intervention: officials keep warning afterwards, and the decay brings it down gradually.
- **Speed_t:** z-score of the 10-day USDJPY change.
- **Vol_t:** 1-month implied volatility or 25-delta risk reversals.
- **Weights:** the b's come from a logit of "yen-buying intervention within 5 days", so they are fitted to events rather than chosen by hand.
  - There are only about a dozen such days since 2022, so keep it to 2–3 inputs.
  - Pre-2011 MOF daily data adds hundreds of days, but from a different regime (mostly yen-selling, 1990s–2004), so use it only as a robustness check.

**Do existing metrics already cover this?** Partly:
- USDJPY speed, implied volatility, risk reversals and yen positioning in CFTC futures data already price intervention fear.
- So Speed and Vol aren't new, and in the composite they will dominate during sell-offs.

The only part nobody publishes as a systematic series is V. That's why you should also publish V and the market part separately: the useful signal is when officials escalate ahead of the market, or the market panics without official escalation.

**Sources:**
- **Official-only:** finance minister press conferences, twice a week, with transcripts on mof.go.jp. Katayama has used the top rungs ("decisive action") there. Cheaper, but slower.
- **With wire reports:** adds the Vice Minister for International Affairs' daily doorstep remarks, which only exist in Reuters, Bloomberg and Jiji. Faster, but needs a news licence.

## 4. Congress: you're right about the gap, but a general daily index has no clear user

Yes: the PCI and BdE indexes are monthly and newspaper-based, so a daily index from Congress's own words would be new in both source and frequency. It's still the wrong product in general form:
- **The text stops when the conflict peaks.** Floor speeches exist only on session days, about 110–170 a year per chamber. Brinkmanship peaks in recesses and leadership negotiations, which aren't on the floor.
- **Floor-speech partisanship mostly trends.** Gentzkow, Shapiro and Taddy show a steady rise, and daily variation mostly reflects which bill is on the floor.
- **No daily user.** The economic effects in the PCI literature show up at monthly or quarterly frequency (investment). Nothing in markets reacts daily to general partisanship.
- **Vote-based conflict needs no LLM:** the daily share of party-line roll calls from House and Senate XML is exact and free.

**The version that is worth building** mirrors your FOMC setup:
- **Sources:** a fixed set of 6–10 speakers: the Speaker, majority and minority leaders in both chambers, and the Appropriations, Budget and Finance/Ways & Means chairs. Use their floor remarks (Congressional Record) plus press releases from their own sites. I haven't checked how easy those sites are to scrape.
- **Scoring:** only remarks on must-pass items (government funding/CR, debt limit, reconciliation), on a rubric of how far each side is from a deal.
- **Index:** the same stance filter and mean across speakers, with each item tied to its deadline.
- **Validation target:** T-bill yields around the deadlines.
- **Competition:** prediction markets price individual shutdown and debt-limit contracts. Yours would be continuous across items and visible before contracts list.

That's a fiscal-deadline index, not general disagreement. Build it only if that's the use you want.
