# US - MM AI FOMC Voter Hawkish-Dovish Subindexes

[English](#english) · [繁體中文](#繁體中文)

---

## English

### What they are
The **US - MM AI FOMC Voter Hawkish-Dovish Index** tells you what FOMC voters want to do next: hike, hold or cut.
The three subindexes tell you **why**. They are scored from the same speeches by the same voters, in the same way.

| Subindex | Question it answers | 0 | 50 | 100 |
|---|---|---|---|---|
| **US - MM AI FOMC Voter Inflation Outlook Index** | Where do voters expect inflation to be over the next year, compared with the 2% target? | well below 2% | at 2% | well above 2% |
| **US - MM AI FOMC Voter Labor Tightness Index** | How tight do voters think the job market is, compared with full employment? | lots of slack | full employment | overheating |
| **US - MM AI FOMC Voter Policy Restrictiveness Index** | How tight do voters think interest-rate policy is right now, compared with neutral? | very loose | neutral | very tight |

### How to read them together
- **Inflation and labor = what the economy needs.** Above 50, the economy needs tighter policy. Below 50, looser.
- **Restrictiveness = what policy is already doing.**
- **Voters want to hike when the economy needs more tightening than policy already gives, and cut when it needs less.**

| Period | Economy (average of inflation, labor) | Policy restrictiveness | What voters wanted |
|---|---|---|---|
| 2015-18 | 39-53 | 17-36 (loose) | hike: policy looser than the economy needed |
| 2019 | 49 | 45 | small "insurance" cuts: about even |
| 2022 | 70 | 34 (loose) | fast hikes: far behind |
| 2024 | 57 | 69 (tight) | cuts: policy tighter than needed |

This rule is a guide, not a formula. It works poorly at zero interest rates (2009-15), when the economy needed
more help than a rate cut could give.

### Two common misreadings
1. **"Restrictiveness is the same as the main index."** No. The main index is what voters want to *do*.
   Restrictiveness is where they think policy *is*. They barely move together (correlation about −0.07). Example:
   in 2009-15 voters said policy was very loose (restrictiveness about 17) and wanted to keep it that way, so
   the main index sat near 50.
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

### Limits
- **They explain, they don't forecast.** In a pre-registered test they did not predict rate or 2-year yield
  changes beyond the main index (`pilot_subindex/README.md`).
- **Inflation and labor follow the data closely** (correlation about 0.9 with core PCE and the unemployment gap).
  They are most informative when they split from the data: for example 2021 (inflation outlook low while core PCE
  rose: the "transitory" call) and 2025-26 (inflation outlook high while core PCE was about 3%).
- **Restrictiveness has no official equivalent.** The same real interest rate (about 0.6%) read as very loose in
  March 2009 and as tight in Nov 2022. This index puts both on one scale.

### Files
Built daily in `fed_speech_index/` (`score_subindex.py`, then `build_subindexes.py`), published in
`fed_speech_index/output/`:
- `fomc_voter_inflation_outlook.csv`, `fomc_voter_labor_tightness.csv`, `fomc_voter_policy_restrictiveness.csv`:
  date, index, low, high (95% range)
- `fomc_voter_hawkish_dovish_subindexes.csv`: date, voter_index, inflation_outlook, labor_tightness,
  policy_restrictiveness

Chart (not part of the daily job): `output/fomc_voter_hawkish_dovish_subindexes.png`, drawn by
```bash
fed_speech_index/.venv/bin/python "fed subcomponent/make_chart.py"      # from the repository root
```

---

## 繁體中文

### 這是什麼
**US - MM AI FOMC 票委鷹鴿指數**告訴你 FOMC 票委接下來想怎麼做：升息、按兵不動，還是降息。
這三個子指數告訴你**為什麼**。它們用同一批票委的同一批演講、以同樣的方法評分。

| 子指數 | 回答的問題 | 0 | 50 | 100 |
|---|---|---|---|---|
| **US - MM AI FOMC 票委通膨展望指數** | 票委預期未來一年通膨會在哪裡（相對於 2% 目標）？ | 遠低於 2% | 在 2% | 遠高於 2% |
| **US - MM AI FOMC 票委勞動市場緊俏度指數** | 票委認為就業市場有多緊（相對於充分就業）？ | 大量閒置 | 充分就業 | 過熱 |
| **US - MM AI FOMC 票委政策緊縮程度指數** | 票委認為目前的利率政策有多緊（相對於中性利率）？ | 非常寬鬆 | 中性 | 非常緊縮 |

### 怎麼一起看
- **通膨與勞動市場＝經濟需要什麼。** 高於 50，代表經濟需要更緊的政策；低於 50，需要更鬆的政策。
- **政策緊縮程度＝政策已經做了多少。**
- **當經濟需要的緊縮多於政策已經提供的，票委就想升息；少於的時候，就想降息。**

| 期間 | 經濟（通膨與勞動市場平均） | 政策緊縮程度 | 票委想做什麼 |
|---|---|---|---|
| 2015-18 | 39-53 | 17-36（寬鬆） | 升息：政策比經濟需要的還鬆 |
| 2019 | 49 | 45 | 小幅「預防性」降息：大致持平 |
| 2022 | 70 | 34（寬鬆） | 快速升息：遠遠落後 |
| 2024 | 57 | 69（緊縮） | 降息：政策比需要的還緊 |

這是一個判讀原則，不是公式。在零利率時期（2009-15）效果不好，因為當時經濟需要的支撐，超過降息所能提供的。

### 兩個常見的誤解
1. **「政策緊縮程度跟主指數是同一回事。」** 不是。主指數是票委想要*做*什麼；政策緊縮程度是他們認為政策
   *目前在*哪裡。兩者幾乎不同步（相關係數約 −0.07）。例如 2009-15 年，票委認為政策非常寬鬆（緊縮程度約 17），
   而且想維持寬鬆，所以主指數停在 50 附近。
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

### 限制
- **它們用來解釋，不用來預測。** 在事先登記的檢驗中，它們對利率或 2 年期公債殖利率變化的預測力，
  並沒有超過主指數（見 `pilot_subindex/README.md`）。
- **通膨與勞動市場子指數與官方數據高度連動**（與核心 PCE、失業缺口的相關係數約 0.9）。
  最有資訊價值的時候，是它們與數據分歧的時候：例如 2021 年（核心 PCE 上升，通膨展望卻偏低，也就是「暫時性」
  的判斷），以及 2025-26 年（核心 PCE 約 3%，通膨展望卻偏高）。
- **政策緊縮程度沒有官方對應數據。** 同樣約 0.6% 的實質利率，在 2009 年 3 月被視為非常寬鬆，在 2022 年
  11 月卻被視為偏緊。這個指數把兩者放在同一把尺上比較。

### 檔案
每日在 `fed_speech_index/` 產生（先 `score_subindex.py`，再 `build_subindexes.py`），輸出於
`fed_speech_index/output/`：
- `fomc_voter_inflation_outlook.csv`、`fomc_voter_labor_tightness.csv`、`fomc_voter_policy_restrictiveness.csv`：
  date、index、low、high（95% 區間）
- `fomc_voter_hawkish_dovish_subindexes.csv`：date、voter_index、inflation_outlook、labor_tightness、
  policy_restrictiveness

圖表（不在每日排程中）：`output/fomc_voter_hawkish_dovish_subindexes.png`，用以下指令產生：
```bash
fed_speech_index/.venv/bin/python "fed subcomponent/make_chart.py"      # 在專案根目錄執行
```
