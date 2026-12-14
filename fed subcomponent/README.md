# US - MM AI FOMC Voter Hawkish-Dovish Subindexes

[English](#english) · [繁體中文](#繁體中文)

---

## English

### Why look at them
**The FOMC Voter Hawkish-Dovish Index tells you which way voters want rates to move. The subindexes tell you why —
and what it would take to change their minds.** From the same speeches, they track three things on one fixed 0-100
scale: where voters expect inflation to go, how tight they think the job market is, and how tight they think current
policy already is relative to neutral. Each one tracks the Fed's own published projections, updated daily instead of
four times a year.

That matters for two reasons:
1. **The same hawkish reading can mean very different things.** Voters hiking because the job market is overheating
   (as in 2017-18) can be turned by a soft jobs report. Voters hiking because inflation is stuck above target and
   policy feels loose again will not stop just because payrolls cool. Late 2026 is a clear example: the main index is
   hawkish (68), and the subindexes show it is driven by inflation worry (69) and policy feeling below neutral (42),
   not by an overheating job market (52). Weak payrolls alone shouldn't be expected to turn them.
2. **Hard data tells you what the economy is doing; the subindexes tell you how voters see it.** The most important
   moments are when the two split — such as 2021 (core inflation rising while voters still called it "transitory"),
   2022-24 (unemployment near normal while voters described a very tight job market), and late 2026 (voters sounding
   more worried about inflation than their projections suggest, and describing policy as below neutral even though
   fed funds sits above their published neutral dot).

What they are for (and not for): they are daily attribution and belief-tracking tools, not rate-forecasting signals.
They explain what is driving the committee today, rather than predicting yields or moving ahead of the Fed's
quarterly projections (see "How we checked them").

### What they are
The **US - MM AI FOMC Voter Hawkish-Dovish Index** tells you what FOMC voters want to do next: hike, hold or cut.
The three subindexes tell you **why**. They are scored from the same speeches by the same voters, in the same way.

| Subindex | Question it answers | 0 | 50 | 100 |
|---|---|---|---|---|
| **US - MM AI FOMC Voter Inflation Outlook Index** | Where do voters expect inflation to be over the next year, compared with the 2% target? | well below 2% | at 2% | well above 2% |
| **US - MM AI FOMC Voter Labor Tightness Index** | How tight do voters think the job market is, compared with full employment? | lots of slack | full employment | overheating |
| **US - MM AI FOMC Voter Policy Restrictiveness Index** | How tight do voters think interest-rate policy is right now, compared with neutral? | very loose | neutral | very tight |

### How to read them together
- **Inflation and labor = how tight policy needs to be.** Above 50, the economy calls for restrictive (above-neutral)
  policy. Below 50, it calls for accommodative (below-neutral) policy.
- **Restrictiveness = how tight policy already is right now.**
- **Compare the two:** voters want to **hike** whenever the economy calls for tighter policy than what is currently in
  place — even if both are below 50 (as in 2015-18, when the economy only needed mildly loose policy, but rates were
  extraordinarily loose). Voters want to **cut** when policy is already tighter than the economy needs (as in 2024).

| Period | Economy (avg. of inflation & labor) | Policy restrictiveness | What voters wanted |
|---|---|---|---|
| 2015-18 | 39-53 | 17-36 (very loose) | Hike: policy was much looser than the economy needed |
| 2019 | 49 | 45 (near neutral) | Small "insurance" cuts: roughly matched |
| 2022 | 70 | 34 (loose) | Fast hikes: policy far behind a hot economy |
| 2024 | 57 | 69 (tight) | Cuts: policy tighter than the economy needed |
| Late 2026 | 61 (inflation 69, labor 52) | 42 (below neutral) | Hike: inflation is hot and policy feels loose again |

This rule is a guide, not a formula. It works poorly at zero interest rates (2009-15), when the economy needed
more help than a rate cut could give.

### Two common misreadings
1. **"Restrictiveness is the same as the main index."** No. The main index is **which pedal voters want to press**
   (hike, hold, or cut). Restrictiveness is **where they think rates already sit** (loose, neutral, or tight).
   The two barely move together (correlation about −0.07), and you need both to read a cycle:
   - In 2009-15, voters said policy was very loose (restrictiveness ~17) and wanted to *keep* it there, so the main
     index sat near 50 (hold).
   - In late 2026, voters want to hike (main index ~68) *and* think policy is below neutral (restrictiveness ~42) —
     telling you they don't feel rates are tight yet.
2. **"Inflation Outlook was below 50 in 2017-18, so why did the Fed hike?"** Because voters said inflation was
   *below or at* 2% then. Powell in 2018: inflation "near the 2 percent objective", risks "roughly balanced".
   The hikes came from two other things, both on the chart:
   - a tight labor market that voters expected to push inflation up later (Labor Tightness about 58);
   - removing loose policy: Powell said in Oct 2018 that rates were "a long way from neutral"
     (Restrictiveness about 36).

### How they are built
1. An AI model reads each speech by an FOMC voter and asks three questions: inflation outlook, labor market,
   and how tight policy is. Each answer is 0-10 (×10 = 0-100), or "not addressed" if the speaker doesn't say.
2. Each voter's view on each day is estimated from their speeches up to that day (the same filter as the main
   index: a fresh speech counts most, a voter who has been quiet drifts toward the committee's view).
3. Each subindex is the average of the current voters' views.

Daily, from March 2008. Repeatability: when the same speech is scored twice, the two scores are identical
78-86% of the time and within one step 97-99% of the time.

### How we checked them
Each subindex measures a view that the same voters also publish as numbers, four times a year, in the
Fed's Summary of Economic Projections (SEP). If a subindex is right, it should follow that published view.
We compared them at all 59 SEP meetings from 2012 to 2026.

![Subindexes vs the Fed's own projections](output/fomc_voter_subindexes_vs_sep.png)

| Subindex | Compared with (from the SEP) | Correlation |
|---|---|---|
| Inflation Outlook | PCE inflation projected for next year, minus 2% | 0.88 |
| Labor Tightness | longer-run unemployment minus unemployment projected for this year | 0.85 |
| Policy Restrictiveness | fed funds rate minus the Fed's longer-run rate (its own estimate of neutral) | 0.97 |

**What this shows:**
- **The shapes are right.** Each line goes where the Fed's own numbers go: below target in 2012-20, the
  COVID collapse in 2020, the 2022 inflation shock, policy above neutral in 2023-24.
- **50 means what it says.** On Policy Restrictiveness, 50 lines up with fed funds sitting at the Fed's own
  neutral estimate.
- **The gaps are the interesting part.** These are the periods where voters' words and their projections split:
  - Inflation, 2025-26: voters talk about inflation as clearly above target (about 65-69), while projecting only
    about 0.3-0.5 points above 2%.
  - Labor, 2022-24: unemployment sat near its long-run level, but voters described the job market as very tight
    (up to about 75), when job openings and wage growth were far above normal.
  - Restrictiveness, late 2026: voters describe policy as below neutral (about 42), while fed funds is still
    above the Fed's published neutral estimate.

**What it doesn't show:** the subindexes don't move before the SEP does. Their change between two SEP meetings
did not predict the direction of the next SEP revision (no subindex passed; neither did the main index). Read them
as a daily, standardized reading of the committee's view, not as an early warning.

How the check was set up: the comparison and pass marks were written down before running it
(`pilot_subindex/sep_test/PREREGISTRATION.md`). Labor was registered against *next* year's projection and matched
less well (0.68), because in 2021-23 the Fed projected unemployment rising the following year while voters
described the job market as it was then. The chart uses this year's projection, which compares like with like.
Full results: `pilot_subindex/sep_test/README.md`.

### Limits
- **They explain, they don't forecast.** In a pre-registered test they did not predict rate or 2-year yield
  changes beyond the main index (`pilot_subindex/README.md`).
- **Inflation and labor follow the data closely** (correlation about 0.9 with core PCE and the unemployment gap).
  They are most informative when they split from the data: for example 2021 (inflation outlook low while core PCE
  rose: the "transitory" call) and 2025-26 (inflation outlook high while core PCE was about 3%).
- **Restrictiveness follows the Fed's own neutral, not a model's.** It matches fed funds minus the Fed's
  longer-run rate (0.97), less so the real rate minus the HLW model's neutral estimate (0.77). The two differ most
  in 2021-22, when high inflation made the real rate look far below neutral but voters didn't describe policy
  that way.
- **No lead.** None of the subindexes moves before the next SEP (see "How we checked them").

### Files
Built daily in `fed_speech_index/` (`score_subindex.py`, then `build_subindexes.py`), published in
`fed_speech_index/output/`:
- `fomc_voter_inflation_outlook.csv`, `fomc_voter_labor_tightness.csv`, `fomc_voter_policy_restrictiveness.csv`:
  date, index, low, high (95% range)
- `fomc_voter_hawkish_dovish_subindexes.csv`: date, voter_index, inflation_outlook, labor_tightness,
  policy_restrictiveness

Charts (not part of the daily job), drawn from the repository root:
- `output/fomc_voter_hawkish_dovish_subindexes.png`, the published chart:
```bash
fed_speech_index/.venv/bin/python "fed subcomponent/make_chart.py"
```
- `output/fomc_voter_subindexes_vs_sep.png`, the check against the SEP (for documentation, not publication).
  After a new SEP, download and parse it, then rerun the check, so the chart includes the new meeting:
```bash
uv run --no-project --with pandas --with lxml --with html5lib --with beautifulsoup4 python pilot_subindex/sep_test/parse_sep.py
```
```bash
uv run --no-project --with pandas --with statsmodels --with matplotlib python pilot_subindex/sep_test/test_sep.py
```
```bash
fed_speech_index/.venv/bin/python "fed subcomponent/make_validation_chart.py"
```

---

## 繁體中文

### 為什麼要看
**FOMC 票委鷹鴿指數告訴你票委想把利率往哪裡推；子指數告訴你為什麼，以及要什麼條件才能讓他們改變想法。**
子指數用同一批演講，在同一把固定的 0-100 尺上追蹤三件事：票委預期通膨會往哪裡走、認為就業市場有多緊，
以及認為目前的政策相對於中性利率已經有多緊。每一項都與聯準會自己公布的預測吻合，但每天更新，而不是一年四次。

這有兩個實際價值：
1. **同樣偏鷹的讀數，背後的原因與轉向條件完全不同。** 因為就業市場過熱而升息的票委（例如 2017-18 年），
   只要就業轉弱就會失去升息理由；但因為通膨居高不下、且政策感覺又偏鬆而升息的票委，不會只因非農轉弱就停手。
   2026 年底就是明顯的例子：主指數偏鷹（68），子指數顯示背後推手是通膨擔憂（69）以及政策感覺低於中性（42），
   而不是就業過熱（52）。因此不應期待光靠疲弱的非農數據就能讓他們轉向。
2. **官方數據告訴你經濟發生了什麼，子指數告訴你票委怎麼解讀。** 最關鍵的時刻往往是兩者分歧的時候：
   例如 2021 年（核心通膨上升，但票委仍稱之為「暫時性」）、2022-24 年（失業率接近正常水準，但票委形容就業市場極緊），
   以及 2026 年底（票委對通膨的擔憂遠高於預測值，而且在聯邦基金利率仍高於長期中性點陣圖的情況下，就已形容政策低於中性）。

它們的定位：這是每日的「歸因與看法追蹤」工具，用來解釋委員會現在的考量，而不是用來預測殖利率或領先聯準會季度預測的訊號
（見「我們怎麼驗證」）。

### 這是什麼
**US - MM AI FOMC 票委鷹鴿指數**告訴你 FOMC 票委接下來想怎麼做：升息、按兵不動，還是降息。
這三個子指數告訴你**為什麼**。它們用同一批票委的同一批演講、以同樣的方法評分。

| 子指數 | 回答的問題 | 0 | 50 | 100 |
|---|---|---|---|---|
| **US - MM AI FOMC 票委通膨展望指數** | 票委預期未來一年通膨會在哪裡（相對於 2% 目標）？ | 遠低於 2% | 在 2% | 遠高於 2% |
| **US - MM AI FOMC 票委勞動市場緊俏度指數** | 票委認為就業市場有多緊（相對於充分就業）？ | 大量閒置 | 充分就業 | 過熱 |
| **US - MM AI FOMC 票委政策緊縮程度指數** | 票委認為目前的利率政策有多緊（相對於中性利率）？ | 非常寬鬆 | 中性 | 非常緊縮 |

### 怎麼一起看
- **通膨與勞動市場＝經濟需要多緊的政策。** 高於 50，代表經濟需要偏緊（高於中性）的政策；低於 50，代表需要偏鬆（低於中性）的政策。
- **政策緊縮程度＝目前政策實際上有多緊。**
- **兩者對照：** 只要經濟需要的政策比目前更緊，票委就會想**升息**——就算兩者都在 50 以下也一樣（例如 2015-18 年，
  經濟只需要微幅寬鬆，但當時利率處於極度寬鬆）。相反地，當政策比經濟需要的更緊，票委就會想**降息**（例如 2024 年）。

| 期間 | 經濟（通膨與勞動市場平均） | 政策緊縮程度 | 票委想做什麼 |
|---|---|---|---|
| 2015-18 | 39-53 | 17-36（非常寬鬆） | 升息：政策比經濟需要的鬆太多 |
| 2019 | 49 | 45（接近中性） | 小幅「預防性」降息：大致相當 |
| 2022 | 70 | 34（寬鬆） | 快速升息：政策遠遠落後過熱的經濟 |
| 2024 | 57 | 69（緊縮） | 降息：政策比經濟需要的還緊 |
| 2026 年底 | 61（通膨 69、就業 52） | 42（低於中性） | 升息：通膨偏熱且政策感覺又偏鬆 |

這是一個判讀原則，不是公式。在零利率時期（2009-15）效果不好，因為當時經濟需要的支撐，超過降息所能提供的。

### 兩個常見的誤解
1. **「政策緊縮程度跟主指數是同一回事。」** 不是。主指數是**票委現在想踩油門還是煞車**（升息、按兵不動、還是降息）；
   政策緊縮程度是**他們認為目前利率已經處在什麼位置**（寬鬆、中性、還是緊縮）。兩者幾乎不同步（相關係數約 −0.07），
   必須搭配看才能讀懂整個循環：
   - 2009-15 年，票委認為政策非常寬鬆（緊縮程度約 17），但想*維持*現狀，所以主指數停在 50 附近（按兵不動）。
   - 2026 年底，票委想升息（主指數約 68），同時認為政策低於中性（緊縮程度約 42）——代表他們還沒覺得利率已經緊縮。
2. **「2017-18 年通膨展望低於 50，那聯準會為什麼升息？」** 因為當時票委說通膨*低於或接近* 2%。鮑爾在
   2018 年說通膨「接近 2% 目標」、風險「大致平衡」。升息來自另外兩個因素，圖上都看得到：
   - 勞動市場很緊，票委預期日後會推升通膨（勞動市場緊俏度約 58）；
   - 退出寬鬆政策：鮑爾在 2018 年 10 月說利率「離中性還很遠」（政策緊縮程度約 36）。

### 怎麼編製
1. AI 模型閱讀每一篇 FOMC 票委的演講，回答三個問題：通膨展望、勞動市場、政策有多緊。每個答案是 0-10
   （×10 換成 0-100）；講者沒提到就記為「未提及」。
2. 每位票委每天的看法，根據他到當天為止的演講估計（與主指數相同的濾波方法：最新的演講權重最大，
   久未發言的票委會逐漸靠向委員會整體看法）。
3. 每個子指數是當時所有票委看法的平均。

每日更新，自 2008 年 3 月起。可重複性：同一篇演講評分兩次，分數完全相同的比例為 78-86%，相差一級以內為 97-99%。

### 我們怎麼驗證
每個子指數衡量的看法，同一批票委每年也會在聯準會的經濟預測摘要（SEP）中，以數字公布四次。
如果子指數是對的，它就應該跟著這些公布的數字走。我們在 2012 到 2026 年全部 59 次 SEP 會議上做了比較。

![子指數與聯準會自身預測的比較](output/fomc_voter_subindexes_vs_sep_zh.png)

| 子指數 | 比較對象（來自 SEP） | 相關係數 |
|---|---|---|
| 通膨展望 | 明年 PCE 通膨預測值減 2% | 0.88 |
| 勞動市場緊俏度 | 長期失業率減今年失業率預測值 | 0.85 |
| 政策緊縮程度 | 聯邦基金利率減聯準會長期利率（聯準會自己估計的中性利率） | 0.97 |

**這說明了什麼：**
- **走勢是對的。** 每條線都跟著聯準會自己的數字走：2012-20 年通膨低於目標、2020 年疫情衝擊、
  2022 年通膨衝擊、2023-24 年政策高於中性利率。
- **50 的意義站得住。** 政策緊縮程度的 50，正好對應聯邦基金利率等於聯準會自己估計的中性利率。
- **真正有意思的是兩者分歧的時候。** 也就是票委的說法與他們的預測數字不一致的期間：
  - 通膨，2025-26 年：票委談到通膨時明顯認為高於目標（約 65-69），但預測值只比 2% 高約 0.3-0.5 個百分點。
  - 勞動市場，2022-24 年：失業率接近長期水準，但票委形容就業市場非常緊（最高約 75），當時職缺數與薪資成長都遠高於正常水準。
  - 政策緊縮程度，2026 年底：票委形容政策已低於中性（約 42），但聯邦基金利率仍高於聯準會公布的長期中性利率。

**這沒有說明什麼：** 子指數不會比 SEP 先動。兩次 SEP 會議之間子指數的變化，無法預測下一次 SEP 修正的方向
（沒有一個子指數通過檢驗，主指數也沒有）。請把它們看成委員會看法的每日、標準化讀數，而不是預警訊號。

檢驗方式：比較方法與通過標準在執行前就已寫定（`pilot_subindex/sep_test/PREREGISTRATION.md`）。
勞動市場原本登記的比較對象是*明年*的失業率預測，相關係數較低（0.68），原因是 2021-23 年聯準會預測隔年失業率
會上升，而票委描述的是當時的就業市場。圖表改用今年的預測值，比較基準才一致。完整結果見
`pilot_subindex/sep_test/README.md`。

### 限制
- **它們用來解釋，不用來預測。** 在事先登記的檢驗中，它們對利率或 2 年期公債殖利率變化的預測力，
  並沒有超過主指數（見 `pilot_subindex/README.md`）。
- **通膨與勞動市場子指數與官方數據高度連動**（與核心 PCE、失業缺口的相關係數約 0.9）。
  最有資訊價值的時候，是它們與數據分歧的時候：例如 2021 年（核心 PCE 上升，通膨展望卻偏低，也就是「暫時性」
  的判斷），以及 2025-26 年（核心 PCE 約 3%，通膨展望卻偏高）。
- **政策緊縮程度對照的是聯準會自己的中性利率，而不是模型估計值。** 它與「聯邦基金利率減聯準會長期利率」
  高度吻合（0.97），與「實質利率減 HLW 模型中性利率」的吻合度較低（0.77）。兩者在 2021-22 年差距最大：
  當時通膨很高，實質利率看起來遠低於中性，但票委並沒有這樣描述政策。
- **沒有領先性。** 沒有一個子指數會比下一次 SEP 先動（見「我們怎麼驗證」）。

### 檔案
每日在 `fed_speech_index/` 產生（先 `score_subindex.py`，再 `build_subindexes.py`），輸出於
`fed_speech_index/output/`：
- `fomc_voter_inflation_outlook.csv`、`fomc_voter_labor_tightness.csv`、`fomc_voter_policy_restrictiveness.csv`：
  date、index、low、high（95% 區間）
- `fomc_voter_hawkish_dovish_subindexes.csv`：date、voter_index、inflation_outlook、labor_tightness、
  policy_restrictiveness

圖表（不在每日排程中），在專案根目錄執行：
- `output/fomc_voter_hawkish_dovish_subindexes.png`，對外發布的圖表：
```bash
fed_speech_index/.venv/bin/python "fed subcomponent/make_chart.py"
```
- `output/fomc_voter_subindexes_vs_sep.png`，與 SEP 的比較（用於說明文件，不對外發布）。
  每次有新的 SEP，先下載並解析，再重跑檢驗，圖表才會包含最新一次會議：
```bash
uv run --no-project --with pandas --with lxml --with html5lib --with beautifulsoup4 python pilot_subindex/sep_test/parse_sep.py
```
```bash
uv run --no-project --with pandas --with statsmodels --with matplotlib python pilot_subindex/sep_test/test_sep.py
```
```bash
fed_speech_index/.venv/bin/python "fed subcomponent/make_validation_chart.py"
```
