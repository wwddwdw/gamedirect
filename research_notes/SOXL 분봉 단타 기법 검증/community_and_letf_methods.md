# Community minute-chart day-trading / scalping methods (English-language communities) with a focus on 3x leveraged ETFs (SOXL/SOXS/TQQQ/SQQQ)

Research date: 18 December 2026. Purpose: a catalog of DISTINCT community methods written as rules that can be coded on 1-minute OHLCV bars and tested on SOXL, regular session of 17 December 2026.

**How this was collected (read before using):**
- Page fetching worked only for GitHub. Reddit, YouTube, Elite Trader, Substack, TradingView etc. could NOT be opened, and Reddit could not even be targeted by the search tool. Everything not marked `[GitHub-read]` comes from **web-search result summaries** and may be incomplete or paraphrased (`[search-summary]`). Reddit content was only visible through redlib mirror pages surfaced by search (r/RealDayTrading only). **Upvote/reply counts were never visible**; the only popularity signals captured are GitHub stars.
- The web-search budget (shared with the other agents of this session) ran out after roughly 60 searches by this agent. Topics that were planned but NOT searched (or only half searched) are listed in the Gaps of each section. No rule or parameter below was invented: where a source was vague, the source text is given first and my own mechanical reading follows, labelled **Interp (mine)**.
- Verification done after writing: every URL in this file was matched against the search results / GitHub listings actually returned in the session, and the quoted figures and parameters were re-checked against those results and the downloaded repository files. Words inside quotation marks are the wording of the search summary or the repository file; for `[search-summary]` items that wording may itself be a paraphrase of the original page.
- Rating: **A** = fully mechanical as stated; **B** = partly discretionary (Interp given); **C** = not testable on bar data.
- Data codes: **D0** same-day RTH 1-min OHLCV only · **D1** prior-day RTH high/low/close · **D2** premarket/overnight bars · **D3** multi-day intraday history (n sessions) · **D4** daily-bar history (e.g. ATR14) · **D5** other symbols · **D6** tick / Level 2 (not testable on bars).

**Catalog index (54 entries; parameter variants are grouped inside each entry)**

| ID | Method | Rating | Data | Section |
|---|---|---|---|---|
| M01 | r/RealDayTrading "A Simple Strategy": relative strength vs SPY + SPY trendline break | B | D5, D4 | KQ1 |
| M02 | r/RealDayTrading basic RS/RW intraday setup: VWAP / 8-EMA bounce, HOD-anchored VWAP break | B | D5, D4, D1 | KQ1 |
| M03 | r/RealDayTrading VWAP-side rule + Heikin-Ashi daily continuation (filter set) | A (filter) | D4 | KQ1 |
| M04 | VWAP trend following (1-min close above/below session VWAP) | A | D0 | KQ1 |
| M05 | First-5-minute-candle direction ORB (Zarattini/Aziz) and its variants | A | D0 (+D4, D5 for variants) | KQ1 |
| M06 | Classic ORB: first close beyond the 5/15/30/60-min range | A | D0 (+D4) | KQ1 |
| M07 | ORB break then first pullback to VWAP ("viral reel") | B | D0 | KQ1 |
| M08 | ORB pullback / retest of the broken range edge (incl. volume-profile retrace) | A/B | D0 (+D4) | KQ1 |
| M09 | VWAP bounce / rejection-candle pullback | A/B | D0 (+D4) | KQ1 |
| M10 | VWAP standard-deviation band fade / z-score reversion | A | D0 | KQ1 |
| M11 | 9/21 (9/20) EMA cross family with VWAP or 200-EMA filter | A | D0 | KQ1 |
| M12 | MACD cross away from zero + 200 EMA | A | D0 | KQ1 |
| M13 | RSI regular divergence at swing points | A | D0 | KQ1 |
| M14 | Supertrend flip | A | D0 | KQ1 |
| M15 | Break and retest of a swing level | A | D0 | KQ1 |
| M16 | Premarket high/low (premarket range) break, with or without retest | B | D2 | KQ1 |
| M17 | Prior-day high/low sweep-and-reclaim fade ("liquidity sweep") | A | D1 | KQ1 |
| M18 | Red-to-green / green-to-red (prior-close cross) | A/B | D1 | KQ1 |
| M19 | 3-bar play / 4-bar play | B | D0 | KQ1 |
| M20 | TheStrat combos (2-1-2, 3-1-2, 2-2 reversal; inside-bar break) | A | D0 | KQ1 |
| M21 | ICT Silver Bullet (10:00–11:00 fair-value-gap; 9 AM range sweep version) | A/B | D2 (09:00 bar) | KQ1 |
| M22 | Momentum micro-pullback / Gap-and-Go (Warrior Trading style) | B | D1, D2 | KQ1 |
| M23 | Andrew Aziz playbook: ABCD / bull flag, 9/20 EMA trade, VWAP false breakout, reversal | B | D0 | KQ1 |
| M24 | SMB Capital scalps: Fashionably Late, Opening Drive, Back$ide, Hitchhiker, Second Chance | B | D0 | KQ1 |
| M25 | "Noise area" intraday momentum (Zarattini/Aziz/Barbon) | A | D3 (14), D1 | KQ1 |
| M26 | NAS100 "strategy I couldn't break": noise band + 8-bar breakout + efficiency ratio + ATR trail | A | D3 (14), D1 | KQ1 |
| M27 | Raschke "Holy Grail": ADX>30 + pullback to 20 EMA | A/B | D0 | KQ1 |
| M28 | Generic indicator scalps from the freqtrade community repo (Stoch/EMA-channel, BB+RSI, BB-1.5%, MACD+CCI, TEMA, ADX) | A | D0 | KQ1 |
| M29 | useThinkScript 1-minute scalps: EMA-10 side filter with 0.5-ATR target; TSI/MACD/EMA + premarket-high pullback | B | D0, D2 | KQ1 |
| M30 | SOXL intraday momentum: noise band + VWAP confirmation on a 20-minute decision cadence | A | D3 (1), D1 | KQ2 |
| M31 | TQQQ opening-range direction from the first five 1-minute bars | A | D0 (+D4) | KQ2 |
| M32 | Signal on the underlying / index, execution in the 3x ETF (NQ 09:25 bar, SPY trend, QQQ+SOXX candles) | A/B | D5 | KQ2 |
| M33 | Bull/bear fund flip with buy-stops on both (Elite Trader "pair daytrading") | B | D5 | KQ2 |
| M34 | SOXL 1-min VWAP + RSI mean reversion ("Hermes" bot) | A | D0 | KQ2 |
| M35 | SOXL 1-min 10-minute ORB momentum with volume + RSI filter ("WQ Brain" bot) | A | D0 | KQ2 |
| M36 | SOXL Supertrend family (Trend Surge; ML capstone) | A | D0 (+VIX) | KQ2 |
| M37 | Fixed-increment bracket scalps on 3x ETFs (cents or percent) | A/B | D0 | KQ2 |
| M38 | Late-day momentum: first-half-hour sign → last half hour; leveraged-ETF rebalancing flow | A | D1 (+D5) | KQ2 |
| M39 | "SOXL Breakout" TradingView indicator (09:25 open levels) | C (rules not captured) | D2 | KQ2 |
| M40 | SOXL discretionary level ideas: premarket H/L, prior close, VWAP roll-over, anchored-VWAP targets | B | D1, D2 | KQ2 |
| M41 | Crabel opening-range breakout with "stretch" (+ NR4/NR7/inside-day filter) | A | D4 (10–11 daily bars) | KQ3 |
| M42 | Mark Fisher ACD (opening range, A up / A down, C reversal, pivot range) | B | D1, D4 | KQ3 |
| M43 | Elite Trader 15-minute open-range scalp (1-point target/stop, 1-minute time stop) | A/B | D0 | KQ3 |
| M44 | Trade2Win "100% Mech Stock Day Trade System": 5-min range midpoint pivot + failed breakout | B | D4 (9 days) | KQ3 |
| M45 | Opening gap fade to prior close (Forex Factory rules + gap-size statistics) | A | D1 | KQ3 |
| M46 | Forex Factory "5Min Intraday System": 50-SMA angle + pullback into the 10/21 EMA zone | B | D0 | KQ3 |
| M47 | Initial Balance family: IB breakout with pullback, IB-low reclaim → VWAP, IB extension fade | A | D0 (+D3) | KQ3 |
| M48 | Kenny Glick dual-VWAP gap reversal (1-min VWAP + 2-day anchored VWAP) | B | D2, D3 (1) | KQ3 |
| M49 | Quantified Strategies' seven intraday set-ups (gap rebound, VWAP rebound, afternoon momentum …) | B (rules mostly paywalled) | D1, D4 | KQ3 |
| M50 | NYSE TICK extreme fade (±1000) | C for SOXL-only data | D5 ($TICK) | KQ3 |
| M51 | Overnight high/low fade in the first hour | A | D2 | KQ3 |
| M52 | Raschke "Anti" (3-10 oscillator first pullback) | B (thin) | D0 | KQ3 |
| M53 | Camarilla pivots: H3/L3 fade, H4/L4 breakout | A | D1 | KQ4 |
| M54 | Floor pivots (P/R1/S1) fade-or-break | B (thin) | D1 | KQ4 |

---

## Key Question 1 — Reddit and general retail communities: the concrete minute-chart strategies people share (VWAP, ORB, EMA cross, premarket/prior-day levels, pattern plays)

### Takeaway
The community repertoire collapses into a small number of families: (1) opening-range rules, (2) VWAP trend / pullback / band-fade rules, (3) EMA or oscillator crosses, (4) break-and-retest or sweep-and-reclaim of a reference level, and (5) bar-pattern triggers (3-bar play, TheStrat, micro-pullback). Only the opening-range and VWAP/noise-band momentum families have written rules precise enough to code without interpretation plus independent replications, and those replications consistently show thinner, cost-sensitive and regime-dependent edges than the original claims.

### Cited Findings

#### M01 — r/RealDayTrading "A Simple Strategy" (HSeldon2020, Jul 2021) `[search-summary of redlib mirrors]`
1. Source: [mirror of the Reddit thread](https://reddit.birdcat.cafe/r/RealDayTrading/comments/origab/a_simple_strategy/h6nbkw9/?context=3) (same path on reddit.com); 2025 restatement in the sub's ["Strategy overview"](https://redlib.hackliberty.org/r/RealDayTrading/comments/1k09xap/strategy_overview); related ["Understanding and figuring out relative strength"](https://redlib.hackliberty.org/r/RealDayTrading/comments/otpd7a/understanding_and_figuring_out_relative_strength/h6y06cn/?context=3) and ["Simple RS strategy using trendline"](https://redlib.hyperreal.coffee/r/RealDayTrading/comments/ty0tjw/simple_rs_strategy_using_trendline_great_for). Popularity not visible.
2. Timeframe/instrument: 5-minute chart, individual stocks charted next to SPY.
3. Entry (as summarised): find 3–5 stocks that "do not go down on the 5-min basis when SPY does" and "go up a lot on just the slightest bullish 5-min candle on SPY"; watch them ~30–45 minutes after the open; draw the downtrend line on SPY; "the moment SPY breaches that downward trendline to the upside, go long on the stocks in your list, as long as they have maintained their Relative Strength". If SPY is already strongly bullish, no need to wait. Relative strength is judged "over a 5-min basis, going back the last 12 candles (or 1 hr)".
4. Exit: take profits when the stocks no longer look stronger than SPY. No stop rule in the summary.
5. Filters: bullish daily chart, no immediate resistance, good volume.
6. Data: SPY 5-min bars (D5), daily chart (D4).
7. Claims/push-back: no performance data; one commenter: "I used his strategy for a while without much to show for it".
8. Rating B. **Interp (mine)** for a single 3x ETF: RS_t = SOXL's return over the last twelve 5-min bars minus β × SPY's return over the same bars, where β is SOXL's trailing beta to SPY estimated from prior days (a flat 3× is not appropriate because SOXL tracks a semiconductor index, not the S&P 500); require RS_t > 0 on each of the last three 5-min bars. SPY trendline = line through the two most recent confirmed 5-min swing highs (3 bars each side); trigger = first SPY 5-min close above it after 10:00. Exit = RS_t < 0 on two consecutive 5-min bars or session end. Note the method was written for stocks, not for a leveraged sector ETF.

#### M02 — r/RealDayTrading "Introduction to basic RS/RW intraday setup" (Sep 2024, moderator-linked) `[search-summary]`
1. Source: [redlib mirror](https://red.bismuth.it/r/RealDayTrading/comments/1flgu80/introduction_to_basic_rsrw_intraday_setup_by/lo3w88m/?context=3).
2. 5-minute entries; RS/RW itself is read on D1/H2/H1 ("Go look at the D1 or the H2 or the H1 if you want to find if a stock has RS/RW").
3. Entry: "Vet the D1 ensure no nearby possible S/R"; "find setups only where stocks have bounced off intraday support (particularly VWAP)" or the 8-EMA; "Enter on break of either the HOD/LOD AVWAP, or its 1stdev line. Trades with a L+ or H- trade on the M5 are better" (the L+/H- shorthand was not explained in the summary).
4. Exit: mental stop is not always VWAP/8-EMA: "I often use pivot points and I will just pick the first pivot point OR first major S/R above/below VWAP".
5. Filters: daily trend, RS vs SPY.
6. Data: D5 (SPY), D4, D1 (pivot points).
7. No performance claim; moderators say it must be read with the wiki.
8. Rating B. **Interp (mine)**: long only if price > session VWAP and prior-day close < today's price (daily strength proxy); after a pullback bar whose low touches VWAP or EMA8 (5-min) and closes above it, compute an anchored VWAP starting at the bar of the current high of day; buy the first 5-min close above that AVWAP; stop = close below session VWAP; exit at session end or stop.

#### M03 — r/RealDayTrading side-of-VWAP and Heikin-Ashi continuation rules (filter set) `[search-summary]`
- A 2025 summary of the sub's method lists: do not short a stock above VWAP on the 5-minute chart, do not go long below VWAP on the 5-minute chart, and require at least 2 days of trend continuation on Heikin-Ashi (daily) candles before entry — [Strategy overview mirror](https://redlib.hackliberty.org/r/RealDayTrading/comments/1k09xap/strategy_overview). Rating A as a filter (D4 for the daily HA part). One wiki-derived remark: Hari "would prefer to not miss out on potential profits than to wait for a pullback for a safer entry" — [RDT mirror](https://red.bismuth.it/r/RealDayTrading/s/YWswJkBrwy).

#### M04 — VWAP trend following ("VWAP: the Holy Grail for day trading systems", Zarattini & Aziz 2023; widely re-posted in retail forums and TradingView) `[search-summary]`
1. Sources: [Concretum paper page](https://concretumgroup.com/volume-weighted-average-price-vwap-the-holy-grail-for-day-trading-systems/), [Bear Bull Traders](https://bearbulltraders.com/?p=2606339), [QuantConnect reproduction](https://www.quantconnect.com/terminal/cache/embedded_backtest_b115d0894231d55994b1068202f6c0ae.html), [QuantConnect "not so fast" thread](https://www.quantconnect.com/forum/discussion/16706/bear-bull-traders-039-paper-on-quot-the-holy-grail-quot-not-so-fast/), [TradingView port](https://www.tradingview.com/script/eW0WEBJw-KICHGDS-VWAP-Grail-Zarattini-Aziz-intraday-VWAP-trend/).
2. 1-minute bars; QQQ and TQQQ.
3. Entry: session VWAP reset at 09:30 ET; long when a 1-minute bar closes above VWAP, short when it closes below; reverse on every cross; full equity.
4. Exit: opposite cross; flat before the close (replication detail: flatten one minute before the close and wait one minute after the open).
5. Filters: none.
6. Data: D0.
7. Claim: QQQ $25,000 → $192,656 (671%), Sharpe ≈ 2.1, Jan 2018–Sep 2023; TQQQ version larger. Push-back: "several public replications reported far lower numbers"; the TradingView port's author notes that with 16–18 trades a day costs decide everything and a one-cent slippage assumption turned the backtest negative; a vendor article argues minute bars misstate VWAP versus tick data ([Pineify](https://pineify.app/algorithmic-trading/vwap-trading-algorithm)). A SOXL-specific page repeats the same long-above/short-below-VWAP idea on 1- or 5-minute charts without evidence ([Vestinda](https://www.vestinda.com/academy/soxl-scalping-boost-profits-with-semiconductor-bull-x-shares)).
8. Rating A.

#### M05 — First-5-minute-candle direction ORB (Zarattini & Aziz, "Can Day Trading Really Be Profitable?") and variants `[search-summary + GitHub-read]`
1. Sources: [SSRN 4416622](https://papers.ssrn.com/abstract=4416622), [CXO summary](https://www.cxoadvisory.com/technical-trading/day-trading-with-an-opening-range-breakout-strategy), [independent replication repo (3★)](https://github.com/giovannibrusco/zarattini-2023-orb-qqq), [second replication repo (5★)](https://github.com/alfredoberlose/ORB-Day_Trading_Strategy-QQQ), [QuantConnect "Trade Plan"](https://www.quantconnect.com/forum/discussion/19569/trade-plan/).
2. 5-minute bars; QQQ, and TQQQ "to circumvent broker leverage constraints".
3. Entry: if the first 5-minute candle (09:30–09:35) closes above its open go long at the open of the second candle; if it closes below, go short; doji = no trade.
4. Exit: stop at the first candle's low (long) / high (short) = 1R; target 10R; otherwise close at the session end. Sizing in the paper/replication: 1% equity risk, 4× leverage cap.
5. Filters: none in the base rule.
6. Data: D0.
7. Claim: 1,484% on TQQQ 2016–2023 vs 169% for passive QQQ. Push-back: the replication reproduces it (1,775 trades, Sharpe 1.06) but shows "the +10R target is nearly decorative" (hit on ~2–3% of trades; ~75% exit on the stop, ~22% at the close), net PnL crosses zero at about 2.2 cents/share of entry slippage, and 2022 alone is 38% of the PnL — [replication README](https://github.com/giovannibrusco/zarattini-2023-orb-qqq). An MQL5 blog reports "gross reproduced, net zero" on five indices ([MQL5](https://www.mql5.com/en/blogs/post/776235)).
8. Rating A. **Variants to test under this entry:**
   - (a) ATR stop: stop = 5% of the 14-day ATR, no target, hold to stop or close — [CXO summary](https://www.cxoadvisory.com/technical-trading/day-trading-with-an-opening-range-breakout-strategy). Needs D4.
   - (b) 1-minute-bar form: compare the close of the 5th 1-minute bar with the open of the 1st; enter at the open of the 6th bar — [Concretum Substack](https://concretumgroup.substack.com/p/opening-range-breakout-on-tqqq-the) (details in M31).
   - (c) Futures-confirmation filter: trade only if the 09:25 NQ bar has the same colour; this lifted per-share edge from $0.020 to $0.125 after slippage (t = 2.05) but 76% of that PnL is 2022 — [replication README](https://github.com/giovannibrusco/zarattini-2023-orb-qqq). Needs D5.
   - (d) Opening-volume filter: trade only when the volume of the 09:31–09:34 bars is at least the average of the previous 14 sessions; stop at the opposite end of the range; exit 15:55. This pre-registered version failed out of sample (Sharpe −0.18, −0.005R per trade) — [QuantConnect forum](https://www.quantconnect.com/forum/discussion/21814/opening-range-breakout-on-nasdaq-100-futures-pre-registered-replicated-with-real-orders-failed-out-of-sample). Needs D3.
   - (e) TQQQ template: 25% of equity, entry at the open of the second 5-minute bar, stop 5% of ATR-14, close one minute before the session end, one trade per day — [QuantConnect "Trade Plan"](https://www.quantconnect.com/forum/discussion/19569/trade-plan/).

#### M06 — Classic opening-range breakout: first close beyond the range `[GitHub-read + search-summary]`
1. Sources: [TradingSignalBot open-source Pine rules (43★)](https://github.com/TradingSignalBot/tradingview-strategies) (a vendor's codification of "the version of the strategy as it is commonly taught"); Substack tests: [ORB autopsied, 1,126 trades](https://oosreport.substack.com/p/the-opening-range-breakout-autopsied), [Opening-Range Teardown](https://kaiyasuda.substack.com/p/the-opening-range-teardown), [ES half-range study](https://empiricalab.substack.com/p/opening-range-breakout-es), [30 Minute Edge](https://algorithmictoken.substack.com/p/systematic-edge-the-30-minute-edge); [Elite Trader ORB thread](https://www.elitetrader.com/et/threads/opening-range-breakout-strategy.376917/).
2. 5-minute candles with a 15-minute range by default (GitHub rule); community variants use 5, 15, 30 or 60 minutes.
3. Entry (GitHub rule, exact): range = first 15 minutes after 09:30 New York; "the first candle to close above its high is a buy, below its low a sell. One signal a day, the first break only, and none after the last entry time".
4. Exit: "The stop is the other side of the range (or its middle); the targets are multiples of the stop distance" (1R / 2R / 3R).
5. Filters in variants: range width between 0.3 and 2.5 × ATR(14), one trade per session, entry no later than 15:00 (30-minute version on NAS100) — [30 Minute Edge](https://algorithmictoken.substack.com/p/systematic-edge-the-30-minute-edge); range at least 0.35% of price (one TradingView script's default), or a minimum OR size of 0.5–1.5 as an ATR fraction (another script) — search summary of TradingView ORB scripts such as [US Market ORB Atlas Strategy](https://de.tradingview.com/script/8dEIabqq-US-Market-ORB-Atlas-Strategy/) and [ORB Session Strategy [JOAT]](https://www.tradingview.com/script/JCDja5a6-Opening-Range-Breakout-Session-Strategy-JOAT/) (which script carries which default was not pinned); 15-minute range, entry on a 1-minute close above the range high with VIX below its prior close (options version) — [Lay Quant](https://layquant.substack.com/p/emergency-qqq-orb-strategy-update).
6. Data: D0 (D4 for ATR filters; VIX for the Lay Quant filter).
7. Evidence: on QQQ CFD data the 5-minute version averaged +0.098R per trade, 15-minute +0.110R, 30-minute +0.114R, 60-minute +0.061R; win rate 39.5%; "twenty trades — 1.8% of the sample — produced 97% of the profit" — [oosreport](https://oosreport.substack.com/p/the-opening-range-breakout-autopsied). Another author: 5-minute ORB on QQQ over the last year had profit factor 0.97, rising to 1.04 and 1.17 as the range widens — [Kai Yasuda](https://kaiyasuda.substack.com/p/the-opening-range-teardown). On ES, 88% of 5-minute breakouts reach half a range further, but only 39% get there before returning to the broken edge — [empiricalab](https://empiricalab.substack.com/p/opening-range-breakout-es). Other target conventions seen in scripts: 50% of the opening-range size, 1.1R, 10R — [TradingView ORB scripts](https://in.tradingview.com/script/VJ9ZHgNB-ORB-Breakout-Strategy). An Elite Trader poster says ORB/volatility breakout "stopped working in the mid/late 2000's" on futures — [Elite Trader](https://www.elitetrader.com/et/threads/opening-range-volatility-breakout-in-the-age-of-the-electronic-markets.295572/) (thread attribution from the search summary).
8. Rating A.

#### M07 — ORB break, then buy the first pullback to VWAP ("viral reel") `[search-summary]`
1. Source: [What Works in Trading (Substack)](https://whatworksintrading.substack.com/p/a-viral-reel-said-buy-the-first-pullback).
2. Nasdaq futures, 5-minute bars (reel); retested on QQQ 5-minute bars, Mar 2011–Jun 2026.
3. Entry: "Wait for the opening range to break. Then buy the first pullback into VWAP."
4. Exit: stop 1.5 × the recent range away; target 2R.
5. Filters: entries 10:00–15:00 New York; one index point round-trip cost.
6. Data: D0.
7. Claim: +76.3R over 732 trades (May 2021–Dec 2024). Push-back: the retest's verdict was not visible in the summary, but it reports that a stop at the low of the range instead of 1.5× range "made the strategy fail for cost-related reasons"; a separate 11-year test of a VWAP pullback found −0.29R per trade over 1,982 trades (34.2% winners) — [MoTradeSystems](https://motradesystems.substack.com/p/the-risk-report-sunday-edition), whose headline is "We tested the 3 most-taught day trading setups on 11 years of data. All three lost." — [MoTradeSystems](https://motradesystems.substack.com/p/we-tested-the-3-most-taught-day-trading).
8. Rating B (opening-range length and "recent range" were not defined in the summary). **Interp (mine)**: OR = 09:30–10:00; long only after a 5-min close above OR high; entry = first later bar whose low ≤ VWAP and close > VWAP; "recent range" = high − low of the last 10 five-minute bars; stop = entry − 1.5 × that; target = 2R; mirror for shorts.

#### M08 — ORB pullback / retest of the broken edge `[GitHub-read]`
1. Sources: [Prat617/strategic (2★), strategy #5](https://github.com/Prat617/strategic); [dws-data/nas-orb-backtester (9★)](https://github.com/dws-data/nas-orb-backtester); [spagnola-analytics/intraday-strategies (2★)](https://github.com/spagnola-analytics/intraday-strategies).
2. 5-minute (Prat617) or 1-minute (dws-data) bars; NQ/ES futures.
3. Entry, version 1 (Prat617): OR = 09:30–10:00; require OR size ≥ 0.3 × ATR(14); after a break above the OR high wait for a bar whose low touches the OR high; enter long when a close breaks back above the OR high with price on the right side of the 20-EMA and volume ≥ 1.2 × its 20-bar average; mirror for shorts; one trade per day.
   Entry, version 2 (dws-data): OR = 09:30–09:45; compute a volume profile (VAH, POC, VAL) from the OR bars; a breakout must be confirmed by a 1-minute close beyond a minimum threshold ("no wick entries"); then wait for a retrace to a volume-profile level inside the range and enter on touch.
4. Exit: v1 — take profit 1.0 × OR range from the breakout level, exit all at 15:45 (the stop distance is not in the README; it advertises R:R 2:1); v2 — the README lists only "Target beyond the ORB extreme", "Stop at the ORB extreme" and "EOD force-close and entry cutoff applied" (no distances or times).
5. Filters: OR size, EMA alignment, volume (v1); unspecified "filtered" set (v2).
6. Data: D0 (+D4 for ATR).
7. Claims: v1 advertises 80–85% win rate / profit factor 2.0–2.8 with no trade list (treat as unverified marketing — the same repo claims >80% for all seven of its strategies); v2 reports 2021–2026: long 198 trades, 42.9% winners, +0.417R; short 80 trades, 42.5%, +0.558R.
8. Rating A (v1, with stop **Interp (mine)** = 0.5 × OR range below entry to match the stated 2:1), B (v2: threshold, which VP level and the filter set are not in the README).

#### M09 — VWAP bounce / rejection-candle pullback `[GitHub-read + search-summary]`
1. Sources: [Prat617 strategy #3](https://github.com/Prat617/strategic); [TradeZella VWAP guide](https://www.tradezella.com/blog/vwap-trading-strategy); [useThinkScript "VWAP Strategy On 1min Time Frame"](https://usethinkscript.com/threads/vwap-strategy-on-1min-time-frame-for-thinkorswim.9278/); [Elite Trader VWAP threads](https://www.elitetrader.com/et/threads/using-the-vwap-while-trading.314882/); [one-minute scalping guide](https://therighttrader.com/learn/trading-strategies/one-minute-scalping); [Aziz-based VWAP script](https://de.tradingview.com/script/jUbbcSNi-VWAP-Long-Entry-PRO).
2. 1- to 5-minute charts.
3. Entry, mechanical version (Prat617): direction bias = side of VWAP at the RTH open (above → longs only); price within 0.20% of VWAP; rejection candle with wick:body ≥ 2.0; volume ≥ 1.2 × 20-bar average.
   Other community wordings: price must have been above VWAP for at least 30 minutes before the pullback (TradeZella); on the 1-minute chart, pullback to VWAP with two stochastics oversold/overbought at the same time, or a break through VWAP followed by a pullback to it (useThinkScript); long after a bullish pullback on VWAP or the upper SD1 with a dynamic stop on the lower SD1 (Elite Trader).
4. Exit: stop 1.5 × ATR(14), target 2.5 × ATR(14), max 3 trades a day, flat 15:45 (Prat617); stop beyond the previous high/low or on the far side of VWAP, profit at the prior swing high/low, holding 0–5 minutes (useThinkScript); stop at the pullback low and exit at 1.5R or on a close back through VWAP (one-minute guide).
5. Filters: skip when momentum is strong enough to push through VWAP against the trend (useThinkScript); VWAP "best used during the early hours" (Elite Trader).
6. Data: D0.
7. Claims: Prat617 advertises 80–88% winners (unverified); "no reliable published win rate exists for this one-minute plan" — [one-minute guide](https://therighttrader.com/learn/trading-strategies/one-minute-scalping); independent tests of VWAP pullbacks are negative or cost-fragile (see M07).
8. Rating A (Prat617 form) / B (others).

#### M10 — VWAP standard-deviation band fade / z-score reversion `[search-summary + GitHub-read]`
1. Sources: [RVWAP Mean Reversion script](https://in.tradingview.com/script/oZcWZsvU-RVWAP-Mean-Reversion-Strategy/); [S&P VWAP Band Reversion script](https://www.tradingview.com/script/aPwLKTZb-S-P-VWAP-Band-Reversion-S-P-500-SPX500-ES-MES-FCD/); [Prat617 strategy #4](https://github.com/Prat617/strategic); [spagnola `vwap_mr`](https://github.com/spagnola-analytics/intraday-strategies).
2. 1- to 5-minute bars; index futures/ETFs.
3. Entry variants: (a) long when price dips below the lower 2-SD band and then crosses back above it, shorts mirrored; (b) sell at VWAP + 2 SD / buy at VWAP − 2 SD, at most one trade per day; (c) z-score of price versus session VWAP beyond ±1.8 together with an exhaustion candle (wick:body ≥ 2) or RSI(14) > 75 / < 25; (d) "enters long when price drops N ticks below VWAP, targeting a return to VWAP", with a trend-filtered variant that uses the prior-day close as directional bias.
4. Exit: VWAP itself (a, d); hard daily close (b); stop 1.5 × ATR(14), flat 15:45, max 3 trades (c); stops in the scripts are a buffer beyond the signal bar, an ATR multiple or a time-based safety exit — none uses a 3-SD stop.
5. Filters: (c) blocks entries when ATR is above its 80th percentile over 100 bars.
6. Data: D0 (D1 for the prior-close bias).
7. Evidence: one script notes "mean-reversion entries may trigger repeated counter-trend stops in strong trends"; a TradingView study says the workable configurations had a median holding period of 50 bars and that holds under 10 bars rarely survived ([TradingView post](https://www.tradingview.com/chart/ES1!/Nor75pZD-Where-the-Edge-Actually-Lives/), promotional and unverified); TrendSpider's case study calls 1-, 5- and 15-minute VWAP strategy results "unremarkable" (1-minute about +2.93% net) — [TrendSpider](https://trendspider.com/blog/daytrading-with-the-vwap-indicator/).
8. Rating A.

#### M11 — 9/21 (or 9/20) EMA cross family `[GitHub-read + search-summary]`
1. Sources: [TradingSignalBot EMA crossover rule](https://github.com/TradingSignalBot/tradingview-strategies); TradingView scripts [Day Trade VWAP + EMA 9/20](https://www.tradingview.com/script/ChIzBtza/), [EMA VWAP Strategy](https://www.tradingview.com/script/2dvhxn9p-EMA-VWAP-Strategy/), [EMA9/21 VWAP ADX Signals](https://www.tradingview.com/script/8mQMofKy/).
2. 1- to 15-minute charts.
3. Entry variants: (a) exact GitHub rule: buy when the 9 EMA closes above the 21 EMA after being at or under it while the close is above the 200 EMA; sell on the cross below with the close under the 200 EMA; one signal per cross. (b) VWAP as trend filter, 9 EMA above 20 EMA, trigger when price crosses under the 9 EMA (pullback buy), "works best on 1- to 5-minute charts". (c) long only when the 9 EMA crosses above VWAP while also above the 21 EMA. (d) 9/21 cross plus VWAP side plus an ADX filter.
4. Exit: (a) stop beyond the lowest low (highest high) of the last 10 candles and at least 0.5 × ATR(14) from entry; targets 1R/2R/3R. Others: stop a few ticks beyond the recent swing or the 21 EMA.
5. Filters: 200 EMA, VWAP side, ADX.
6. Data: D0 (200-EMA warm-up needs earlier bars).
7. Evidence: a backtest of a related EMA/VWAP system "found that the 1-minute chart lost 3.1% and the 15-minute chart made +0.2% under the same rules" and warns to expect losing streaks of 6–7 trades — reported in the search summary of [scalping guides](https://chartinglens.com/blog/scalping-trading-strategy) (exact page among the results not pinned). A Substack author tested "the EMA 9 + VWAP strategy that 'passes a prop challenge 79.9% of the time'" — [What Works in Trading](https://whatworksintrading.substack.com/p/i-tested-the-ema-9-vwap-strategy) (result not visible).
8. Rating A.

#### M12 — MACD cross away from zero with 200-EMA filter `[GitHub-read]`
- Rule (exact): MACD 12/26/9 on the close; buy when the MACD line crosses above its signal line while both are below zero and the close is above the 200 EMA; sell when it crosses below while both are above zero and the close is under the 200 EMA. Stop beyond the lowest low (highest high) of the last ten candles, at least 0.5 × ATR(14) from entry; targets 1R, 1.5R, 2R. Built for 15-minute candles — [TradingSignalBot repo](https://github.com/TradingSignalBot/tradingview-strategies). Data D0. Rating A. No performance stated ("nothing here says how a strategy has done").

#### M13 — RSI regular divergence `[GitHub-read]`
- Rule (exact): swing low/high = a candle whose low (high) is beaten by none of the three before and three after, usable once those three have closed. Bullish: the two most recent swing lows are 5–40 candles apart, the second lower in price and at least 2 points higher in RSI(14), with RSI at the first swing ≤ 35 → buy on the close that confirms the second swing. Bearish: mirror, RSI at the first swing ≥ 65. Stop 0.1 × ATR(14) beyond the second swing and at least 0.5 × ATR(14) from entry; targets 1R/2R/3R; each pair once; 15-minute default — [TradingSignalBot repo](https://github.com/TradingSignalBot/tradingview-strategies). Data D0. Rating A.

#### M14 — Supertrend flip `[GitHub-read]`
- Rule (exact): Supertrend with ATR 10, multiplier 3; the candle that flips the line up is a buy, down a sell; stop = the line's value on that candle; targets 1R/2R/3R; one signal per flip; 1-hour default — [TradingSignalBot repo](https://github.com/TradingSignalBot/tradingview-strategies). Data D0. Rating A. SOXL-specific Supertrend versions are in M36.

#### M15 — Break and retest of a swing level `[GitHub-read + search-summary]`
- Rule (exact): level = latest confirmed swing high (buy) or swing low (sell), five candles each side lower/higher, usable after the fifth following candle closes. Break = a close beyond the level by at least 0.75 × ATR(14). Retest = a candle within twelve candles after the break whose low is at or under the level + 0.1 × ATR(14) and which closes on the broken side → that close is the entry. A close back through the level first voids the setup. Stop beyond the retest candle's extreme + 0.1 × ATR(14), at least 0.5 × ATR(14) from entry; targets 1R/2R/3R; each level once; 15-minute default — [TradingSignalBot repo](https://github.com/TradingSignalBot/tradingview-strategies). Data D0. Rating A. Discretionary playbook wording for the same idea: stop "just beyond the invalidation point" — [TradeZella playbook](https://www.tradezella.com/playbooks/break-retest).

#### M16 — Premarket high/low (premarket range) break, with or without retest `[search-summary]`
1. Sources: [TradingView idea "Trading around PreMarket Levels"](https://in.tradingview.com/chart/NVDA/DjQioWSp-Trading-around-PreMarket-Levels); [Tristan's Box script](https://in.tradingview.com/script/tA0tSNcn-Tristan-s-Box-Pre-Market-Range-Breakout-Retest); [premarket-low break-and-retest idea](https://my.tradingview.com/chart/SPY/FWW72DHA-30-GAIN-with-Break-and-retest-Premarket-Low-Strategy); [NinjaTrader blog](https://ninjatrader.com/futures/blogs/premarket-trading-strategy); [useThinkScript a1cturner thread](https://usethinkscript.com/threads/strategy-based-on-emas-tsi-macd-and-premarket-highs-lows-for-thinkorswim.10866/).
2. 3- or 5-minute closes; stocks and index ETFs.
3. Entry: "wait for a 3/5min close outside of the range to enter" (premarket high/low range). Retest form: after the break, enter on the retest of the level. a1cturner's indicator version: TSI above 10 and rising, price breaking above the premarket high, MACD and EMA alignment, 200-EMA trend filter, then enter on a pullback to the 5 EMA and do not chase an extended move.
4. Exit: "THE STOP LOSS BECOMES A CLOSE IN THE OTHER DIRECTION"; retest form: stop just above the wick high of the retest structure, setup invalid if price closes beyond it; first target the most recent intraday low (take 25–50% off); breakout targets = recent key levels, previous-day high/low, high/low of day.
5. Filters: none stated.
6. Data: D2 (premarket bars), D1.
7. No performance evidence; single-author ideas.
8. Rating B. **Interp (mine)**: PMH/PML = max high / min low of 04:00–09:29 ET; long on the first 5-min RTH close above PMH; stop = first 5-min close back below PMH; targets = prior-day high, then trail; retest form = after the break, buy the first bar whose low ≤ PMH and close > PMH, stop below that bar's low.

#### M17 — Prior-day high/low sweep-and-reclaim fade ("liquidity sweep", "PDH/PDL fade") `[GitHub-read]`
1. Sources: [TradingSignalBot liquidity-sweep rule](https://github.com/TradingSignalBot/tradingview-strategies); [Prat617 strategy #6](https://github.com/Prat617/strategic).
2. 15-minute (TSB) or 5-minute (Prat617) candles.
3. Entry (TSB, exact): levels = previous trading day's high and low; between 03:00 and 12:00 New York a candle that trades above the high sets up a sell, below the low a buy; if a candle closes back inside the level within four candles of the first break (that candle included), its close is the signal; otherwise the level is done for the day; each level once a day. Prat617: 09:30–12:30 ET only; price spikes below PDL and then a close comes back above PDL → long (mirror at PDH); volume ≥ 1.2 × 20-bar average; max 2 trades.
4. Exit: TSB — stop beyond the sweep's furthest price + 0.1 × ATR(14); targets 1R/2R/3R. Prat617 — stop at the 3-bar swing extreme; target session VWAP; flat 15:45.
5. Filters: morning window.
6. Data: D1.
7. Claims: Prat617 advertises 82–88% winners (unverified). Its own weakness list: "On strong trend days, price may break through PDH/PDL without reversing".
8. Rating A.

#### M18 — Red-to-green / green-to-red (prior-close cross) `[search-summary]`
1. Sources: [The Right Trader](https://therighttrader.com/learn/trading-strategies/red-to-green-move); [TradingView R2G/G2R tracker](https://jp.tradingview.com/script/wSvTh08f-Red-to-Green-Green-to-Red-Tracker); [Bullish Bears](https://bullishbears.com/red-to-green-move-stocks/). Also listed (without rules) as a category in Andrew Aziz's slides — [Bear Bull Traders deck](https://bearbulltraders.com/wp-content/uploads/2018/01/Session-4.pdf).
2. 1-minute closes; stocks.
3. Entry: price that opened or traded below the prior day's regular-session close crosses back above it; testable version: "the first one-minute close above the prior close, with volume at least as high as the prior one-minute bar"; a rally that stalls at the prior close without closing above it is not a signal. Script checklist: R2G cross, volume confirmation (1.5×+ preferred, 2×+ ideal), price holding above the prior close. Short mirror = green-to-red.
4. Exit: stop below the cross candle or just under the prior close; target the prior day's high (bearish version: stop at the signal bar's high, target the prior day's low only if it is at least 2R away).
5. Filters: level = regular-session close, premarket trades ignored.
6. Data: D1.
7. "No reliable published win rate exists for the red to green move."
8. Rating A (testable version) / B (others).

#### M19 — 3-bar play / 4-bar play `[search-summary]`
1. Sources: [TradingSim](https://www.tradingsim.com/blog/3-bar-play); [TradingView strategy script](https://in.tradingview.com/script/xO3hDxjU-Three-3-Bar-and-Four-4-Bar-Plays-Strategy); [DayTradingZ](https://daytradingz.com/3-bar-play-pattern/). Associated with Oliver Velez and Jared Wesley (LiveTraders); Wesley's own wording was not found.
2. "Commonly used on 1m, 2m, 5m, and 10m charts".
3. Entry: a wide igniting bar with a full body ("very wide range candle, ideally on high volume"), then one narrow resting bar (two for the 4-bar play) with a relatively equal high that does not retrace more than half of the first bar; buy stop above the resting bar's high (shorts mirrored).
4. Exit: stop below the resting bar's low (script: below the 2nd bar, or the 3rd bar for a 4-bar play); 3R is given only as an example; "it can be all or nothing".
5. Filters: none.
6. Data: D0.
7. No statistics.
8. Rating B. **Interp (mine)**: igniting bar = range ≥ 2 × the average range of the prior 10 bars, body ≥ 70% of range, volume ≥ 1.5 × 10-bar average; resting bar = range ≤ 50% of the igniting bar, low ≥ igniting-bar midpoint, high within 25% of the igniting bar's range of its high; entry = next bar trades above the resting high; stop = resting low; target = 2R.

#### M20 — TheStrat (Rob Smith): 2-1-2, 3-1-2, 2-2 reversal, inside-bar break `[GitHub-read + search-summary]`
1. Sources: [thestrat-suite (39★) signals doc](https://github.com/345-strategies/thestrat-suite/blob/HEAD/docs/concepts/signals.md), [targets-and-stops doc](https://github.com/345-strategies/thestrat-suite/blob/HEAD/docs/concepts/targets-and-stops.md); [LuxAlgo concept page](https://www.luxalgo.com/library/concept/the-strat.md); [TrendSpider guide](https://trendspider.com/learning-center/thestrat-candlestick-patterns-a-traders-guide/).
2. Any timeframe; a "Scalp" preset exists; real candles only (not Heikin-Ashi).
3. Entry: classify each bar versus the previous one: 1 = inside, 2u/2d = breaks one side, 3 = outside. Inside reversal `2d-1-2u`: the bar before the inside bar was 2d, and the current bar trades above the inside bar's high (trigger = inside bar high). 2-2 reversal `2d-2u`: current bar breaks the high of a 2d bar. Inside continuation `2u-1-2u`. 3-1-2: outside bar, inside bar, break of the inside bar. A signal is "in force" only while price holds beyond the trigger.
4. Exit: magnitude target = the extreme of the bar two back (C2) on the break side ("Enter a 2d-1-2u over the inside bar's high, and the target is the high of the 2d bar"); extended target = nearest untested prior swing; stop = opposite extreme of the current or the trigger bar (LuxAlgo: other side of the trigger bar; TrendSpider: beyond the highest point of the pattern — sources differ).
5. Filters: full timeframe continuity (all monitored timeframes green or red versus their opens); optional hammer/shooter requirement on the trigger bar.
6. Data: D0 (higher-timeframe opens for continuity).
7. No performance statistics; 2-2 continuations ship disabled in the suite because "any two trending bars qualify".
8. Rating A.

#### M21 — ICT "Silver Bullet" (10:00–11:00 New York) `[GitHub-read + search-summary]`
1. Sources: [hindsight-finance backtest repo (4★)](https://github.com/hindsight-finance/Silver-Bullet-AM-Session); [TradingView backtest script](https://www.tradingview.com/script/SuBXi3p8-ICT-Silver-Bullet-Backtest/); [Silver Bullet [GBB] study](https://www.tradingview.com/script/teL2dDvS-Silver-Bullet-GBB/); [Backtrex](https://backtrex.com/en/blog/ict-silver-bullet-backtest-results-complete).
2. 1-minute chart; NQ futures and index CFDs.
3. Entry, version 1 (generic): inside 10:00–11:00 look for a three-candle fair value gap and enter on a retrace to its near edge or 50% level. Version 2 (repo, from a YouTube walkthrough): at 10:00 mark the high/low of the 09:00 hourly candle; between 10:00 and 11:00 wait for a 1-minute sweep of one side; require a displacement candle back into the range (body > 1.5 × ATR(20) and ≥ 70% of its range) and an FVG (gap ≥ 0.3 × ATR), order block or breaker; reject setups with reward:risk below 2.5; skip the day if nothing forms by 11:00.
4. Exit: stop beyond the sweep (v2) or the far side of the FVG (v1); target the opposite side of the 9 AM range; move the stop to break-even at 3R; risk 1%.
5. Filters: time window only.
6. Data: D2 (the 09:00–10:00 hour starts before the cash open) + D0.
7. Claims: the source video's 45-day sample had 15 trades and ~5:1 average R:R. Push-back: a study on 1-minute ES/NQ/YM/GC futures 2011–2026 with slippage and commissions concluded "the Silver Bullet hours are not special, and the model is not a profitable strategy on its own" — [Silver Bullet [GBB]](https://www.tradingview.com/script/teL2dDvS-Silver-Bullet-GBB/).
8. Rating A (v2 with the FVG option only) / B (v1).

#### M22 — Momentum micro-pullback / Gap-and-Go (Warrior Trading style) `[search-summary]`
1. Sources: [Micro Pullback Entry System script](https://www.tradingview.com/script/K0f6aI3t-Micro-Pullback-Entry-System/); [Mometic summary](https://blog.mometic.com/how-to-trade-like-warrior-trading-part-2-2); [Warrior Trading Momentum Strategy script](https://ru.tradingview.com/script/RuvGSExs-Warrior-Trading-Momentum-Strategy); [book flashcards](https://www.brainscape.com/flashcards/ross-book-9175339/packs/16078125).
2. 1-minute chart; low-float gappers (not leveraged ETFs).
3. Entry: micro pullback = 1–3 red candles after a surge; buy the first green candle that breaks the prior candle's high. Gap-and-Go: stock gapping (thresholds differ by source: >2%, >4%, >10%), enter on the first consolidation after the gap / first green candle above VWAP.
4. Exit: stop at the pullback low (or below the support candle low); no fixed target in the sources.
5. Filters: volume (the book reportedly requires "100k in volume in the first one minute" for Gap-and-Go).
6. Data: D1 (gap), D2.
7. No official written rulebook found; third-party sources are inconsistent.
8. Rating B. **Interp (mine)** for SOXL: after a 1-min bar making a new high of day, allow 1–3 consecutive lower-close bars that stay above VWAP; buy 1 cent above the last pullback bar's high; stop 1 cent below the pullback low; target 2R or trail under each completed bar's low.

#### M23 — Andrew Aziz / Bear Bull Traders playbook `[search-summary]`
1. Sources: [9/20 trade deck](https://members.bearbulltraders.com/wp-content/uploads/2023/02/Strategy-9-20-Trade.pdf); [course deck](https://bearbulltraders.com/wp-content/uploads/2018/01/Session-4.pdf); [5-Min ORB deck](https://members.bearbulltraders.com/wp-content/uploads/2023/04/Strategy-12-5-Min-ORB.pdf); [third-party summary](https://www.forex.in.rs/aziz-breakout-momentum).
2. 1-, 2- and 5-minute charts; "stocks in play".
3. Entries: (a) 9/20 EMA trade: stock in play with a strong move at the open; enter at or near the 20 EMA on the 2-minute chart. (b) ABCD / bull flag (third-party summary): A = strong impulse on high volume, B = tight flag above VWAP on decreasing volume, C = pullback into the 9/20 EMA zone or VWAP, D = break of the B pivot high on volume expansion. (c) 5-minute ORB: "buy trigger is any break up or down of the range of the first 5 minute bar". (d) Named but not specified in the results: VWAP false breakout, top/bottom reversal, red-to-green, moving-average trend.
4. Exit: (a) stop on a significant break below the 20 EMA; first target at the 9 EMA (as worded in the summary). (b) scale out in thirds.
5. Filters: stock selection (in play, near all-time highs).
6. Data: D0.
7. No statistics in the results.
8. Rating B. **Interp (mine)** for (b): A = a 1-min up-leg ≥ 1.5 × ATR(14) of 1-min bars making a new high of day; B/C = 3–10 bars holding above VWAP and above the leg's 50% retracement, each with volume below the leg's average; D = buy stop at the flag high; stop = flag low; target = height of leg A added to the flag low.

#### M24 — SMB Capital scalp playbook `[search-summary]`
1. Sources: [official Fashionably Late cheat sheet](https://www.smbtraining.com/blog/wp-content/uploads/2024/04/The-Fashionably-Late-Scalp-Cheat-Sheet.pdf); [uploaded SMB-style scalps sheet](https://www.scribd.com/document/826657184); [Back$ide cheat sheet](https://www.scribd.com/document/722754088/Back-Ide-Cheat-Sheet-1); [Bella Scalp PDF](https://bearbulltraders.com/wp-content/uploads/2023/07/The-Bella-Scalp.pdf); [SMB scalping blog](https://smbtraining.com/blog/?p=49598).
2. 1-minute charts; stocks in play.
3. Entries: **Fashionably Late** — "When an upsloping 9 EMA crosses a flat to downsloping VWAP, we enter the trade long. We enter the trade as soon as the cross occurs" (inverted for shorts); skip if the 9 EMA has been flat for more than 15 minutes after the turn. **Opening Drive** — break of the high of day on high volume in a stock with relative volume > 2. **Back$ide** — break of a 1-minute consolidation bar. **Hitchhiker**, **Second Chance** — named, rules thin in the results.
4. Exits: Fashionably Late — "a measured move is used to calculate our stop and our target" (formula not in the summary); Opening Drive — stop below the previous higher low; Back$ide — exit the entire position at VWAP; Hitchhiker — stop a few cents beyond the consolidation; SMB stop convention ".02 below the low, .02 above the high".
5. Filters: Fashionably Late windows 10:00–10:45 and 10:46–13:30 ET.
6. Data: D0 (RVOL needs D3).
7. Claim: Fashionably Late "60% win rate" (SMB's own figure).
8. Rating B. **Interp (mine, from my recollection of SMB's public video — NOT verified in this session)** for Fashionably Late: measured move = cross price − low of day; target = cross price + 1 × measured move; stop = cross price − ⅓ × measured move; "upsloping" = EMA9 higher than 3 bars ago; "flat to downsloping VWAP" = VWAP not higher than 5 bars ago.

#### M25 — "Noise area" intraday momentum (Zarattini, Aziz & Barbon, "Beat the Market") `[GitHub-read + search-summary]`
1. Sources: [SFI paper page](https://www.sfi.ch/de/publications/n-24-97-beat-the-market-an-effective-intraday-momentum-strategy-for-s-p500-etf-spy); frozen spec in [replication repo (6★)](https://github.com/giovannibrusco/zarattini-2024-momentum-spy); [out-of-sample replication (4★)](https://github.com/PazSheimy/spy-intraday-momentum-oos); [TradingView port](https://www.tradingview.com/script/gJeM3LZ5-Out-of-the-Noise-Intraday-Strategy-with-VWAP-YuL).
2. 1-minute data, decisions every 30 minutes; SPY (also ES).
3. Entry (exact, from the spec): for each minute t, sigma_t = mean over the last 14 trading days of |price at minute t ÷ that day's 09:30 open − 1|. Upper_t = max(today's open, yesterday's close) × (1 + sigma_t); Lower_t = min(open, prior close) × (1 − sigma_t). At HH:00 and HH:30 (10:00 … 15:30): price > Upper → long; price < Lower → short; flips allowed.
4. Exit: base variant — exit a long when price < Lower (opposite band). Final variant — exit a long when price falls below max(VWAP_t, Upper_t) (mirror for shorts); checks at the same 30-minute marks; forced flat at 16:00.
5. Filters/sizing: 2% daily volatility target, 4× leverage cap.
6. Data: D3 (14 sessions of 1-minute bars), D1.
7. Claim: 1,985% total, 19.6% annualised, Sharpe 1.33, 2007–early 2024. Push-back: in-sample result replicates (Sharpe 1.34) but out of sample (May 2024–Mar 2026) Sharpe falls to 0.39 and it underperforms buy-and-hold — [PazSheimy](https://github.com/PazSheimy/spy-intraday-momentum-oos); another replication finds Sharpe 1.11 over 2020–26 but "recent Sharpe ≈ 0" since 2025 on both SPY and ES, win rate 41%, payoff 1.69 — [giovannibrusco](https://github.com/giovannibrusco/zarattini-2024-momentum-spy).
8. Rating A.

#### M26 — NAS100 intraday trend following, "the strategy I couldn't break" (Algovibes YouTube video, Dec 2026; viewer PDF) `[GitHub-read]`
1. Source: [independent replication repo (6★)](https://github.com/Darthh/NasdaqBacktests).
2. Completed 5-minute candles; NAS100 CFD / Nasdaq futures.
3. Entry (exact): long when all five hold — close > EMA16; EMA16 > its value 3 bars earlier; close > highest high of the prior 8 bars; efficiency ratio ER20 > 0.40 (|close − close 20 bars ago| ÷ sum of the 20 absolute close-to-close changes); close > upper noise boundary (same 14-session construction as M25, anchored at max(09:30 open, prior 16:00 close)). Short = mirror. Market order after the signal candle closes, from 09:40 (inclusive) to 15:00 (exclusive) New York.
4. Exit: initial stop 2 × ATR14 (simple average of true range); trailing stop 3.5 × current ATR14 behind the best price since entry, updated on 5-minute closes, only tightens; otherwise exit at 15:55. No take-profit, no break-even. One position at a time; re-arm after a 5-minute close back inside the noise band or on a new date.
5. Filters: full NYSE sessions only.
6. Data: D3 (14 sessions), D1.
7. Claims and replication: +108.8R (2020–23), +45.5R (2024–25), +33.0R (2026) claimed; replication +78.4R, +59.3R, +37.1R. Caveats from the replication: "Without its best 45 trades, 2020–2025 loses 68.7R"; the 3,750-setting search behind the rules does not pass overfitting checks; the EMA16 filter is redundant; a plain stop plus 15:55 exit beat the ATR trail in 2020–25 (+217.1R vs +137.7R).
8. Rating A.

#### M27 — Raschke "Holy Grail" (ADX + 20-EMA pullback) `[search-summary]`
- Rule: 14-period ADX above 30 and rising; wait for price to retrace to the 20-period EMA; enter "when price turns back in the trend direction through the touch bar's extreme"; exits: trail below the 20 EMA or take profit at the recent swing high — [TradingView script](https://www.tradingview.com/script/1HQtlUIa/), [EBC explainer](https://www.ebc.com/forex/holy-grail-trading-setup). No 5-minute-specific guidance or stop rule was found; one script says it is usable from 15-minute to daily. Data D0. Rating A for entry, B for the stop (**Interp (mine)**: stop below the touch bar's low).

#### M28 — Generic indicator scalps from the freqtrade community strategy repo (crypto origin; 5,728★) `[GitHub-read]`
Source for all: [freqtrade/freqtrade-strategies](https://github.com/freqtrade/freqtrade-strategies). Long-only, written for crypto pairs; listed because they are the most-starred open "1m/5m scalp" rule sets and transfer directly to minute bars. Data D0. Rating A. No verified performance in the files.
- **Scalp (1m)**: enter when open < EMA5 of lows, ADX > 30, fast stochastic %K and %D both < 30 and %K crosses above %D; exit when open ≥ EMA5 of highs or %K/%D crosses above 70; take profit 1%, stop −4%. The file's own comment: needs "at least 60 parallel trades" to cover unavoidable losses.
- **BbandRsi**: enter when RSI(14) < 30 and close < lower Bollinger band (20, 2, typical price); exit when RSI > 70 (written for 1h).
- **ClucMay72018 (5m)**: enter when close < EMA(50) and close < 0.985 × lower Bollinger band (20, 2) and volume < 20 × the prior 30-bar mean; exit when close > middle band; ROI 1%, stop −5%.
- **MACDStrategy (5m)**: enter when MACD > signal and CCI ≤ −50; exit when MACD < signal and CCI ≥ 100.
- **Quickie (5m)**: enter when ADX > 30, TEMA(9) < Bollinger middle band and rising, and SMA200 > close; exit when ADX > 70 and TEMA above the middle band and falling.
- **Simple (5m)**: enter when MACD > 0 and > signal, upper Bollinger band (12, 2) rising and RSI(7) > 70; exit when RSI(7) > 80.
- **ADXMomentum** (written for 1h): enter when ADX(14) > 25, MOM(14) > 0, +DI(25) > 25 and > −DI(25); exit on the mirror.

#### M29 — useThinkScript community 1-minute scalps `[search-summary]`
- NQ 1-minute strategy: long only above a 10-period EMA and short only below it; entry one tick beyond the signal bar; target half an ATR against a 1-ATR risk; exit at target or by trailing stop — [useThinkScript](https://usethinkscript.com/threads/nq-1-minute-scalping-indicator-for-thinkorswim.11000/). Rating B (the signal bar is defined by the thread's indicator, not captured). **Interp (mine)**: signal bar = first bar closing back in the EMA10 direction after a counter-trend bar.
- Objective exit suggestion from the same forum: exit on a close below a 9-period EMA or a 50-period SMA on the 1-minute chart — [useThinkScript](https://usethinkscript.com/threads/advice-on-higher-time-frame.6855/).
- Premarket-high breakout with TSI/MACD/EMA alignment and a 5-EMA pullback entry is described under M16.

### Inferences
- For a one-day SOXL test, the entries that need no interpretation and no history are M04, M05 (base), M06, M10(a/b), M11–M15, M17 (needs only prior-day H/L), M18, M20, M28. M25/M26 need 14 prior sessions of 1-minute SOXL bars; if those are unavailable they cannot be tested faithfully.
- Several "different" community methods are the same rule with different triggers: M07/M08/M09 are all "trend established, buy the first return to a reference line (VWAP or the broken range edge)"; M17 and M21 are both "sweep a known level, close back inside, fade to the other side".
- Where independent replications exist (M04, M05, M06, M25, M26), profits are concentrated in a few large trend days and are highly sensitive to one or two cents of slippage, which matters for a single-day verdict: one day cannot confirm or refute rules whose expectancy comes from ~2–5% of trades.

### Gaps
- Reddit (r/Daytrading, r/scalping, r/algotrading, r/Trading, r/TQQQ, r/LETFs, r/SOXL, r/wallstreetbets) could not be searched or opened; only r/RealDayTrading surfaced via mirror pages. "Most upvoted" could therefore not be established for any method.
- Stocktwits, Discord write-ups and YouTube were not reachable.
- Not found with a source in this session (search budget exhausted before these were run): inside-bar-only intraday breakout rules outside TheStrat, TTM Squeeze on 5-minute charts (only a scanner repo with no rules: [hackingthemarkets/ttm-squeeze, 161★](https://github.com/hackingthemarkets/ttm-squeeze)), Heikin-Ashi intraday systems, Bollinger/RSI(2) scalps for equities, Al Brooks "High 2/Low 2", "trend-day vs range-day" classifiers other than the IB-width rule in M47.
- SMB "Rubber Band Scalp" official rules were not found (only an unrelated third-party NQ script); SMB "Spencer Scalp" and "Second Chance Scalp" entry rules were not found.
- Jared Wesley's and Ross Cameron's own written rules were not found; M19 and M22 rely on third-party descriptions.

---

## Key Question 2 — Leveraged-ETF-specific tactics (SOXL/SOXS, TQQQ/SQQQ)

### Takeaway
Explicit, coded intraday rule sets for 3x ETFs are rare: this session found one SOXL noise-band momentum repo, two SOXL 1-minute bots (VWAP+RSI mean reversion; 10-minute ORB with volume and RSI filters), a TQQQ opening-direction rule with long-run statistics, and Supertrend variants; everything else (flip between bull and bear fund, take the signal from QQQ/NQ/SOXX, fixed-cent or fixed-percent brackets, late-day rebalancing momentum) exists as forum anecdote or hypothesis without a published test on SOXL.

### Cited Findings

#### M30 — SOXL intraday momentum: noise band + VWAP confirmation, 20-minute decision cadence `[GitHub-read]`
1. Source: [Maxlovinger/soxl-momentum-strategy](https://github.com/Maxlovinger/soxl-momentum-strategy) and its [strategy deep dive](https://github.com/Maxlovinger/soxl-momentum-strategy/blob/HEAD/docs/strategy_deep_dive.md). 0★.
2. 1-minute bars; SOXL (also ranked FNGU, TQQQ, SQQQ, TNA).
3. Entry (exact): for each bar compute the absolute move from the session open; expected noise for that minute-of-day = rolling mean over prior sessions with `lookback = 1` (i.e. yesterday's value at the same minute); upper_band = max(session open, previous close) × (1 + 0.5 × sigma); lower_band = min(open, previous close) × (1 − 0.5 × sigma). Evaluate only every 20 minutes. Long on the next bar's open when price is above the upper band and Close ≥ session VWAP; short when below the lower band and Close ≤ VWAP.
4. Exit: when the exposure flips, otherwise hold to the session close. Optional ATR stop/target helpers exist but "are not what produced the champion result".
5. Filters: none; costs modelled at 0.1% commission per side + 0.05% slippage per fill.
6. Data: D3 (1 prior session of 1-minute bars), D1.
7. Claim and caveats (author's own): +42.59% on a short archived 1-minute window with only 7 trades (clean-room re-run: +38.19%, 9 trades); a daily-bar adaptation lost 98% over 10 years; the edge "does not naturally carry over to 5m, 15m, 1h"; "Yahoo intraday data is convenient, not institutional-grade"; "None of this repo counts as live trading validation." In the archived window SOXL (42.59%) beat FNGU (31.44%), TQQQ (23.39%), SQQQ (22.38%) and TNA (20.44%) — [development history](https://github.com/Maxlovinger/soxl-momentum-strategy/blob/HEAD/docs/development_history.md).
8. Rating A.

#### M31 — TQQQ opening-range direction from the first five 1-minute bars `[search-summary]`
1. Source: [Concretum Research Substack, "Opening Range Breakout on TQQQ: The Last 2 Years"](https://concretumgroup.substack.com/p/opening-range-breakout-on-tqqq-the).
2. 1-minute bars; TQQQ.
3. Entry: "Compare the close of the 5th one-minute bar with the open of the 1st bar. If it is higher, go long; if it is lower, go short; if it is equal, skip the day"; enter at the open of the 6th bar.
4. Exit: variant H/L — stop at the opening range low (long) / high (short), take profit at 10× the risk; variant ATR — stop at 5% of the previous day's 14-day ATR (about 15 cents on TQQQ), no target, hold to stop or close. Nothing overnight.
5. Filters: none.
6. Data: D0 (D4 for the ATR variant).
7. Claim: over the last two years the 5-minute ORB "doubled while TQQQ gained 20%, with half the drawdown". Statistics: about 1 trade in 10 wins with the ATR stop (average winner ≈ 11× average loser) and about 1 in 4 with the H/L stop; full-period drawdowns −61% to −68% (ATR) versus about −40% (H/L), Dec 2016–Nov 2026. Data caveat: results differ by vendor (one feed ends 1.11× to 1.38× higher), mostly from a handful of days; the author warns 1-minute data often contains errors that matter with a 15-cent stop.
8. Rating A.

#### M32 — Take the signal from the underlying / index, execute in the 3x ETF `[GitHub-read + search-summary]`
- NQ-futures confirmation of the first QQQ candle (M05c): require the 09:25 NQ bar to agree; the control using QQQ's own 09:25 bar was not significant, so "the cross-asset signal carries information beyond QQQ's own pre-open move" — [replication repo](https://github.com/giovannibrusco/zarattini-2023-orb-qqq). Rating A, data D5.
- SPY-trend switch between a long fund and an inverse fund (5-minute bars): if SPY fast EMA > slow EMA and QQQ RSI > 60 and QQQ price > slow EMA → buy QQQ; if SPY is bearish and SQQQ RSI < 40 and SQQQ price > slow EMA → buy SQQQ; exits: hard stop 1% below entry, profit target 2% (after a 5-minute minimum hold), flat at 15:50; 5-minute cooldown; stop for the day after −$100 on $2,000 — [QQQ_SQQQ_BOT README](https://github.com/sudhakaralandur/QQQ_SQQQ_BOT). EMA and RSI lengths are not in the README. Rating B (**Interp (mine)**: EMA 9/21, RSI 14). Data D5. Paper-trading bot, no results published.
- Signals generated on NQ futures and routed to TQQQ (long) / SQQQ (short): the article warns the ETFs "are not perfect proxies for NQ futures" (basis, contract months, daily rebalancing, trading hours) and that "stop loss placement requires consideration"; suggested sizing: cut position size so risk stays at the usual 1% — [TradersPost](https://blog.traderspost.io/article/trading-leveraged-etfs-with-futures-signals). No entry rule of its own (execution advice). 
- SOXL beginner guide: watch premarket lows and confirm longs with green 5-minute candles in QQQ and SOXX — [Medium](https://medium.com/@gopi_muni/mastering-soxl-a-beginners-guide-to-leveraged-etf-trading-in-the-semiconductor-industry-ad3e38c25e03). Rating B. **Interp (mine)**: long SOXL on a 5-min close above its premarket low + first higher low, only if the same 5-min bar is green in both QQQ and SOXX.
- Elite Trader view: "daytrading TQQQ is daytrading the NASDAQ 100 Index, and the only sensible and cost effective way to do it is NQ futures" — reported in the search summary of Elite Trader threads such as [QQQ vs TQQQ, any intraday lag?](https://www.elitetrader.com/et/threads/qqq-vs-tqqq-any-intraday-lag.387181/) (exact thread not pinned).

#### M33 — Flip between the bull and the bear fund with buy-stops on both (Elite Trader "pair daytrading") `[search-summary]`
1. Sources: [Pair daytrading ETFs — my favorite way to trade](https://www.elitetrader.com/et/threads/pair-daytrading-etfs-my-favorite-way-to-trade.367066/); [ETF arbitrage day vs swing trades, eg TQQQ vs SQQQ](https://www.elitetrader.com/et/threads/etf-arbitrage-day-vs-swing-trades-eg-tqqq-vs-sqqq.335397/).
2. Intraday; SOXL, TQQQ/SQQQ, UVXY.
3. Entry: original poster — "long-bias SOXL when the market goes up, trail a super tight .1 stop when it looks like it's going to go back down, then long UVXY SQQQ when the market goes down". Second poster — after the opening move on a strongly trending day, place buy-stop orders ".5 or so above market for each" (bull and bear fund) and scale into whichever triggers first. Third — "focus on the strongest trending pair of the morning; eg 2day highs".
4. Exit: tight trailing stop ($0.10 in the first quote); no target.
5. Filters: strongly trending day.
6. Data: D5 (the inverse fund's bars).
7. Push-back in the thread: a tester found "some alpha but less than trading these ETFs individually"; the pair just turns into directional QQQ exposure with unknown weights and extra costs; it works on strong days but not choppy ones; trailing stops "get shaken out on chop".
8. Rating B. **Interp (mine)**: at 10:00 place a buy stop on SOXL at price + $0.50 and on SOXS at its price + (equivalent % move); the first fill cancels the other; trail by $0.10 (or the percent equivalent); if stopped, re-arm both.

#### M34 — SOXL 1-minute VWAP + RSI mean reversion ("Hermes" bot, parameters evolved by a genetic search) `[GitHub-read]`
1. Source: [hermes-trading STRATEGIES.md](https://github.com/koopatroopa787/hermes-trading/blob/HEAD/STRATEGIES.md). 3★. Symbols include SOXL, LABU, FNGU, TECL.
2. 1-minute bars, long only.
3. Entry (all true): price < VWAP × (1 − 0.0001); RSI(24) < 23; volume > average volume × 0.5289; at least 26 warm-up bars.
4. Exit (any): price > VWAP × (1 + 0.0100); RSI(24) > 82; price < entry × (1 − 0.0382); all positions closed 15:50 ET; day stopped at −5% of equity.
5. Filters: volume.
6. Data: D0.
7. Claim: win rate "~65% (many small wins)", hold 5–15 minutes — paper account, self-reported; parameters are the output of daily evolutionary re-optimisation (overfitting risk; note the 3.82% stop against a ~1% target).
8. Rating A.

#### M35 — SOXL 1-minute ORB momentum with volume and RSI filter ("WQ Brain" bot) `[GitHub-read]`
1. Source: [hermes-trading STRATEGIES.md](https://github.com/koopatroopa787/hermes-trading/blob/HEAD/STRATEGIES.md). Symbols include SOXL, AMD, FNGU, TECL.
2. 1-minute bars.
3. Entry long: bar close > highest high of the first 10 minutes × (1 + 0.002); breakout-bar volume > average volume × 1.5; RSI(14) > 55; enter at the bar close. Short: close < lowest low of the first 10 minutes × (1 − 0.002); volume filter; RSI(14) < 45.
4. Exit: stop 2.5% from entry; target 4.0%; maximum hold 20 bars; after 50% of the target is reached, exit if price falls 1.5% from the peak.
5. Filters: volume, RSI.
6. Data: D0.
7. Claim: win rate "~58% (fewer, larger wins)", hold 10–30 minutes — paper account, self-reported, evolved parameters; "choppy ranges (fake breakouts)" named as the worst regime.
8. Rating A.

#### M36 — SOXL Supertrend family `[search-summary + GitHub-read]`
- "SOXL Trend Surge v4.2" (TradingView, 45-minute bars): long when price is above the 200 EMA with a 0.5% buffer and Supertrend (factor 3.0, ATR period 10) is bullish; tiered exits at 1.5 × ATR (tier 1) and 3.0 × ATR (33% more); break-even stop buffer 0.3; close everything if VIX spikes above 35; 80-bar cooldown after a loss — [TradingView](https://pl.tradingview.com/scripts/vix/). "v3.0.2": 200 EMA, Supertrend, rising ATR and volume above its 20-bar average as entry filters, trade window 7am–12pm PST, 50% off at 2 × ATR with a 1.5 × ATR trail on the rest — [TradingView](https://in.tradingview.com/script/9O8nW0Mu-SOXL-Trend-Surge-v3-0-2-Profit-Only-Runner). The v4.2 page itself warns drawdowns are larger and faster than they look in the backtest. Rating A; data D0 (+VIX). These are swing-ish (45-minute) rather than scalps.
- UC Berkeley capstone, SOXL 5-minute: Supertrend period 11, multiplier 3.2; enter on a cross above/below the line with machine-learning confirmation; exits on Supertrend reversal or a 6% stop; claims 25–35% annual return and Sharpe 2.4 while the reported model accuracy is 51.9–55.1% — [GitHub](https://github.com/cfphpflex/UC-Berkely-Capstone-Trade-ETF-SOXL). 2★. Rating A without the ML gate (the ML models are not reproducible from the README).

#### M37 — Fixed-increment bracket scalps on 3x ETFs `[search-summary + GitHub-read]`
- A TQQQ scalper on useThinkScript works "primarily around the 5 minute time frame" and is "only looking for a $.50 to $1.00 increase in price before I get out"; the same thread shares 5-minute/30-minute opening-range code and a poster says the 1–2 minute timeframe "seems to hurt me as well due to too much noise" — [useThinkScript](https://usethinkscript.com/threads/strategy-question-for-experienced-veteran-day-traders.3208/). Rating B (no entry rule).
- Another forum trader uses a stop of about 15 cents and a target of 30–50 cents on at least 100 shares, exiting on stop, target or indicator flip — [useThinkScript](https://usethinkscript.com/threads/renko-matrix-chart-setups-strategies-for-thinkorswim.13164/). Rating B.
- Percent brackets actually found in code: 1% stop / 2% target (M32 bot), 2.5% stop / 4% target (M35), ~1% target / 3.82% stop (M34), 1% take-profit / 4% stop (M28 Scalp). No community source in this session gave the "1% stop / 2% target" rule specifically for SOXL.
- Individual TradingView posts use stops of about 5% on TQQQ (swing trades, anecdotal) — [TradingView idea](https://in.tradingview.com/chart/TQQQ/c7nD2xA8-TQQQ-Price-Targets-Stop-Loss).

#### M38 — Late-day momentum: first-half-hour sign → last half hour, and leveraged-ETF rebalancing flow `[search-summary]`
1. Sources: Gao, Han, Li & Zhou, "Market intraday momentum" ([RePEc](https://econpapers.repec.org/RePEc:eee:jfinec:v:129:y:2018:i:2:p:394-414); [Alpha Architect summary](https://alphaarchitect.com/2014/08/attention-prop-traders-the-first-half-hour-of-trading-predicts-the-last-half-hour/)); rebalancing literature ([Fed FEDS 2013-48](https://www.federalreserve.gov/pubs/feds/2013/201348/201348pap.pdf), [Barbon et al., SSRN 3925725](https://papers.ssrn.com/abstract=3925725), [Shum et al.](https://ideas.repec.org/a/eee/finmar/v41y2018icp36-56.html), [AIMS review](https://www.aimspress.com/article/id/676a38d5ba35de0ad141c3c3)); an Elite Trader member running a "Gao Intraday Momentum Futures Bot" ([Elite Trader](https://www.elitetrader.com/et/threads/looking-for-automated-day-trading-system-feedback-orb-equities-bot-gao-intraday-momentum-futures-bot.390039/)).
2. 30-minute blocks; SPY and ten other liquid ETFs.
3. Entry: at 15:30 go long (short) for the last half hour if the return from the previous close to 10:00 was positive (negative).
4. Exit: 16:00 close.
5. Filters: effect stronger on high-volatility, high-volume and macro-news days.
6. Data: D1 (previous close).
7. Claim: 6.67% per year for the sign rule (paper abstract; a blog summary of an earlier sample says 6.34%), predictive R² 1.6%. Rebalancing angle: leveraged funds must reset exposure at the close in the direction of the day's move; Credit Suisse data cited by the press put leveraged-ETF rebalancing at over 2% of large-cap volume in the last 30 minutes ([Benzinga](https://benzinga.com/article/5889218)); Barbon et al. find end-of-day momentum and mean reversion, while Shum et al. find the effect "economically insignificant" after controls. No backtest of a "15:30 rule" on TQQQ/SOXL was found; front-running the rebalance is described only as a hypothesis.
8. Rating A. **Interp (mine)** for SOXL: at 15:30, if SOXL's return since the prior close is beyond ±X% (e.g. ±3%, i.e. the underlying index beyond ±1%), enter in the same direction and exit at 15:59; also test the plain Gao sign rule using SOXL's own previous-close-to-10:00 return.

#### M39 — "SOXL Breakout — Intraday Breakout Levels & Position Sizing" (TradingView indicator) `[search-summary]`
- Described as "a day-trading overlay indicator designed for leveraged ETFs (SOXL, TQQQ, etc.) on the 5-minute timeframe"; "every trading day at 09:25 EST, the indicator captures the open of that candle and draws three levels", starting with an OPEN level — [TradingView](https://tr.tradingview.com/script/a0OFHNAL-SOXL-Breakout). The other two levels and any entry/stop/target logic were NOT visible. Rating C until the script text is read. Data D2 (09:25 premarket bar).

#### M40 — SOXL discretionary level ideas on TradingView `[search-summary]`
- User ideas build SOXL plans around premarket highs and lows, the prior-day close and VWAP ("if it rolls over under VWAP after the open, the plan is a short with a defined target and stop") — [TradingView SOXL ideas](https://www.tradingview.com/symbols/AMEX-SOXL/ideas/). One 15-minute-chart idea uses an anchored VWAP with targets at the anchored VWAP and one standard deviation below it, about one third of the position at each — [TradingView idea](https://th.tradingview.com/chart/SOXL/pIet0h9V-Vol-so-high-day-trading-plausible). Rating B; data D1, D2. **Interp (mine)**: short when, after 09:35, a 5-min bar closes below session VWAP having been above it, stop above that bar's high or the premarket high (whichever is nearer), target the prior close.

**Related observations (not stand-alone methods)**
- Elite Trader: on an up day "the first 90 minutes will have the low of the day … and a retrace in the last 30 minutes somewhere" — search summary of Elite Trader TQQQ/SQQQ threads, e.g. [this thread](https://www.elitetrader.com/et/threads/etf-arbitrage-day-vs-swing-trades-eg-tqqq-vs-sqqq.335397/) (exact thread not pinned).
- Elite Trader: TQQQ and QQQ "have plenty of liquidity"; the thread on intraday lag contains mostly an AI-generated answer, not measurements — [Elite Trader](https://www.elitetrader.com/et/threads/qqq-vs-tqqq-any-intraday-lag.387181/).
- Alternating TQQQ with SQQQ "can capture leveraged moves in both directions" but with elevated risk — [Seeking Alpha](https://seekingalpha.com/article/4787742-tqqq-read-this-first-before-leveraging-the-nasdaq-100-for-3x-potential-returns).
- Out-of-scope (daily, not minute-chart) leveraged-ETF systems seen while searching: TASC "One Percent a Week" on TQQQ with a 1.5% stop and 7% take-profit ([TradingView](https://in.tradingview.com/script/CSGmHoik-TASC-2026-06-One-Percent-A-Week-Adaptive/)); a QQQ 200-day-SMA regime bot that queues TQQQ/SGOV switches at 15:55 ([GitHub](https://github.com/venkatp0566-code/TQQQ-Bot)); a Korean-language SOXL signal bot that re-implements two daily limit-on-close ladder spreadsheets ("종사종팔 V4", "4989 매매법") — buy/sell decisions on daily closes only, no intraday prices ([GitHub](https://github.com/ksnam-bot/soxl-trading-bot)).

### Inferences
- The only SOXL-specific intraday rule sets with numbers (M30, M34, M35) come from tiny samples or self-optimising paper bots; none is evidence of an edge, but all three are directly codable on the 17 December 1-minute chart.
- The stated reason for preferring 3x ETFs for momentum rules is cost coverage: the M30 author writes that the rule works best when "the ETF has enough realized intraday range to clear costs" and that "this is why the idea looked better on `SOXL`, `FNGU`, and `TQQQ` than on `SPY`" ([deep dive](https://github.com/Maxlovinger/soxl-momentum-strategy/blob/HEAD/docs/strategy_deep_dive.md)). The same leverage makes tight fixed-cent stops (M31 ATR variant, M33 $0.10 trail) lose most of the time by design (about 1 win in 10 for the 5%-ATR stop).
- "Use the underlying for the signal" has one piece of quantified support (the NQ 09:25 filter), and it is regime-concentrated (2022).

### Gaps
- No Reddit thread from r/SOXL, r/TQQQ or r/LETFs could be read, so the most common retail SOXL/SOXS intraday habits (first 30–60 minutes only, premarket range, "buy the first pullback to VWAP on gap-up days", "fade the opening spike", overnight-versus-intraday rules) have no direct community source here. They are covered only by the generic entries M06, M07, M09, M16, M18, M45.
- No source was found for SOXX/SMH/NVDA-led entries on SOXL beyond the Medium beginner guide.
- The TradersPost article's own stop rules and the "SOXL Breakout" script's level logic were not visible.
- No published backtest of a 15:30 rebalancing trade on SOXL or TQQQ was found.
- A Blind thread titled "Those who trade leveraged ETFs (especially SQQQ or TQQQ), what signals do you look for?" exists but its content was not visible — [Blind](https://www.teamblind.com/post/leveraged-etf-trading-qadmhycy).

---

## Key Question 3 — Classic forum systems with explicit rules (Elite Trader, NexusFi/futures.io, Trade2Win, Forex Factory)

### Takeaway
The forums supply older, fully specified opening-range systems (Crabel's stretch, Fisher's ACD, the Elite Trader 15-minute scalp, the Trade2Win range-midpoint fade), gap-fade rule sets with size cut-offs, and Initial Balance rules; most were written for index futures or forex and their posters themselves report regime decay or filter fragility.

### Cited Findings

#### M41 — Crabel opening-range breakout with "stretch" `[search-summary]`
1. Sources: [MyPivots dictionary](https://www.mypivots.com/dictionary/definition/206/stretch); [MyPivots forum](https://www.mypivots.com/board/topic/2021/1/the-stretch-orb-and-orbp); [PumpC ORB Stretch script](https://www.tradingview.com/script/hzvhXCy9-PumpC-Opening-Range-Breakout-ORB-Stretch-Range); [Elite Trader Crabel thread](https://www.elitetrader.com/et/threads/opening-range-breakout-crabel-method.72968/page-4); [Oxford Strat narrow-range page](https://oxfordstrat.com/trading-strategies/narrow-range/).
2. Daily set-up, intraday stop entries; futures originally.
3. Entry: stretch = 10-day simple average of min(|open − high|, |open − low|); buy stop at open + stretch, sell stop at open − stretch (one script uses a multiplier of 2).
4. Exit: not in the results (classically the opposite trigger / end of day — not sourced here).
5. Filters: NR7 (range narrower than each of the previous six days), NR4, inside day, IDnr4 (inside day that is also the narrowest of four).
6. Data: D4 (10–11 daily bars).
7. No statistics in the results; "there is no single canonical formula for these patterns".
8. Rating A for entry; exit **Interp (mine)**: stop at the open (or the opposite trigger), flat at the close.

#### M42 — Mark Fisher ACD `[search-summary]`
1. Sources: [NexusFi ACD article](https://nexusfi.com/a/strategies/acd-trading-method); [LuxAlgo concept page](https://www.luxalgo.com/library/concept/acd-method.md).
2. Intraday; developed on energy futures; stock parameters must be calibrated by the user.
3. Entry: opening range = high/low of a fixed window after the open; A_up = OR high + A, A_down = OR low − A; an A is valid only if price stays beyond it for about half the opening-range period (Fisher's crude-oil criterion: 23 minutes); C_up/C_down sit farther out: if an A fails and price drives through the other side of the range by the C value, reverse.
4. Exit: not specified in the results.
5. Filters: daily pivot range = band between (H+L+C)/3 and (H+L)/2 of the prior session.
6. Data: D1, D4.
7. "The method struggles on rotational days."
8. Rating B. **Interp (mine)**: OR = 09:30–09:45; A = 10% of the 10-day average daily range (one of the sizing conventions cited); A_up confirmed when seven consecutive 1-min closes stay above it; stop = OR midpoint; C = 15% of ADR beyond the opposite side; flat at the close.

#### M43 — Elite Trader "15 minute open range scalp" `[search-summary]`
1. Source: [Elite Trader thread](https://www.elitetrader.com/et/threads/15-minute-open-range-scalp.100015/) (c. 2007–2008; ES futures).
2. First 15 minutes define the range.
3. Entry: buy stop 2 ticks above the 15-minute high and sell stop 2 ticks below the low (another poster: 1 tick).
4. Exit: take 1 point of profit immediately; exit on a 1-point loss or if the trade is still open after one minute.
5. Filters: none; "15 minutes is not an exact thing"; "the open is quite jumpy".
6. Data: D0.
7. No statistics.
8. Rating A on futures; for SOXL **Interp (mine)**: 1 ES point was roughly 0.07% of the index at the 2007–08 level of about 1,400 (my arithmetic, not from the thread); a 3x ETF moves about three times as far, so use about 0.2% of price for both target and stop and $0.01 for the tick offset. Because the time stop is one minute, 1-minute bars cannot resolve the outcome order reliably — flag results as approximate.

#### M44 — Trade2Win "100% Mech Stock Day Trade System" `[search-summary]`
1. Source: [Trade2Win thread](https://www.trade2win.com/threads/100-mech-stock-day-trade-system.37808/) (c. 2008).
2. Stocks ("15 high vol stocks"); limit-order execution.
3. Rules as posted: "a) take the midpoint of the opening 5 minute range as the central pivot point b) look for a failed long break out c) if the long breakout fails, place a buy limit order in below the central pivot point by about double that amount (exact amount is determined by previous 9 day trading ranges) d) exit after 1400hrs by trailing the highest high of the last 15 minutes (limit orders)".
4. Exit: as (d).
5. Filters: size of the failed breakout.
6. Data: D4 (9 daily ranges).
7. Claim: "Returns 3.32PF out of sample (400 trades)" — self-reported; the author admits that tightening the failed-breakout filter removes good trades as well as bad ones. Related forum advice: mechanical intraday back-tests are only valid if entry is by limit order and cannot fill on the signal bar.
8. Rating B. **Interp (mine)**: pivot = (OR5 high + OR5 low)/2; failed long breakout = a 1-min high above OR5 high by x followed by a close back below OR5 high; buy limit at pivot − 2x; after 14:00 exit on a touch of the highest high of the last 15 minutes; stop not given in the source.

#### M45 — Opening gap fade to the prior close `[search-summary]`
1. Sources: [Forex Factory "Fade The Gap"](https://www.forexfactory.com/thread/1291862-fade-the-gap-a-strategic-approach-to-trading); [second Forex Factory thread](https://www.forexfactory.com/thread/1314404-fade-the-gap-a-traders-edge-in-es); gap statistics from [thetrading.tools](https://www.thetrading.tools/gap-analysis) and [TradeScope](https://tradescope-six.vercel.app/research/gap-fill-rate); [TradingView gap-fade script](https://www.tradingview.com/script/J1U1NNgx-SP500-Session-Gap-Fade-Strategy/).
2. Entry at the cash open; ES/MES futures.
3. Entry: at 09:30 (within the first 30 seconds) take a position against the gap direction.
4. Exit: gaps under 0.50% — exit when the gap is completely filled, stop = the gap size in the opposite direction; larger gaps — exit at 50% of the gap, stop at 50%. Script convention: target 0.7–1.0 × gap, stop 1.0 × gap, forced flat time.
5. Filters: skip gaps under 1 point (4 ticks) or over 0.75%; scale size down as the gap widens (full size under 0.10%, quarter size at 0.50–0.75%); the second thread trades only gaps ≤ 0.50% and full-gap targets only ≤ 0.30%.
6. Data: D1.
7. Statistics (vendor pages, unverified): SPY gaps of 0.10–0.25% filled the same session 77.0% of the time, 0.25–0.50% 61.8%, 0.50–1% 41.7%, 1–2% 35.0% (QQQ 31.7%), ≥2% 36.8% (QQQ 22.3%); gaps under ¼ ATR filled about four times in five, gaps of a full ATR or more about one in five (SPY) / one in six (QQQ); another source: 30% at 0.5–1.0 ATR and 12% at ≥1.0 ATR.
8. Rating A. For a 3x ETF the percentage cut-offs must be scaled by 3 (**Interp (mine)**: skip SOXL gaps above ~2.25%).

#### M46 — Forex Factory "5Min Intraday System" `[search-summary]`
- Rule: enter when the angle of the 50 SMA is greater than 20 degrees and price retraces into the zone between the 21 EMA and the 10 EMA; stop 6 pips plus spread; take profit 8–10 pips; three deals maximum per day; later versions add a "no-trade zone" and a "war zone" between the 10 and 21 MAs — [Forex Factory](https://www.forexfactory.com/thread/11854-5min-intraday-system). Forex (EUR/USD, GBP/USD), 5-minute. Rating B (angle depends on chart scaling). **Interp (mine)**: "angle > 20°" → SMA50 rising by more than 0.1 × ATR(14) per bar over 5 bars; stop 0.6 × ATR(14), target 0.9 × ATR(14). Data D0.

#### M47 — Initial Balance (first hour) family `[search-summary + GitHub-read]`
- **IB breakout with pullback** (TradingView script): IB = 09:30–10:30 on 5-minute bars; long only if the IB high broke first (IB low not violated), short only if the IB low broke first; entry on a pullback to a set retracement level; take-profit 0.5 × IB beyond the IB boundary; stop 60% of IB size inside the range; entry cutoff 15:00; time stop 15:30; skip days when IB size is below 0.3% or above 1.5% of price — [TradingView](https://www.tradingview.com/script/MyjxUMGt-Initial-Balance-Breakout-Strategy/). Rating A (retracement level default not captured; **Interp (mine)**: enter at the broken IB edge). Data D0.
- **IB-low break and reclaim → VWAP** (NQ research repo, 1★): IB 09:30–10:30; price breaks below the IB low and then reclaims it → long at the reclaim; target VWAP; stop 20 NQ points; conservative model: one position at a time, stop to break-even after +20 points. Research periods were hand-picked where daily ADX < 25. Result: 131 trades, 27.5% winners, profit factor 1.14, +196.5 points with −380 points max drawdown; the mirror short (IB high → VWAP) was negative for every stop tested — [GitHub](https://github.com/Charlie-Davis1110/NQ-initial-balance-VWAP-mean-reversion-research). Rating A. Data D0 (+D4 for the ADX regime).
- **IB extension fade** (Prat617 #1, 5-minute): classify the day by IB width versus its 20-day average (narrow < 0.70×, wide > 1.30×; skip narrow days); when price has extended 0.5–1.0 × IB range beyond the IB and then crosses back through the IB boundary, fade it with volume ≥ 1.2 × average; target the IB midpoint; stop 0.5 × IB range; flat 15:45 — [GitHub](https://github.com/Prat617/strategic). Claimed 85–90% winners (unverified). Rating A. Data D3 (20 sessions for the width filter).
- Session-time guidance from the same repo: wait 09:30–10:00; ORB pullback 10:00–10:30; IB fades 10:30–11:30; VWAP bounces 10:30–12:30 and 14:00–15:45; nothing after 15:45; no mean-reversion trades when ATR is above its 80th percentile — [strategy comparison](https://github.com/Prat617/strategic/blob/HEAD/docs/STRATEGY_COMPARISON.md).

#### M48 — Kenny Glick dual-VWAP gap reversal (relayed on Elite Trader) `[search-summary]`
- Described second-hand as "a very specific gap reversion trade that breaks the 1 minute VWAP and a prior day anchored VWAP": chart the standard intraday VWAP and a multi-day VWAP "normally anchored to the pre-market open of yesterday"; the best trades are said to be earnings-gap fades in the morning; no overnight holds — [Elite Trader](https://www.elitetrader.com/et/threads/kenny-glicks-holy-grail-vwap-strategy-that-never-loses.378180/page-4). No entry/stop/exit numbers; a commenter doubts VWAP systems have durable edge. Rating B. Data D2 + D3 (yesterday's bars incl. premarket). **Interp (mine)**: on a gap-up day, short the first 1-min close that is below both the session VWAP and the AVWAP anchored at yesterday's 04:00 bar; stop above the high of day; target the prior close.

#### M49 — Quantified Strategies' seven intraday set-ups `[search-summary]`
- The article lists: SPY previous-day last-hour reversal (exit 11:30 ET); NQ opening-gap rebound with a 60-minute exit (157 trades, 64% winners, profit factor above 2 before costs, Sep 2016–Sep 2026, five-minute bars); opening-range breakout with unusual volume (Concretum); SPY noise-band trend following (M25); QQQ VWAP rebound after a weak previous session (298 trades, Mar 1999–Oct 2026; 5-minute bars, a daily RSI filter and a VWAP-based exit); SPY afternoon momentum into the close (342 trades over 28+ years); ES opening-gap fade after a down session (68 trades, profit factor 4.13, 88.2% winners) — [Substack](https://quantifiedstrategies.substack.com/p/day-trading-strategies), [site](https://www.quantifiedstrategies.com/seven-day-trading-strategies/). Full rules are behind a paywall for five of the seven. Rating B. Data D1, D4.

#### M50 — NYSE TICK extreme fade `[search-summary]`
- One trader generally looks to fade extreme TICK counts of +1000 or −1000, which he says are usually good for "four-eight ticks at the least" on ES; other scripts use ±1200, ±800 or ±600; readings within |400| indicate chop — [TradingView post](https://www.tradingview.com/chart/TICK/ERGtx4gx-EMBRACE-THE-TICK-SCALPING-EXHAUSTION-IN-ES/), [TICK alerts script](https://www.tradingview.com/script/Xi39mkGT-TICK-Extreme-Levels-Alerts/). No stops, no sample size. Needs the $TICK series (D5): **cannot be tested with SOXL bars alone** — Rating C for this project unless TICK data is added.

#### M51 — Overnight high/low fade in the first hour `[GitHub-read]`
- "Fades the overnight high and low during the first hour of RTH (9:30–10:30 ET). First-touch-only entries with 1:1 risk-reward. Large-stop partial logic: positions with ≥18pt risk take 50% off at +14pts with a runner to 1.5R" (MES 1-minute bars) — [spagnola-analytics/intraday-strategies](https://github.com/spagnola-analytics/intraday-strategies). Stop distance not in the README. Rating A/B. Data D2. The same repo also codes: EMA-20 pullback with MACD-histogram confirmation, stop at the setup swing, target 1R; fair-value-gap fade between the overnight session and the RTH open; order-block bounce after a market-structure break; VIX-regime ORB; multi-instrument (SPY/QQQ/IWM) simultaneous ORB; prior-day-return bias ORB — no results in the README.

#### M52 — Raschke "Anti" `[search-summary]`
- Described as the first pullback of the 3-10 oscillator after a trend change confirmed by the signal line crossing zero, exiting when the fast line crosses back through the signal line — [MQL5 article](https://www.mql5.com/en/articles/24280). Oscillator construction not given in the results. Rating B (thin). Data D0.

### Inferences
- The forum systems that are precise (M41, M43, M45) are precise about entry and vague about exits, or were tuned to a futures tick size; porting them to SOXL requires scaling points to percent of price, which is an interpretation that should be reported with the test.
- Initial-Balance and gap rules are explicitly regime-conditional in their sources (skip narrow-IB days, skip large gaps, low-ADX periods only), so a single test day will mostly reveal whether the day qualified, not whether the rule works.

### Gaps
- Not searched (budget exhausted) or not found: Market Profile value-area "80% rule", point-of-control reversion rules, "10 o'clock bulls" / 10:00 reversal rule, first-hour breakout threads with ATR filter on Elite Trader, tape-reading rule sets (which would be Rating C in any case).
- futures.io/NexusFi member threads were not visible; only NexusFi Academy articles surfaced.
- Elite Trader threads "Simple System for Beginners", "Follow or fade the VWAP?" and "Initial Balance" appeared in result lists but their contents were not summarised.

---

## Key Question 4 — Level-based methods (pivots, prior-day and premarket levels, VWAP bands, anchored VWAP)

### Takeaway
Every level method in the community reduces to two plays on the same line — fade the first rejection, or trade the break after "acceptance" (a close beyond) — and the sources repeatedly say which play applies depends on the day type; only Camarilla pivots came with a complete formula and rule pair in this session.

### Cited Findings

#### M53 — Camarilla pivots: H3/L3 fade, H4/L4 breakout `[search-summary]`
1. Sources: [Barchart](https://www.barchart.com/education/technical-indicators/camarilla_pivots); [TradingView idea](https://www.tradingview.com/chart/NQ1!/LqM3QTGI-The-power-and-simplicity-of-Camarilla-Pivots/); [Camarilla + 20 EMA script](https://in.tradingview.com/script/0Y4mi2k0-Camarilla-Pivots-20-EMA-Strategy); [NexusFi Academy](https://nexusfi.com/a/indicators/camarilla-pivot-points).
2. Intraday; futures, FX, stocks.
3. Levels from the prior session's high H, low L, close C: H4 = C + 0.55 × (H − L); H3 = C + 0.275 × (H − L); H2 = C + 0.183 × (H − L); H1 = C + 0.0916 × (H − L); L-levels mirror below C. Entry: fade — short at H3, buy at L3; breakout — long when price breaks and closes above H4 and is above the 20 EMA, short when it closes below L4 and is below the 20 EMA.
4. Exit: fade — stop just beyond H4 / L4, targets the next levels inside the range (toward L3 / H3); breakout — stop at H3 (long) / L3 (short), target H5/L5 (H6/L6 in some scripts; formulas for those were not in the results).
5. Filters: a wick rejecting the level = fade signal, a close beyond it = acceptance (exit the fade or switch to the breakout play); after about 14:00 ET the levels "begin losing their statistical edge"; skip if the level was already touched three or more times; a wide H3–L3 distance favours fades and a narrow one favours breakouts.
6. Data: D1.
7. Claim (a forum user's 10-year count, unverified): H3 and L3 are crossed in about 60% of sessions. Warning: traders who keep fading R1, R2, R3 "on a genuine trend day get demolished" — [NexusFi pivots article](https://nexusfi.com/a/indicators/pivot-points).
8. Rating A.

#### M54 — Floor pivots (P, R1, S1) `[search-summary]`
- NexusFi's floor-pivot article frames them as a map: fade in balanced conditions, switch to breakout logic once a level breaks with acceptance — [NexusFi](https://nexusfi.com/a/indicators/pivot-points). RealDayTrading's setup post uses "the first pivot point … above/below VWAP" as a stop reference (M02). The level formulas and a complete entry/exit rule were not in the results. Rating B. Data D1.

**Other levels already catalogued**
- Prior-day high/low: M17 (sweep-and-reclaim fade); used as breakout targets in M16; prior close: M18 and M45; previous-day close as a bias filter in M10(d).
- Premarket high/low: M16, M40; overnight high/low: M51; 09:25 bar open: M39.
- Opening-range high/low/midpoint: M05–M08, M43, M44; Initial Balance high/low/midpoint: M47; Fisher's daily pivot range between (H+L+C)/3 and (H+L)/2: M42.
- Session VWAP: M04, M07, M09; VWAP ± SD bands: M10 (and Elite Trader's use of SD1 as stop/entry in M09); anchored VWAP: from the high/low of day (M02), from yesterday's premarket open (M48), with targets at the anchor line and −1 SD (M40).
- Gap-anchored noise bands (max/min of today's open and yesterday's close): M25, M26, M30.
- Guidance on VWAP mechanics: the standard approach starts VWAP at the 09:30 open because premarket VWAP is unreliable on thin volume — [TradeZella](https://www.tradezella.com/blog/vwap-trading-strategy).

### Inferences
- With only SOXL bars for the test day plus the prior day's high/low/close, the coder can compute Camarilla levels, prior-day levels, the gap and the prior-close cross; premarket levels and anchored VWAPs additionally need extended-hours bars.
- Because fade and breakout rules are attached to the same levels, testing both on one day will always make one of them "work"; a fair comparison has to score each rule's stated regime filter as part of the rule.

### Gaps
- Floor-pivot formula and R1/S1 rule sets: not sourced in this session (the conventional P = (H+L+C)/3 construction is my background knowledge, not a cited finding).
- Whole-dollar / half-dollar level rules: no source found.
- Central pivot range (CPR) systems and Camarilla H5/H6 formulas: not sourced.
- Volume-profile levels (prior-day POC/VAH/VAL) as intraday references: only the opening-range profile in M08 was found.

---

## Key Question 5 — Volume-based rules of thumb (RVOL, climax bars, volume-confirmed breakouts)

### Takeaway
Volume appears in community rules almost only as a confirmation multiplier on the trigger bar (1.2× to 2× an average) or as a relative-volume gate on the day; no source in this session gave a coded volume-climax or "high-volume bar as support/resistance" rule.

### Cited Findings
- **Relative volume definition:** RVOL compares a ticker's current intraday volume to its average volume at the same time over previous days; a default threshold of 2.0× flags "high-activity" names — [RVOL scanner README](https://github.com/nxcomoran/Market-Relative-Volume-RVOL-Alert-Dashboard). Needs D3.
- **Day-level gate ("in play"):** SMB's Opening Drive wants relative volume greater than two at a minimum — [uploaded SMB-style sheet](https://www.scribd.com/document/826657184); stronger ORB set-ups involve "stocks in play that have a high relative volume" — [QuantConnect research post](https://www.quantconnect.com/research/18444/opening-range-breakout-for-stocks-in-play/); an Elite Trader member's ORB bot buys upside breaks of the 09:30–09:35 range only "with strong relative volume", using tight ATR-based stops and closing before the end of the day — [Elite Trader](https://www.elitetrader.com/et/threads/looking-for-automated-day-trading-system-feedback-orb-equities-bot-gao-intraday-momentum-futures-bot.390039/).
- **Opening-volume gate, tested and failed:** trading the first-candle rule only when the 09:31–09:34 volume is at least the 14-session average did not survive a pre-registered out-of-sample test — [QuantConnect forum](https://www.quantconnect.com/forum/discussion/21814/opening-range-breakout-on-nasdaq-100-futures-pre-registered-replicated-with-real-orders-failed-out-of-sample).
- **Trigger-bar multipliers found in code:** ≥ 1.2 × 20-bar average ("confirms institutional participation") in all seven Prat617 strategies — [GitHub](https://github.com/Prat617/strategic); ≥ 1.5 × average on the breakout bar (M35) and > 0.53 × average for the mean-reversion entry (M34) — [GitHub](https://github.com/koopatroopa787/hermes-trading/blob/HEAD/STRATEGIES.md); red-to-green cross with 1.5×+ (preferred) or 2×+ (ideal) volume, or simply volume at least equal to the prior 1-minute bar — [TradingView tracker](https://jp.tradingview.com/script/wSvTh08f-Red-to-Green-Green-to-Red-Tracker), [The Right Trader](https://therighttrader.com/learn/trading-strategies/red-to-green-move); volume above its 20-bar average as an entry filter in SOXL Trend Surge v3.0.2 — [TradingView](https://in.tradingview.com/script/9O8nW0Mu-SOXL-Trend-Surge-v3-0-2-Profit-Only-Runner).
- **Absolute volume gate:** Ross Cameron's book reportedly requires 100k in volume in the first one minute for Gap-and-Go trades — [flashcards](https://www.brainscape.com/flashcards/ross-book-9175339/packs/16078125).
- **Volume shape in patterns:** igniting bar "ideally on high volume" (M19) — [TradingSim](https://www.tradingsim.com/blog/3-bar-play); ABCD flag on decreasing volume and breakout on volume expansion (M23) — [third-party Aziz summary](https://www.forex.in.rs/aziz-breakout-momentum); "If the breakout occurs with high volume, it lends more credibility" — [ORB explainer](https://www.quantinsti.com/articles/opening-range-breakout-strategy/).
- **Volume profile of the opening range** (VAH/POC/VAL from the first 15 minutes) as pullback entry levels (M08) — [GitHub](https://github.com/dws-data/nas-orb-backtester). Computable from 1-minute bars only approximately (volume-at-price must be spread across each bar's range).
- **Order-flow items that need tick data:** a "delta flip" is suggested as confirmation for Camarilla fades — [NexusFi](https://nexusfi.com/a/indicators/camarilla-pivot-points). Cumulative delta cannot be built from OHLCV bars (Rating C).

### Inferences
- As a filter layer the coder can apply one common definition to every breakout-type method: trigger-bar volume ≥ k × the mean of the previous 20 one-minute bars, with k ∈ {1.2, 1.5, 2.0}, and report results with and without it. A time-of-day RVOL (same minute over prior sessions) needs multi-day history.
- The one formally tested volume gate (opening volume ≥ 14-day average on the first-candle rule) failed out of sample, which argues against treating "no volume, no trade" as established.

### Gaps
- No sourced rule for volume climax / exhaustion bars, "high-volume bar high/low as support/resistance", or volume-weighted breakout scoring was found (not searched before the budget ran out).
- No community threshold specific to SOXL (e.g. minimum premarket volume) was found.

---

## Key Question 6 — What experienced community members say does NOT work on 1-minute charts, and what they say is most reliable right after the open

### Takeaway
The best-documented view is negative: indicator-reactive systems on 1-minute bars mostly lose after costs, and even the opening-range and VWAP momentum rules that have published support are thin, concentrated in a few trend days and sensitive to one or two cents of slippage. The rules with the most supporting material for the period right after the open are "trade in the direction of the first five minutes with a stop at the opening range" and, later in the morning, "trade only when price is outside a time-of-day noise band and on the right side of VWAP".

### Cited Findings
**Reported failures and cautions**
- A developer who screened 20 standard intraday systems (5- and 15-minute ORB, VWAP breakout, Donchian breakout, Bollinger squeeze, VWAP bounce, Bollinger mean reversion, RSI oversold bounce, z-score and Keltner mean reversion, EMA scalp, MACD histogram, triple EMA, ADX breakout, Parabolic SAR, VWAP + RSI + volume, multi-timeframe momentum, support/resistance breakout, Gap and Go, volatility contraction) reports "Most of those systems lost money on SPY after commission and slippage" and "a weak idea stays weak after tuning" — [development history](https://github.com/Maxlovinger/soxl-momentum-strategy/blob/HEAD/docs/development_history.md).
- 1-minute noise: a TQQQ scalper says going to the 1–2 minute timeframe "seems to hurt me as well due to too much noise" — [useThinkScript](https://usethinkscript.com/threads/strategy-question-for-experienced-veteran-day-traders.3208/); an EMA/VWAP rule set lost 3.1% on the 1-minute chart versus +0.2% on the 15-minute chart — search summary of [scalping guides](https://chartinglens.com/blog/scalping-trading-strategy) (exact page not pinned); an indicator author notes the 1-minute setting "produces more signals and more noise" — [TradingView](https://de.tradingview.com/script/jUbbcSNi-VWAP-Long-Entry-PRO).
- Indicators that look flawless historically can "flip repeatedly in live trading and generate false signals" (forum moderator) — [useThinkScript](https://usethinkscript.com/threads/agaig-daytrading-scalping-for-success-in-thinkorswim.20383/page-4).
- Costs decide high-turnover VWAP rules: 16–18 trades per day; one cent of slippage turned the VWAP-trend backtest negative — [TradingView port](https://www.tradingview.com/script/eW0WEBJw-KICHGDS-VWAP-Grail-Zarattini-Aziz-intraday-VWAP-trend/). The first-candle ORB breaks even at about 2.2 cents/share of slippage — [replication](https://github.com/giovannibrusco/zarattini-2023-orb-qqq).
- The 5-minute ORB at its native resolution: profit factor 0.97 on QQQ over the last year — [Kai Yasuda](https://kaiyasuda.substack.com/p/the-opening-range-teardown); a pre-registered version failed out of sample — [QuantConnect](https://www.quantconnect.com/forum/discussion/21814/opening-range-breakout-on-nasdaq-100-futures-pre-registered-replicated-with-real-orders-failed-out-of-sample); the textbook stop at the opening-range low "is hit on 64% of the trades" on QQQ — [Concretum Substack search result](https://concretumgroup.substack.com/p/opening-range-breakout-on-tqqq-the) (figure attributed in the summary to a separate QQQ study); a Substack article is titled "Every ORB Performance Number You'll Find Online Is Different. Here's Why." — [Substack](https://alexcreed01.substack.com/p/every-orb-performance-number-youll) (title only; body not retrieved).
- Edge concentration: 1.8% of ORB trades produced 97% of profit — [oosreport](https://oosreport.substack.com/p/the-opening-range-breakout-autopsied); the NAS100 trend system loses 68.7R without its best 5% of trades — [replication](https://github.com/Darthh/NasdaqBacktests); 76% of the NQ-filtered ORB profit came from 2022 — [replication](https://github.com/giovannibrusco/zarattini-2023-orb-qqq).
- Regime decay: noise-band momentum has "recent Sharpe ≈ 0" since 2025 and Sharpe 0.39 out of sample — [giovannibrusco](https://github.com/giovannibrusco/zarattini-2024-momentum-spy), [PazSheimy](https://github.com/PazSheimy/spy-intraday-momentum-oos); ORB/volatility breakout "stopped working in the mid/late 2000's" on futures per an Elite Trader poster — [Elite Trader](https://www.elitetrader.com/et/threads/opening-range-volatility-breakout-in-the-age-of-the-electronic-markets.295572/).
- Popular named models: the three most-taught day-trading set-ups all lost over 11 years in one test (VWAP pullback −0.29R per trade) — [MoTradeSystems](https://motradesystems.substack.com/p/we-tested-the-3-most-taught-day-trading); ICT Silver Bullet hours "are not special" — [Silver Bullet [GBB]](https://www.tradingview.com/script/teL2dDvS-Silver-Bullet-GBB/).
- Level fades fail on trend days (pivots, PDH/PDL, VWAP bands) — [NexusFi](https://nexusfi.com/a/indicators/pivot-points), [Prat617 comparison](https://github.com/Prat617/strategic/blob/HEAD/docs/STRATEGY_COMPARISON.md).
- Tight trailing stops on 3x ETFs "get shaken out on chop"; the bull/bear pair works on strong days but not choppy ones — [Elite Trader](https://www.elitetrader.com/et/threads/pair-daytrading-etfs-my-favorite-way-to-trade.367066/).
- Skepticism about VWAP systems in general: "it's pretty easy to develop a trading system based on VWAP or any other moving average. Usually long-term edge and easy to exploit do not go together" — [Elite Trader](https://www.elitetrader.com/et/threads/kenny-glicks-holy-grail-vwap-strategy-that-never-loses.378180/page-4).
- Back-test realism: slippage at the open "can be significant, especially with stop orders" — [QuantConnect research thread](https://www.quantconnect.com/research/18444/opening-range-breakout-for-stocks-in-play/); back-tests on 5-minute bars cannot see the intrabar order of stop versus target fills — search summary of ORB replication pages around the [MQL5 replication](https://www.mql5.com/en/blogs/post/776235) (exact page not pinned); tight stops make results especially sensitive to bad 1-minute bars, and results differ between data vendors — [Concretum Substack](https://concretumgroup.substack.com/p/opening-range-breakout-on-tqqq-the); a QuantConnect post notes minute bars reveal the "open" only at 09:31 — one of the [QuantConnect forum results](https://www.quantconnect.com/forum/discussion/799/strategy-opening-range-breakout/) (exact thread not pinned).

**What is described as most reliable right after the open**
- Direction of the first five minutes, entered at 09:35 with the stop at the opening candle's extreme: reproduced by independent code, but with a slim, slippage-dependent margin — [replication](https://github.com/giovannibrusco/zarattini-2023-orb-qqq); on TQQQ it "doubled while TQQQ gained 20%" over the last two years per its authors — [Concretum Substack](https://concretumgroup.substack.com/p/opening-range-breakout-on-tqqq-the).
- The 5-minute range was "the best-performing duration of all the intervals tested by Zarattini et al." for stocks in play — [QuantConnect forum](https://www.quantconnect.com/forum/discussion/19456/opening-range-break-paper/p1); other testers find 15–30 minutes better than 5 on QQQ — [oosreport](https://oosreport.substack.com/p/the-opening-range-breakout-autopsied), [Kai Yasuda](https://kaiyasuda.substack.com/p/the-opening-range-teardown). The sources conflict on the best window.
- Waiting rules: SMB's 9-EMA/VWAP cross scalp starts at 10:00 — [SMB cheat sheet](https://www.smbtraining.com/blog/wp-content/uploads/2024/04/The-Fashionably-Late-Scalp-Cheat-Sheet.pdf); RealDayTrading watches candidates 30–45 minutes after the open before acting — [RDT mirror](https://redlib.hackliberty.org/r/RealDayTrading/comments/1k09xap/strategy_overview); the Prat617 timetable says to wait until 10:00 — [GitHub](https://github.com/Prat617/strategic/blob/HEAD/docs/STRATEGY_COMPARISON.md); the noise-band rules do not act before 09:40–10:00 (M25, M26).
- VWAP is considered most useful early in the session because it becomes less sensitive to price as the day goes on — [Elite Trader](https://www.elitetrader.com/et/threads/using-the-vwap-while-trading.314882/).
- Lower decision frequency helps: evaluating every 20–30 minutes instead of every bar "reduced churn without killing the directional edge" — [SOXL repo deep dive](https://github.com/Maxlovinger/soxl-momentum-strategy/blob/HEAD/docs/strategy_deep_dive.md).

### Inferences
- A single-day SOXL test should report, for each method, the number of trades and round-trip cost assumed; with SOXL's price and spread, rules that trade more than ~10 times in the session (M04, M28 Scalp, M34) are the ones the sources say are killed by costs.
- The community evidence favours scoring methods on a 5-minute decision grid built from 1-minute bars (for entries) while using the 1-minute bars to resolve stop/target order — this matches how the replications were run and avoids the intrabar-order problem they describe.
- The sources disagree on the optimal opening-range length (5 minutes in the stocks-in-play paper; 15–30 minutes in QQQ-only tests), so the test should run 5/15/30 as declared variants rather than pick one.

### Gaps
- The planned search for first-hand "what doesn't work on 1-minute charts" threads on Elite Trader, NexusFi, Trade2Win and Reddit could not be run (search budget exhausted); the list above is assembled from sources found for other questions.
- No community source quantified SOXL's own spread/slippage at the open.
- No source in this session ranked methods specifically for the first 30 minutes on leveraged ETFs.
