# English-language YouTube / discretionary-trader minute-chart setups (catalog for backtesting on SOXL 1-minute bars, 17 Dec 2026 regular session)

**How to read these notes (read this first).**

- **Provenance limit.** In this session no web page could be fetched (`www.smbtraining.com` and `bearbulltraders.com` both failed DNS resolution; YouTube/Reddit were not attempted). Every rule below comes from **web-search result summaries only**, so every rule may be incomplete or slightly mis-paraphrased. Each setup carries a provenance tag: **[P]** = the search hit was the educator's own document (cheat-sheet PDF, slide deck, blog page); **[T]** = third-party summary, user-uploaded copy, or community TradingView script that claims to implement the educator's method.
- **Search budget ran out.** The shared web-search budget was exhausted after about 60 searches. Eight planned verification searches returned nothing (Aziz reversal rules, Rob Smith "The Strat", Qullamaggie opening-range-high entries, Tim Bohen / StocksToTrade patterns, Al Brooks detail, John Carter gap fade, and two Zarattini details). These are listed under Gaps, never as findings.
- **No view counts.** YouTube was unreachable, so popularity (views/subscribers) could not be recorded for any channel.
- **Section layout.** "Cited Findings" holds only what a search summary stated (fields 1-7 of the brief). "Inferences" holds MY mechanical interpretation for each setup (clearly mine, not the educator's) plus the testability rating. "Gaps" holds what could not be sourced, including a few items I remember from the well-known books but could not verify here; those are marked UNVERIFIED RECALL and must not be treated as sourced.
- **Pooled citations.** A search summary often merged several pages without saying which page made which statement. In those cases the URL given is the most likely page among those returned, and bullets marked "(pooled)" list every candidate page. Treat the page-level attribution of pooled bullets as approximate.
- **Testability rating.** A = fully mechanical as stated; A-minus = mechanical as stated except for one or two unstated parameters that I filled in (named in the interpretation); B = partly discretionary (my interpretation given); C = not testable on bar data.
- **Setup IDs** (M = momentum school, A = Aziz/Bear Bull Traders, S = SMB Capital, P = price-action schools, I = ICT/smart-money, O = other educators, T = time-of-day filters). 67 setups/variants are catalogued (M 8, A 14, S 14, P 12, I 9, O 10) plus 5 time-of-day filters; 16 are rated A or A-minus (A3, A4, A5, S5, S9, P5, P8, P9, P10, I9, O1, O2, O3, O4, O5, O6); 6 are rated C or "C as sourced / C for this test" (M7, A14, S12, S13, I7, O9); the remaining 45 are B-grade and depend on my interpretation.
- **Data requirements by setup (my classification).** (a) 1-minute SOXL regular-session OHLCV only: M2-M6, M8, A3 (first-candle stop variant), A4, A6, A7, A10, A11, S1, S3-S5, S7, S9-S11, P1, P2, P4, P7, I3 (intraday pivots only), I5, I8, I9, O1 (without the overnight filter), O3-O5, T1-T5. (b) Plus premarket bars (04:00-09:29): M1, A2 target, A8, A9, I2, O2, O6, O1 overnight filter, and better EMA/VWAP seeding for every EMA setup. (c) Plus prior-day high/low/close: P5, P8, A13, A1 targets, I1/I3/I8 liquidity levels, I4, S8 levels. (d) Plus multi-day history: A1 ATR filter and A3 ATR-stop variant (15 daily bars), P10 (10 daily bars), P9 (20+ daily bars), A5 (14 days of 1-minute bars), O8 (5 days of intraday bars), P3 and P11 (SMA200 on 2- or 5-minute bars), P6 and O7 (indicator warm-up). (e) Plus another symbol: O5 retest version (ES/QQQ/SOXX agreement), S6 market-trend filter (SPY/QQQ). (f) Not testable on bars (Level 2 / tape): M7, S12; partly S1 (tape confirmation) and S13 (multi-day context).

**Global conventions I recommend for coding (all mine, not from any source).**

- G1. Bars: 1-minute regular-session bars 09:30-16:00 ET. Build 2/5/10/15-minute bars by aggregating from 09:30.
- G2. VWAP: cumulative sum(typical price x volume) / sum(volume) anchored at 09:30. Caveat: several educators' platforms start VWAP in the premarket, which changes the value in the first minutes; run both anchors if premarket bars are available.
- G3. EMAs/SMAs: if computed on regular-session bars only, EMA(9)/EMA(20) are unstable for the first ~20 bars and SMA(200) cannot exist on day one. Seed with premarket and prior-day bars where possible and report which seeding was used.
- G4. Stop-entry orders ("break of the high"): trigger = level + $0.01; fill at max(trigger, bar open) on the first bar whose high >= trigger.
- G5. If stop and target fall inside the same 1-minute bar, assume the stop was hit first.
- G6. Flatten everything at 15:59.
- G7. "In play" filters (relative volume, gap %, float, news) cannot filter a single ETF on a single day. Record SOXL's gap %, first-5-minute relative volume and distance in daily ATRs as context instead of using them as a pass/fail gate.
- G8. Fair value gap (FVG), bullish at bar i: low[i] > high[i-2]; zone = (high[i-2], low[i]). Bearish: high[i] < low[i-2].
- G9. Swing high/low: pivot with k bars on each side (k = 2 on 1-minute bars; rerun with k = 3 and 5).
- G10. Market-structure shift (MSS) / break of structure (BOS): a close beyond the most recent confirmed swing point against the prior move.
- G11. Liquidity sweep: a bar trades beyond a reference level and price closes back inside the level within 3 bars.

---

## 1. Momentum / small-cap school: Ross Cameron (Warrior Trading), Humbled Trader

### Takeaway
Warrior Trading's own pages give one precise, codable trigger that underlies most of its setups: buy the first candle that makes a new high after a 1-3 candle (micro pullback, 1-minute) or 2-3 red candle (bull flag) pullback, stop at the pullback low, sell half at a 2:1 target and move the stop to breakeven. Everything else (stock selection, Level 2, "strong move") is discretionary and designed for low-priced small-cap gappers, so applying it to SOXL is a stretch.

### Cited Findings

**M1. Gap and Go (premarket-high breakout)** [T for rules, P for existence]
- Warrior Trading describes Gap and Go as one of the strategies it trades almost every day; the search summary of its own page contained no entry specifics. [Source](https://www.warriortrading.com/mastering-the-gap-and-go-strategy/)
- Third-party guide: wait for price to break above the premarket high in the first 30 minutes, enter on the break, stop below the premarket high ("high probability but late entry"). [Source](https://tradezella.com/blog/gap-and-go-strategy)
- Third-party variants: stop under the opening-range low; or require the body of the first 5-minute candle to close decisively above the premarket high; breakout should come on expanding volume after the stock holds above the prior close. [Source](https://daytradingtoolkit.com/strategies/gap-and-go-day-trading-strategy); [Source](https://takeprofitapp.com/en/learn/gap-and-go-strategy)
- A user-made "Ross Cameron Screener" on TradingView uses scanner filters of price $1-$20 (sweet spot $5-$10) and percent change of at least 10% (scanner filter, not an entry rule). [Source](https://www.tradingview.com/chart/KODK/Ba8MI4hh-Ross-Cameron-Screener/)
- Timeframe: 1-minute and 5-minute charts; instruments: small-cap gappers. Data beyond OHLCV: premarket high, prior close. Claimed performance: none found.

**M2. Bull flag, "first candle to make a new high"** [P]
- Pattern: a quick squeeze up, a momentary pullback, then another leg higher. [Source](https://www.warriortrading.com/how-to-trade-the-bull-flag-pattern-with-confidence/)
- Entry (Ross Cameron's wording as summarized): "the correct entry is the first candle to make a new high after 2-3 red candles of pulling back. The moment a green candle breaks the high is when I'm buying." (pooled) [Source](https://www.warriortrading.com/bull-flag-trading/); [Source](https://www.warriortrading.com/how-to-trade-the-bull-flag-pattern-with-confidence/)
- Stop: at the pullback low / slightly below the lowest point of the pullback; on a 5-minute chart the stop may be the low of that candle. (pooled) [Source](https://www.warriortrading.com/bull-flag-trading/); [Source](https://www.warriortrading.com/how-to-trade-the-bull-flag-pattern-with-confidence/)
- Exit: sell 1/2 at the first profit target (example: risking $100 to make $200, sell half when up $200), then move the stop to the entry price on the balance; remaining pieces sold at 2nd/3rd targets; target is typically a retest of the high and then further. (pooled) [Source](https://www.warriortrading.com/momentum-day-trading-strategy/); [Source](https://www.warriortrading.com/bull-flag-trading/)
- Requirement: "I need a 2:1 profit vs loss ratio"; a 2:1 profit-loss ratio means breakeven at a 33% win rate. (pooled) [Source](https://www.warriortrading.com/?p=4499); [Source](https://www.warriortrading.com/?p=31681)
- Indicators: Cameron primarily uses the 9 EMA on his 5-minute and 1-minute charts, with the 200 EMA as a secondary reference. [Source](https://media.warriortrading.com/2018/11/5CH_How_To_Day_Trade_Ross_Cameron_Warrior_Trading.pdf)
- A pullback in a stock in play should at least retest VWAP, if not the 9 and 20 EMAs (a Warrior article returned with the VWAP page; exact page not identified in the summary). [Source](https://www.warriortrading.com/vwap/)
- Timeframe: 1-minute and 5-minute. Claimed performance: none found beyond the 2:1 requirement.

**M3. Micro pullback (1-minute)** [P + T]
- A momentum setup in which a stock pulls back slightly during a strong move, typically on the 1-minute chart, before continuing; the pause lasts 1-3 candles. [Source](https://www.warriortrading.com/pull-back-trading-strategy/)
- Entry: when the first 1-minute candle breaks its own/prior high after the pullback; near a whole number he may wait for that clean breakout level as extra confirmation. [Source](https://www.warriortrading.com/pull-back-trading-strategy/)
- Stop: "my stop is the low of the Micro Pullback" (student-uploaded copy of Warrior course notes). [Source](https://studylib.net/doc/27723082/sac-micro-pullback-strategy--1-)
- Precondition: the stock is moving up quickly on news or on scanners; stay out in choppy price action or weak volume. [Source](https://studylib.net/doc/27723082/sac-micro-pullback-strategy--1-)
- A community script encodes the entry as "first green to break high". [Source](https://www.tradingview.com/script/K0f6aI3t-Micro-Pullback-Entry-System/)

**M4. Flat-top breakout (buy the retest)** [P]
- Cameron's flat-top article describes waiting for the breakout and the retest instead of buying the first break; he buys the retest with a tight stop just under the breakout line. [Source](https://www.warriortrading.com/?p=70304)
- Target: not stated in the summary (the 2:1 requirement of M2 is his general rule). [Source](https://www.warriortrading.com/?p=4499)

**M5. VWAP pullback / VWAP breakout** [P]
- VWAP is described as the stock's equilibrium point; for trend trades he looks for entries close to VWAP; the VWAP pullback and breakout setups are typically entered on a micro pullback after a break of VWAP with the stop at the pullback low; 2:1 profit-to-loss targets. [Source](https://www.warriortrading.com/vwap/)

**M6. MACD-filtered pullback scalp (1-minute)** [P + T]
- Warrior's MACD scalping guide uses MACD 12/26/9 on the 1-minute chart, aims to lock in profit within a 30-minute window, enters during pullbacks, and avoids trading once MACD signals the move is over. [Source](https://www.warriortrading.com/in-depth-guide-to-my-macd-scalping-strategy-for-beginner-traders/)
- An AI-generated summary of a video describes buying the first pullback only when MACD is positive and volume supports it. [Source](https://lilys.ai/en/notes/day-trading-strategy-20251105/day-trading-macd-crossover-setup)

**M7. 1-minute "buy the dip, sell the rip" tape scalp** [P]
- Entry once a micro pivot breaks, Level 2 shows buyers stepping in, and the dip is reclaimed; exit on signs of exhaustion: heavy offers, thick Level 2 walls, sudden drops in volume. [Source](https://www.warriortrading.com/1-minute-scalping-strategy/)
- Data beyond OHLCV: Level 2 and time-and-sales are required.

**M8. Humbled Trader: VWAP reclaim / pullback buy** [P]
- Longs: VWAP reclaim, higher highs and higher lows, building buying volume. Shorts: VWAP rejection, lower highs and lows, steady selling. [Source](https://www.humbledtrader.com/blog/vwap-strategy-secrets-boosting-your-trading-skills-to-the-next-level/)
- She states she is not buying the high-of-day breakout but "these little pullbacks" at the VWAP reclaim, then sells into the breakout once price consolidates above a level. [Source](https://www.humbledtrader.com/blog/top-day-trading-strategies-for-success/)
- No stop or target numbers were in the summaries.

### Inferences
(All interpretations below are mine. Ratings follow each ID.)
- **M1, rating B.** Long only on a gap-up day. Entry: buy stop at premarket high + $0.01 between 09:30 and 10:00. Variant b: enter at the open of the bar after the first 5-minute candle closes above the premarket high. Stop: variant 1 = premarket high minus $0.05 (re-loss of level); variant 2 = opening-range (first 5-minute) low. Target: 2R, half off, stop to breakeven (borrowing M2's management). If no premarket data exist, M1 collapses into an opening-range breakout and should not be reported as Gap and Go.
- **M2, rating B.** On 1-minute bars (repeat on 5-minute): impulse = a new high of day within the last 5 bars; pullback = 2 or 3 consecutive red candles whose lows stay above session VWAP; entry = buy stop at the prior candle's high + $0.01 on the first candle that exceeds it; stop = lowest low of the pullback; skip if (entry - stop) is so large that 2R lies above a level more than 2x the impulse height; exit half at +2R, stop to breakeven, rest at 1-minute close below the 9 EMA or 15:59. The "2-3 red candles", the trigger and the stop are sourced; the impulse definition, VWAP condition and the trailing rule are mine.
- **M3, rating B.** Same as M2 with a 1-3 candle pause; "strong move" proxy: a new high of day was made within the previous 2 bars and the last 3 bars' volume is above the 20-bar average.
- **M4, rating B.** Flat top = at least 2 highs within $0.03 (or 0.1%) of each other inside a 5-20 bar window; breakout = 1-minute close above the line; entry = limit at the line on the first retest; stop = line minus max($0.05, 0.25 x 1-minute ATR14); target 2R.
- **M5, rating B.** 1-minute close crosses above VWAP from below, then a 1-3 bar pause that holds above VWAP; entry on the first candle to break the prior candle's high; stop = pullback low; target 2R.
- **M6, rating B.** Overlay on M2/M3: take entries only while MACD(12,26,9) line > signal line and MACD line > 0; forced exit when the MACD line crosses below the signal line; no new entries more than 30 minutes after the first signal.
- **M7, rating C.** Needs Level 2 / tape; not testable on OHLCV.
- **M8, rating B.** Price was below VWAP, then a 1-minute bar closes above VWAP with volume above the 5-bar average and the prior swing low is higher than the one before it; buy at the close; stop below the reclaim swing low; exit at a retest of the prior high of day (or 2R if no prior high lies above).
- Applicability to SOXL: M1-M7 are taught for $1-$20 low-float gappers with news (typical instruments: US small caps; charts: 1-minute and 5-minute). SOXL has no float or news catalyst, so only the bar-pattern part of each rule is being tested.

### Gaps
- Cameron's own Gap and Go entry/stop wording was not in any summary; the stop conflict (below premarket high vs. opening-range low) is unresolved.
- "1-minute vs 5-minute" rule: the only sourced statement is that the 5-minute stop may be the low of the candle and that he uses the 9 EMA on both; no rule for when he switches timeframe was found.
- Red-to-green, ABCD and halt-resume rules from Warrior were not found. Timothy Sykes / Tim Bohen minute-level patterns were not researched (search budget exhausted).
- No win-rate or P&L claim tied to a specific Warrior setup was found.

---

## 2. Bear Bull Traders / Andrew Aziz (including the Zarattini-Aziz quant papers)

### Takeaway
Bear Bull Traders' decks give shorthand rules for 1- and 5-minute opening-range breakouts (stop = loss of VWAP), a 2-minute 9/20 EMA trade, ABCD, Fallen Angel / Rising Devil and VWAP bounce trades. The most backtest-ready material from this school is the set of papers Aziz co-authored with Carlo Zarattini: a 5-minute ORB on QQQ/TQQQ and a "long above VWAP, short below" rule, both fully mechanical and both tested on a 3x leveraged ETF, which makes them the closest published analogue to a SOXL test.

### Cited Findings

**A1. 5-minute opening range breakout (BBT deck; variants 15- and 30-minute)** [P]
- Wait for the 5-minute range to be created; make sure price is not too extended from VWAP; check the 1-minute chart for pullback opportunities to VWAP; enter at the break of the 5-minute range. One summary calls this deck Aziz's own slides; another attributes the BBT 5-minute ORB deck to BBT trader Carlos Moreta, so authorship is uncertain. [Source](https://bearbulltraders.com/wp-content/uploads/2023/04/5-Min-ORB-Strategy-ORB.pdf)
- Stock selection: mid/large float with significant premarket and opening volume, gapped up/down and trading near VWAP premarket, no low floats, do not trade "wicky" candlesticks; one example puts the stop below VWAP after a squeeze above it. (pooled) [Source](https://members.bearbulltraders.com/wp-content/uploads/2023/04/Strategy-12-5-Min-ORB.pdf); [Source](https://bearbulltraders.com/wp-content/uploads/2023/04/5-Min-ORB-Strategy-ORB.pdf)
- BBT course deck: the opening range should be smaller than ATR; "wild" opening ranges are poor setups; ORB is an entry signal only; stop is usually a loss or break of VWAP; targets are the low/high of day, the next key level, nearby moving averages or the previous day's close. [Source](https://bearbulltraders.com/wp-content/uploads/2018/01/Session-4.pdf)
- BBT also has decks titled "ORBs beyond the 1 and 5 minute charts" and "30 Min ORB BBT Webinar" (titles only; no rule text in the summaries). [Source](https://members.bearbulltraders.com/wp-content/uploads/2025/09/ORBs-beyond-the-1-and-5-minute-charts.pdf); [Source](https://members.bearbulltraders.com/wp-content/uploads/2026/06/30-Min-ORB-BBT-Webinar.pdf)

**A2. 1-minute ORB** [P]
- Entry: break of the 1-minute candlestick (judged by its body, not wicks). Stop: VWAP or other dominant moving averages nearby. Target: break of the premarket level or any other nearby level. [Source](https://members.bearbulltraders.com/wp-content/uploads/2023/02/1Min-ORB.pdf)
- "Entry at VWAP for a rising devil, or new 1 min low for an ORB down." (BBT deck returned with the Rising Devil material; exact deck not identified in the summary.) [Source](https://members.bearbulltraders.com/wp-content/uploads/2023/01/The-Rising-Devil.pdf)

**A3. Quant 5-minute ORB on QQQ/TQQQ (Zarattini & Aziz, "Can Day Trading Really Be Profitable?")** [P, academic working paper]
- If QQQ rises (falls) during the first 5-minute interval, buy (sell) at the start of the second 5-minute interval. [Source](https://www.cxoadvisory.com/technical-trading/day-trading-with-an-opening-range-breakout-strategy)
- No position when the first 5-minute candle is a doji (open about equal to close); stop at the low of the day (= low of the first 5-minute candle) for longs and the high of the first candle for shorts; position size set by dollar risk per trade with a cap (formula garbled in the extract). [Source](https://www.alexandria.unisg.ch/server/api/core/bitstreams/3c2989c4-688d-4d78-8a71-f02690990d51/content)
- Third-party write-ups: long/short after the first 5 minutes, 1% risk per trade, daily exit; a TQQQ variation uses a stop equal to 5% of the 14-day ATR with no profit target (exit at market). (pooled) [Source](https://www.cxoadvisory.com/technical-trading/day-trading-with-an-opening-range-breakout-strategy); [Source](https://retailtradersrepository.substack.com/p/trading-research-paper-can-day-trading-really-be-profitable)
- Claimed results: 5-minute ORB on TQQQ returned 1,484% from 2016 to 2023 vs 169% for buy-and-hold QQQ (676% for the same signals on QQQ); another summary reports 33.2% vs 14.9% CAGR, January 2016 to February 2023, 1,795 trades, zero slippage assumed. (pooled) [Source](https://papers.ssrn.com/abstract=4416622); [Source](https://www.quantinsti.com/articles/opening-range-breakout-strategy/)
- Contradiction: a replication on five index CFDs reports "gross reproduced, net zero" after costs. [Source](https://www.mql5.com/en/blogs/post/776235)

**A4. VWAP trend rule on QQQ/TQQQ (Zarattini & Aziz, "VWAP: The Holy Grail for Day Trading Systems")** [P, academic working paper]
- Long when price is above VWAP, short when it falls below VWAP; instruments QQQ and TQQQ; sample 2 Jan 2018 to 28 Sep 2023. [Source](https://concretumgroup.com/volume-weighted-average-price-vwap-the-holy-grail-for-day-trading-systems/)
- Claimed results (the authors' own; BBT is author-affiliated): $25,000 grew to $192,656 with QQQ (671% net of commissions) and $2,085,417 with TQQQ; buy-and-hold QQQ returned 126% with a 37% maximum drawdown and Sharpe 0.7. (pooled) [Source](https://bearbulltraders.com/?p=2606339); [Source](https://concretumgroup.com/volume-weighted-average-price-vwap-the-holy-grail-for-day-trading-systems/)
- A QuantConnect forum thread titled "Bear Bull Traders' paper on 'the Holy Grail': not so fast" disputes the result (details not in the summary); the reproduction page cites the paper's Sharpe as about 2.10. [Source](https://www.quantconnect.com/forum/discussion/16706/bear-bull-traders-039-paper-on-quot-the-holy-grail-quot-not-so-fast/)

**A5. "Noise area" intraday momentum on SPY (Zarattini, Aziz, Barbon, "Beat the Market")** [P, academic working paper]
- Noise boundaries = today's open x (1 +/- the average move from the open up to that minute over the last 14 trading days), with a gap adjustment; positions are checked at each clock hour and half hour; long reference = the higher of the upper boundary and intraday VWAP, short reference = the lower of the lower boundary and VWAP; dynamic trailing stops. [Source](https://www.cxoadvisory.com/momentum-investing/complex-intraday-time-series-momentum-strategy-applied-to-spy/)
- Claimed results 2007 to early 2024: total return 1,985% net of costs, 19.6% annualized, Sharpe 1.33. [Source](https://www.sfi.ch/de/publications/n-24-97-beat-the-market-an-effective-intraday-momentum-strategy-for-s-p500-etf-spy)
- A public TradingView re-implementation reports results "good, but not as good as stated in the paper". [Source](https://in.tradingview.com/script/gJeM3LZ5-Out-of-the-Noise-Intraday-Strategy-with-VWAP-YuL)

**A6. ABCD pattern** [P + T]
- BBT TradeBook: enter as close as possible to support after a confirmation candle on the 1-minute chart; stop below the consolidation low, or a new 1-minute low if the entry was off the range. [Source](https://bearbulltraders.com/wp-content/uploads/pdfs/BBT-TradeBook.pdf)
- ABCD is a trend-direction setup; the reverse ABCD is the short version. [Source](https://www.shortform.com/books/blog/advanced-techniques-in-day-trading.html)
- Aziz's slides describe a bull flag as "essentially an ABCD pattern, but mostly on low float stocks" (about under 20 million shares for bull flags; his preference is $10-$100 medium-float stocks), and name a favorite: a bull flag at the open with a consolidation above VWAP. (pooled) [Source](https://bearbulltraders.com/wp-content/uploads/pdfs/speedtrader.pdf); [Source](https://bearbulltraders.com/wp-content/uploads/2018/01/Session-4.pdf)

**A7. 9/20 EMA trade (2-minute chart)** [P]
- Entry at or near the 20 EMA on the 2-minute chart; first target the 9 EMA on the 2-minute chart; second target near the high of day; more on a break of the high of day; no 9/20 trading after 11:00 ET. [Source](https://members.bearbulltraders.com/wp-content/uploads/2023/02/Strategy-9-20-Trade.pdf)
- The 9 and 20 EMAs should show a big slope and distance from each other; trades below VWAP are generally poor 9/20 setups; "9 and 20 EMA are just examples". BBT classifies 9/20 and double-bottom VWAP reversals as counter-trend, ABCD and ORB as trend-direction. [Source](https://bearbulltraders.com/wp-content/uploads/2023/05/920-Sep-21-2020-AA-BP.pdf)

**A8. Fallen Angel (long)** [P]
- A low-float stock that gapped up with strong premarket and opening volume (over 1 million shares) and sells off below VWAP at the open; signal is massive volume on the 1- or 5-minute pullback; ORB is the entry signal; stop is a loss/break of VWAP; targets are technical levels. [Source](https://bearbulltraders.com/wp-content/uploads/2018/01/Session-4.pdf)
- 2022 TradeBook: stop beyond nearby support/resistance with loss of VWAP as invalidation; stop should be tight because price should not be far from VWAP; targets are daily levels, moving averages or the previous day's close. [Source](https://bearbulltraders.com/wp-content/uploads/pdfs/BBT-TradeBook.pdf)

**A9. Rising Devil (short)** [P]
- A premarket selloff that trades far below VWAP; usually happens in the first minute; entry at VWAP, stop above VWAP, target a daily level. [Source](https://members.bearbulltraders.com/wp-content/uploads/2023/01/The-Rising-Devil.pdf)

**A10. 1-minute pullback to the 50 SMA** [P]
- Entry: new 1-minute high/low after the pullback to the 50 SMA on the 1-minute chart and after candle confirmation. Stop: high/low of the previous wave, or the 50 SMA. Target: minimum 3R, or VWAP. [Source](https://bearbulltraders.com/wp-content/uploads/pdfs/BBT-TradeBook.pdf)

**A11. VWAP Bounce & Break (BBT trader "Brendon" template)** [P]
- Ideal entries just below VWAP on engulfing candles, with adds on pullbacks after a higher low, and re-entry on the range breakout of a higher high; stops at a technical level, a lower low, or a break of trend structure; exit near the high of day or the open price at 3-4R; trades last about 5-20 minutes. [Source](https://members.bearbulltraders.com/wp-content/uploads/2025/02/TT-Strategy-Template-2025-Brendon-VWAP-Bounce-Break.pdf)

**A12. Counter-move entry on prior-candle break with 9 EMA (5-minute) target** [P, setup name not shown in summary]
- Entry: break of the high/low of the previous candle; target: the 9 EMA on the 5-minute chart; once a partial is taken the trade is always exited at breakeven. [Source](https://bearbulltraders.com/wp-content/uploads/pdfs/BBT-TradeBook.pdf)

**A13. Red-to-green (prior-close cross)** [P for level, T for definition]
- BBT treats the previous day's close as a very strong level, and red-to-green appears in a chart of strategies by time of day without rules attached. [Source](https://bearbulltraders.com/wp-content/uploads/2018/01/Session-4.pdf)
- The same search summary reported that a community TradingView indicator defines R2G as a stock that opens below the prior close and then crosses above it (bullish signal); the script's URL was not identified in the summary, so this definition has no page-level citation and is repeated under Gaps.

**A14. VWAP reversal / VWAP false breakout (named only)** [P]
- Aziz's slides list VWAP reversals, VWAP false breakouts (example trades on TGT and IONS in May 2017) and moving-average trend trades as separate setups and call VWAP the most important day-trading indicator; entry/stop rules were not in the summaries. [Source](https://bearbulltraders.com/wp-content/uploads/pdfs/speedtrader.pdf)
- The book's strategy lineup: ABCD pattern, bull flag momentum, top reversal, bottom reversal, moving average trend, VWAP trading, support and resistance. [Source](https://www.shortform.com/books/blog/how-to-day-trade-for-a-living-by-andrew-aziz.html)
- Third-party paraphrase of Aziz: VWAP is "your bias line: long above, short below, flat when price chops around it". [Source](https://www.forex.in.rs/vwap-momentum-discipline)

### Inferences
- **A1, rating B.** OR = high/low of 09:30-09:34. Skip if OR height > daily ATR(14) (sourced filter, needs 15 daily bars). Long: buy stop at OR high + $0.01 only while price > VWAP; short mirror. Stop: first 1-minute close on the wrong side of VWAP (sourced idea; "close" is my choice). Target: nearest of prior-day high/low/close, premarket high/low; if none ahead, 2R. Variants: OR length 1, 15, 30 minutes. Optional "pullback" variant: after the OR forms, require a touch of VWAP within 0.1% before the break.
- **A2, rating B.** OR = body of the 09:30 candle (max/min of open and close). Entry on a 1-minute close beyond the body; stop = close back through VWAP; target = premarket high/low, else 2R.
- **A3, rating A.** Fully mechanical as summarized. Doji threshold (mine): |close - open| < 5% of the first candle's range. Run two stop variants (first-candle extreme; 5% of 14-day ATR) and exit at the close. Needs 15 daily bars for the ATR variant only.
- **A4, rating A-minus.** Long when a 1-minute close is above session VWAP, short when below, flip on each cross, flat at the close. The bar period and whether the first bar trades are my assumptions (not in the summary). On a single choppy day this rule can flip dozens of times, so report trade count and cost sensitivity.
- **A5, rating A but data-hungry.** Needs 14 prior days of 1-minute SOXL bars to build the noise band. If those are unavailable, mark "not run", do not approximate.
- **A6, rating B.** A = swing low, B = new high of day, C = pullback low that stays above A and above VWAP (higher low); confirmation = first 1-minute candle closing above the prior candle's high near C; enter at that close; stop = C low minus $0.02; sell half at B, trail the rest under 1-minute swing lows. Point labelling and the trail are mine.
- **A7, rating B.** 2-minute bars, price > VWAP, EMA9 > EMA20, both rising over the last 5 bars and (EMA9 - EMA20) >= 0.25 x ATR14(2-minute) as my "slope and distance" proxy; buy limit at EMA20 on first touch before 11:00; target 1 = EMA9 (half), target 2 = high of day; stop (not in source, mine) = 2-minute close below EMA20 by more than 0.5 x ATR14 or below VWAP.
- **A8, rating B, stretch for an ETF.** Gap-up day; price trades below VWAP inside the first 15 minutes; long when a 1-minute bar closes back above VWAP on volume above the 10-bar average; stop = close back below VWAP; target = previous close / premarket high / high of day.
- **A9, rating B, stretch for an ETF.** Requires a premarket-anchored VWAP (the open must be "far below VWAP"); short limit at VWAP on the first touch in the first 5 minutes; stop = 1-minute close above VWAP; target = low of day or prior-day low. Without premarket bars this cannot be run.
- **A10, rating B.** Long when price > SMA50(1-minute), pulls back to touch it, then a candle closes green and the next bar makes a new 1-minute high; stop = lower of the pullback low and SMA50; target = 3R. Short mirror.
- **A11, rating B.** Price below VWAP by less than 0.2%; a bullish engulfing 1-minute candle (body engulfs prior body) -> buy at close; stop = low of the engulfing candle's swing; add on the first higher low; exit at high of day or 3R, time stop 20 minutes.
- **A12, rating B.** Needs an "extended move" precondition that the summary did not give; see UNVERIFIED RECALL below before coding.
- **A13, rating B.** Day opens below the prior close; long when a 1-minute bar closes above the prior close; stop = low of that bar or VWAP, whichever is lower; target 2R. The definition comes from a search summary without a page-level citation; stop and target are mine. Only applicable if SOXL opened below the 16 Dec close.
- **A14, rating C as sourced** (named only).
- Typical instruments and charts: BBT discretionary setups target "stocks in play", by Aziz's stated preference $10-$100 medium-float names, on 1-, 2- and 5-minute charts; the three papers use QQQ, TQQQ and SPY, which makes A3 and A4 the only catalogued rules with a published test on a 3x leveraged ETF.

### Gaps
- Stop and target for the BBT 5-minute ORB are truncated in the summary ("Potentially High of the candlestick...").
- Red-to-green: the only definition seen (opens below the prior close, then crosses above it) came from a community TradingView indicator whose URL the summary did not identify; no BBT or Warrior entry/stop rule for it was found.
- Per-strategy entry/stop/target rules from *How to Day Trade for a Living* (reversal, support/resistance, VWAP, moving-average trend, red-to-green) were not retrievable; the planned search was blocked by the exhausted budget.
- UNVERIFIED RECALL (my memory of the papers/book, not confirmed in this session; verify before coding): (a) the Zarattini-Aziz ORB paper also uses a 10R profit target and a 4x leverage cap; (b) the VWAP paper uses 1-minute bars; (c) a third paper, "A Profitable Day Trading Strategy for the U.S. Equity Market" (Zarattini, Barbon, Aziz), trades the 5-minute ORB only on the top-20 relative-volume "stocks in play" with a stop of 10% of the 14-day ATR and exit at the close; a QuantConnect page with that title appeared in results but without rule text ([Source](https://www.quantconnect.com/research/18444/opening-range-breakout-for-stocks-in-play/p1)); (d) Aziz's book reversal trade = 5-minute chart, a run of consecutive same-direction candles, RSI extreme, an indecision candle, entry on the next candle's break, stop at the extreme, target 9/20 EMA or VWAP; (e) his moving-average trend trade = ride the 9 EMA on 1/5-minute and exit on a close through it.
- No win rates were found for any discretionary BBT setup.

---

## 3. SMB Capital (Mike Bellafiore and the SMB scalp cheat sheets)

### Takeaway
SMB's public one-page cheat sheets are the most rule-like discretionary material found: each names an entry trigger on 1-minute bars, a hard stop ("$.02 below ..."), a scale-out plan, a time window and sometimes a claimed win rate. Fashionably Late and the MACD "Base Hit" are nearly fully mechanical; Hitchhiker, Spencer, Rubber Band, Back$ide, Second Chance and Gap Give and Go need only a numeric definition of "consolidation". The Bella Scalp and most opening-drive material depend on tape reading.

### Cited Findings

**S1. Opening Drive and opening-drive continuation** [P]
- (All three bullets are pooled from SMB blog posts and one video summary; the summary did not say which post made which statement.) The opening drive is a subset of the Momentum Play; the stock should not be allowed to trade back against the position. [Source](https://www.smbtraining.com/blog/the-higher-time-frame-technical-trading-strategy-revealed)
- For an opening drive you want relative volume greater than 2 at a minimum. [Source](https://www.smbtraining.com/blog/how-to-use-technical-analysis-signals-that-can-lead-to-large-stock-trading-gains)
- Targets: a measured move off the opening drive, taking profits in small lots incrementally into targets; the continuation version buys the first pullback instead of chasing the initial move. [Source](https://www.smbtraining.com/blog/?p=50767); [Source](https://youtubesummary.com/summary/CAAIzHsKsYM)

**S2. Gap Give and Go** [T, user-uploaded copy of a cheat sheet; SMB origin not confirmed in the summary]
- Entry: buy aggressively when price breaks above the high of the 1-minute bar consolidation range, without waiting for the bar to close ("aggressive" = pay the offer as soon as the range breaks); rules invert for shorts. Stop: hard stop $.02 below the consolidation low, with potential for two attempts. Filter: skip when the mini-consolidation is below a key support level; the opening drive should start from the open and trigger before 9:45 ET. Target: not shown in the summary. [Source](https://www.scribd.com/document/728219041/Gap-Give-and-Go-Cheat-Sheet)

**S3. Hitchhiker Scalp** [P]
- An in-play stock makes a distinct drive off the open, then consolidates sideways before breaking out; the consolidation lasts a minimum of 5 and a maximum of 20 minutes, its low should sit in the upper third of the day's range, and choppy consolidations are excluded. [Source](https://smbpowerpoints.s3.amazonaws.com/scalping_cheat_sheets_public/hitchhiker_scalp_cheat_sheet.pdf)
- Entry: on the break of the 1-minute bar range, at the offer, without waiting for the close. Stop: hard stop $.02 below the consolidation low; one-and-done. Exit: half into the first wave after the initial rush slows, half into the second wave. A visible volume increase on the breakout candle is ideal. Time: the setup forms before about 9:59 ET. [Source](https://smbpowerpoints.s3.amazonaws.com/scalping_cheat_sheets_public/hitchhiker_scalp_cheat_sheet.pdf)
- Claim (one copy): 55-60% win rate and 1.9-to-1 reward-to-risk. [Source](https://www.scribd.com/document/689513034/Hitchhiker-Scalp-Cheat-Sheet-2)
- A third-party variant (2-minute pullback to the 9 EMA, stop at the 21 EMA, trim 70%, trail the rest) reports break-even results in its own testing. [Source](https://thetrademethod.com/setups/hitchhiker-scalp.html)

**S4. Spencer Scalp** [T, user-uploaded copy]
- A stock in play consolidates for 20 minutes or more in the upper 1/3 of the day's trading range on sustained volume; 1-minute bars; enter aggressively (buying on the offer) on a break higher. Stop and targets were not in the summary. [Source](https://www.studocu.com/my/document/ucsi-university/finance-and-investment/the-spencer-scalp-cheat-sheet-trading-range-strategies/149499039)

**S5. Fashionably Late Scalp** [P]
- Entry: enter as soon as the 9 EMA crosses above VWAP. Stop: hard stop 1/3 of the distance from VWAP to the low of the day. Target: measured move, measured from the low of the day to the cross and projected above the cross ("Target 1 measured move above the cross"). [Source](https://www.smbtraining.com/blog/wp-content/uploads/2024/04/The-Fashionably-Late-Scalp-Cheat-Sheet.pdf)
- Avoid: 9 EMA flat for more than 15 minutes after turning but before entry; choppy price action; a long pause before the trigger. Favorable sign: price moves away from VWAP on less volume than when it moves back toward VWAP. Windows: morning 10:00-10:45, mid-day 10:46-1:30. Claim: 60% win rate. [Source](https://www.smbtraining.com/blog/wp-content/uploads/2024/04/The-Fashionably-Late-Scalp-Cheat-Sheet.pdf)
- A video summary (presenter Justin Spero) confirms: target one such distance above entry, stop about one-third of the way back toward the low. [Source](https://gist.ly/youtube-summarizer/master-the-fashionably-late-scalp-trade-strategy)

**S6. RubberBand Scalp** [P]
- Setup: a stock with an extended, accelerating directional move; listed filters include high relative volume (RVOL above 5 = very in play) and a move of more than 3 ATRs from the open. Entry: buy aggressively when a single green candle clears the highs of 2 or more preceding candles (the "snapback" candle); two entry attempts allowed per day. Stop: hard stop $.02 below the low of the day. Exits in thirds: 1/3 at 1:1, 1/3 at 2:1, final 1/3 into VWAP. Windows: 10:00-10:45 ET after an accelerated extension from the open, and mid-day after a morning extension accelerates lower. Avoid when not extended from VWAP with no acceleration, or when the broad market is trending steadily. [Source](https://smbpowerpoints.s3.amazonaws.com/scalping_cheat_sheets_public/the_rubberband_scalp_cheat_sheet.pdf)
- A user-uploaded compilation adds a Bollinger-band version: at least two bars closed below the Bollinger Band, entry once a 1-minute candle closes above the high of the previous two candles (presenter named as Jure Gricnik). [Source](https://www.scribd.com/document/826657184)
- An SMB trader note: the best rubber-band opportunities come on the third down day. [Source](https://smbu.tradervue.com/shared/trades/2351444)

**S7. Back$ide Scalp** [T, user-uploaded copy]
- Setup: the stock stops falling and buyers push it back toward VWAP with at least one distinct higher high and one distinct higher low; a range develops above the 9 EMA. Entry: aggressively on a break of a 1-minute bar out of the consolidation. Stop: hard stop $.02 below the most recent higher low. Exit: entire position at VWAP; the target should be beyond halfway between the day's low and VWAP. Windows: 10:00-10:45 ET and a mid-day window. Claims: 50-60% win rate, 1.4-to-1 reward-to-risk. [Source](https://www.scribd.com/document/722754088/Back-Ide-Cheat-Sheet-1)
- Compilation variant: one higher high and two higher lows, price above the 9 and 21 EMAs, entry on a break of the higher high, stop below the previous higher low, take profit at VWAP. [Source](https://www.scribd.com/document/826657184)

**S8. Second Chance Scalp** [P]
- Wait for a strong, clear break through resistance (commonly confirmed by a candle close above the key level), then a retest of the level, then enter on the turn. Stop: about $.02 below the turn candle's low (text garbled in extraction). Exit: half at the prior pullback high, then trail the remaining half until a 1-minute bar closes below the 9 EMA on the 1-minute chart. Windows: morning, midday and afternoon. No win rate given. [Source](https://smbpowerpoints.s3.amazonaws.com/scalping_cheat_sheets_public/the_second_chance_scalp_cheat_sheet.pdf)

**S9. Base Hit Scalp (MACD)** [P]
- Setup: range turns into consolidation with flat MACD lines for about 3-15 minutes; then a range break with expansion of the fast and slow MACD lines; then a retracement in which the fast line dips below the slow line. Entry: the fast line crosses back above the slow line while both are above zero (mid-point entry between bid and ask is acceptable). Stop: hard stop $.02 below the retracement lows; one-and-done. Exit: hold until the fast line crosses back below the slow line, then exit fully. [Source](https://www.smbtraining.com/blog/wp-content/uploads/2024/03/MACD-Cheat-Sheet.pdf)
- Some user-uploaded copies omit the zero-line condition. [Source](https://www.scribd.com/document/716647646/MACD-Cheat-Sheet)

**S10. Offsides: VWAP Flip** [T]
- A strong candle closes decisively through VWAP; enter at market; stop at the last swing; target 1R. [Source](https://www.fxreplay.com/strategies/smb-capital-offsides-scalping-strategy)

**S11. Offsides Reversal** [T]
- After price stretches away from VWAP, look for volume divergence (new extremes on falling volume), mark the recent swing, and enter after the reversal; skip around red-folder news and at the New York open; skip when the first tap into an opposing fair value gap coincides with the entry. Full stop/target rules were cut off. [Source](https://www.fxreplay.com/strategies/smb-capital-offsides-scalping-strategy)
- Another copy lists the stop at the recent high/low prior to the VWAP flip and a fixed 1R take-profit. [Source](https://www.scribd.com/document/890912538/SMB-Capital-Offsides-Scalping-Strategy)

**S12. Bella Scalp** [P, hosted on a third-party site]
- The stock must be in play; entry when a consistent buying/selling pattern on the tape ends; hard stop $.02 below the low / above the high; exit about a third into the first wave and look for up to three waves; "the pattern is gone, it should be done". Dated 10/10/2022; statistics stated to be hypothetical. [Source](https://bearbulltraders.com/wp-content/uploads/2023/07/The-Bella-Scalp.pdf)

**S13. Second Day Play (from *The PlayBook*)** [T]
- Listed among the first three setups all beginner SMB traders study; built from the most important prices from Day 1 of a stock that was in play; one SMB trader's version enters on a break of the low of day on the second day. (pooled) [Source](https://tradethatswing.com/key-lessons-for-day-traders-from-the-playbook-by-mike-bellafiore/); [Source](https://atas.net/blog/playbook/); [Source](https://www.smbtraining.com/blog/?p=49964)

**S14. Tight consolidation breakout (general SMB teaching)** [P]
- The consolidation must be tight and on lower relative volume; enter as price breaks out; the hard stop is the low of the consolidation range or the previous swing low. (pooled) [Source](https://www.smbtraining.com/blog/a-simple-profitable-and-powerful-stock-trading-strategy-to-jump-start-your-trading-progress-finally); [Source](https://www.smbtraining.com/blog/spotting-when-others-traders-are-screwed)

### Inferences
- **Shared definition of "consolidation" (mine).** N consecutive 1-minute bars whose combined high-low range is <= 35% of the height of the preceding drive, with no bar closing outside the window's range; "choppy" = more than half of the bars change color relative to the previous bar AND the window range > 50% of the drive.
- **S1, rating B.** Drive = first 5-minute candle with body >= 60% of its range; long continuation = first 2-3 bar pullback holding above the drive's midpoint and VWAP, then break of the prior 1-minute high before 09:45; stop = pullback low (also exit if price trades back to the 09:30 open, per "should not trade back against you"); target = pullback low + drive height.
- **S2, rating B.** Gap up >= 1%; price drives from the open (either direction for the "give"); a 3-7 bar consolidation forms; buy stop at consolidation high + $0.01 before 09:45; stop = consolidation low - $0.02; max 2 attempts; skip if the consolidation sits below the prior close/premarket low; target (mine) = 2R, since none was sourced.
- **S3, rating B+.** Drive = 09:30 to the first swing high; consolidation of 5-20 bars whose low is above (day low + 2/3 of day range); entry buy stop at consolidation high + $0.01, setup must have started before 09:59; stop = consolidation low - $0.02; one attempt; exits (mine, to mimic "waves"): half at +1R, half at +3R or at the first 1-minute close below the 9 EMA after +1R (the sheet's claimed 1.9:1 blended R:R is the calibration).
- **S4, rating B.** Consolidation >= 20 bars with low in the upper third of the day's range; entry on break of its high; stop (mine) = consolidation low - $0.02; targets (mine) = 1x, 2x, 3x the consolidation height in thirds. See UNVERIFIED RECALL.
- **S5, rating A-minus.** On 1-minute bars: day has made its low; EMA9 crosses above session VWAP between 10:00 and 13:30; enter at that bar's close; V = VWAP at the cross bar; D = V - low of day; stop = V - D/3; target = V + D (about 3:1 by construction, slightly less if the entry close is above V); skip if EMA9 changed by less than 0.02% over the 15 bars before the cross. The EMA timeframe (1-minute) and the numeric flatness test are my assumptions. Short mirror with EMA9 crossing below VWAP after a high of day.
- **S6, rating B.** Price is below VWAP and (open - low of day) >= 3 x ATR; run ATR two ways because the sheet's ATR basis is not stated: daily ATR14 (very strict) and 5-minute ATR14 (loose), and report both. Acceleration = the last 5-bar decline is larger than the previous 5-bar decline. Snapback = a green 1-minute bar whose high exceeds the highs of the 2 preceding bars; buy stop above those highs; stop = low of day - $0.02; exits 1/3 at 1R, 1/3 at 2R, 1/3 at VWAP; max 2 attempts; windows 10:00-10:45 and 11:00-14:00.
- **S7, rating B+.** Price below VWAP after a selloff; sequence low -> higher high -> higher low confirmed with pivots (k = 2); price above EMA9; entry = buy stop above the most recent higher high (or above a 3-5 bar consolidation); require (VWAP - entry) >= (entry - low of day); stop = last higher low - $0.02; exit all at VWAP; windows 10:00-10:45 and 10:46-13:30.
- **S8, rating B.** Resistance = premarket high, prior-day high, or an intraday high at least 15 bars old; breakout = 1-minute close above it; retest = a later bar's low within $0.03 of the level without a close below it; turn candle = first green close after the retest; enter at its close; stop = its low - $0.02; half off at the post-breakout high, rest on a 1-minute close below EMA9.
- **S9, rating A-minus.** MACD(12,26,9) on 1-minute bars (parameters assumed; not in the summary). Flat = |MACD - signal| below 10% of its 60-bar max for 3-15 bars; break = close above the consolidation high with MACD and signal both rising; retrace = MACD < signal; entry = MACD crosses back above signal with both > 0; stop = retracement low - $0.02; exit when MACD crosses below signal.
- **S10, rating B+.** "Strong candle" = body >= 1.5 x the 20-bar average body and close beyond VWAP by >= 0.1 x ATR14(1-minute); enter at close; stop = last pivot low/high; target 1R.
- **S11, rating B-minus.** Extension = price >= 2 x ATR14(5-minute) from VWAP; divergence = new extreme with bar volume below the volume at the previous extreme; entry = break of the most recent opposing swing; stop = the extreme; target 1R or VWAP; not before 09:45.
- **S12, rating C** (tape). **S13, rating C for this test** (needs Day-1 in-play context and levels). **S14** is the generic parent of S3/S4.
- SOXL fit: SMB's "in play" requirement (RVOL > 2-5, news) is the main discretionary gate; SOXL's daily volatility often mimics an in-play stock, but the gate itself is untested here. Typical instruments and charts: liquid US stocks with a catalyst, 1-minute bars for the scalps.

### Gaps
- "The 2-minute opening range", "breaking news", "day 2 continuation", "Tidal Wave / Bouncy Ball" and "Big Dawg" rules were not found (a "Big Dawg" document exists by title only: [Source](https://www.scribd.com/document/920454605/The-Big-Dawg-Scalp)). SMB's Scalp Radar program is described as covering "5 core scalping setups" with cheat sheets, unnamed in the summary: [Source](https://support.smbtraining.com/support/solutions/articles/44002792079-what-is-included-in-the-smb-scalp-radar-program-).
- Spencer Scalp stop/targets and Gap Give and Go targets missing. UNVERIFIED RECALL: I remember the Spencer sheet using the consolidation low as the stop and 1x/2x/3x measured moves of the range as three targets; not confirmed here.
- Which ATR the RubberBand sheet means ("3 ATRs from the open") is not stated in any summary.
- Bellafiore's *The PlayBook* rules were not retrievable; only setup names.
- The primary PDFs exist at smbtraining.com and smbpowerpoints.s3.amazonaws.com; fetching them would remove most ambiguity if those hosts are allowed.

---

## 4. Price-action schools: Brooks, Velez, Redler, Raschke, Crabel, Connors, Carter

### Takeaway
Scott Redler's Red Dog Reversal and Raschke's Holy Grail, 80-20 and Turtle Soup are close to mechanical but need prior-day or multi-day data; Crabel's ORB is mechanical once the "stretch" is computed from 10 prior days. Al Brooks and Oliver Velez teach bar-reading that can only be tested through an interpretation. Several of these are daily-bar methods, and using them on 5-minute bars is an adaptation, not the author's rule.

### Cited Findings

**P1. Al Brooks: High 2 bull flag / Low 2 bear flag (5-minute)** [T]
- Spend most of the day waiting for a High 2 pullback in a bull trend; for bull flags place a buy stop one tick above the high of the prior bar; the protective stop is one tick beyond the signal bar; a High 2 alone is not a setup after a climax top; avoid doji signal bars in the first hour. (pooled from study flashcards, uploaded Brooks notes and community scripts; no primary Brooks page) [Source](https://www.brainscape.com/flashcards/11328925/packs/19928985); [Source](https://www.scribd.com/document/306940653/BrooksProbabilities-doc); [Source](https://www.tradingview.com/script/YUixSlPL-Al-Brooks-Second-Entry/)
- The 1:1 measured move is described as the most reliable continuation target (third-party case study). [Source](https://siremammat.neocities.org/casestudies/ABC-Bull)

**P2. Al Brooks: opening range / opening reversal statistics** [T]
- The "first hour" window is 15 minutes to two hours and forms the opening range; a community script attributes to Brooks that by bar 12 of the 5-minute chart (end of the first hour) about 70% of days have set the high or low of the day, and claims a 52% win rate for its own "open bars" breakout signals; a measured move is projected from the open of the first bar of an opening series to the close/low of its final bar. [Source](https://www.tradingview.com/script/O5iYj2EA/); [Source](https://www.brainscape.com/flashcards/11328925/packs/19928985)

**P3. Oliver Velez: 20 SMA / 200 SMA "picture of power" on the 2-minute chart** [T]
- Two simple moving averages, 20 and 200, on a 2-minute chart. [Source](https://www.tradingview.com/script/MTQNwtFZ-Oliver-Velez-System-Visual-Helper-CocoChoco/)
- Bull picture: price climbs above a rising 20 MA which lifts off a relatively flat 200 MA; buy on power bars and color changes near the 20 MA; bear picture is the mirror. [Source](https://www.pulse.bot/currencies/video/the-bull-bear-picture-of-power-entry-exit-timing-1a96939a-d172-42b4-b35b-bba5873fa21c)
- Entry on the break of the entry bar's high/low with the stop at the tail/low of the bar (unofficial indicator). [Source](https://th.tradingview.com/script/kBUTQ1e4-Oliver-Velez-Indicator/)
- Velez waits until the first 2-minute candle has formed before trading the open; his own material calls the 2-minute chart "a bit too noisy at times" and the 5-minute the core timeframe. [Source](https://tradingsim.com/blog/how-oliver-velez-trades-the-open-like-a-boss-4-key-takeaways/); [Source](https://www.scribd.com/document/553973708/Trade-for-Life)

**P4. Oliver Velez: elephant bar + ignored narrow-range bar** [T]
- An elephant bar is large relative to recent bars; entry reason "red bar ignored (narrow range bar) above the 50% of an elephant bar (wide range bar)"; first target the previous pivot at 1:1, then move to breakeven and take half off. (Forex swing example by a follower, not Velez's own page.) [Source](https://pl.tradingview.com/chart/USDJPY/SrbMPZ51-Trying-Out-Oliver-Velez-Method-on-Forex-Swing)
- The most potent candles are bull/bear elephant bars and bull/bear tail bars; put the stop under the bull "twin towers" (2010 talk summary). [Source](https://spbrunner.blogspot.ca/2010/10/oliver-velez-toronto-money-show-2010.html)

**P5. Scott Redler: Red Dog Reversal (RDR)** [P + T]
- Parameters: the stock is in a short-term pullback, often 2+ days, and trades below a prior-day low. Buy trigger: price trades back above the prior day's low; stop: the current intraday low. Short mirror: price goes above the prior day's high, then trades back down through it; stop at the current intraday high. [Source](https://www.tradingsim.com/blog/red-dog-reversal)
- Redler's worked example: buy at 829.10 after the reclaim with the low at 824.50, "so your risk is $5"; take partial profits and "take a third home as a swing trade". [Source](https://www.t3live.com/blog/?p=28329)
- Redler: "you bought once it came back above Tuesday's low". [Source](https://www.benzinga.com/trading-ideas/short-ideas/14/10/4944815/this-strategy-creates-both-a-good-day-trade-swing-trade)
- He says he eyeballs these setups instead of scanning. [Source](https://usethinkscript.com/threads/is-there-a-scanner-for-the-red-dog-reversal-strategy.2983/post-29161)

**P6. Linda Raschke: Holy Grail** [T]
- 14-period ADX above 30 and rising, with a 20-period EMA; wait for the first pullback to the 20 EMA; long trigger is a move above the previous bar's high. [Source](https://www.ebc.com/forex/holy-grail-trading-setup)
- A later entry requires ADX to drop below 30 and climb back above it. [Source](https://www.mql5.com/en/articles/24280)
- A script author's implementation: stop at the pullback extreme minus an ATR buffer, target the highest high of the bars before the pullback (20-bar lookback). [Source](https://in.tradingview.com/script/DAHFic0E-Linda-Raschke-Holy-Grail-Pullback-Jayadev-Rana/)
- Public descriptions lack full exit and re-entry rules; sources differ on EMA vs SMA. [Source](https://pineify.app/tradingview/strategies/holy-grail-trading-strategy)

**P7. Linda Raschke: the Anti (and the 3/10 oscillator)** [T]
- A with-trend pullback: buy a rising market when the stochastic has pulled back and hooks up; original stochastic settings reported as %K 7, smoothing 4, %D 10 (12 in her manual); buy conditions: %D in a definite uptrend and %K turning up with it. [Source](https://therighttrader.com/learn/trading-strategies/anti-setup); [Source](https://www.mql5.com/en/forum/198172)
- Intraday: exit quickly because corrections often have two legs; "only good for scalping" intraday (forum opinion). [Source](https://futures.io/thinkorswim/23724-anti-strategy-linda-bradford-rasche-2.html)
- 3/10 oscillator: fast = SMA(close,3) - SMA(close,10); slow = SMA(fast,16); "nothing here is an entry system by itself", price triggers the trade. [Source](https://it.tradingview.com/script/Me4lbUrm-3-10-Divergence-Ante-Raschke/)

**P8. Raschke & Connors: 80-20** [T]
- Setup day opens in the top (bottom) fifth of its range and closes in the opposite fifth; next session, if price pushes past that day's extreme and then comes back through it, fade the push; stop beyond the extreme; a short-term fade from *Street Smarts*. [Source](https://therighttrader.com/learn/trading-strategies/eighty-twenty-setup); [Source](https://roboforex.com/blog/education/trading-strategies-that-were-a-revolution-three-strategies-of-linda-raschke/)

**P9. Raschke & Connors: Turtle Soup** [T]
- A new 20-day high/low that fails; the prior 20-day extreme must be at least a few days old; trade the return through the level; sources disagree on whether the entry must trigger on the breakout bar itself. [Source](https://newtraderu.com/2020/08/15/turtle-soup-trading-strategy); [Source](https://audacity.capital/trading-guides/turtle-soup-trading/)

**P10. Toby Crabel: opening range breakout with "stretch"; NR7/NR4** [T]
- Buy stop at open + stretch, sell stop at open - stretch; the first stop traded is the position and the other is the protective stop; the stretch comes from previous days' volatility (no exact formula in the summaries); other write-ups use an ATR-multiple stop, the far side or midpoint of a 15-60 minute opening range, and targets of one or two range heights. (pooled) [Source](https://nexusfi.com/a/strategies/opening-range-breakout); [Source](https://oxfordstrat.com/trading-strategies/narrow-range/); [Source](https://bitsgap.com/academy/strategies/opening-range-breakout)
- NR7 = the smallest daily range of the last 7 sessions; an ORB the day after an NR7 is described as much higher probability; NR4 needs only a range smaller than the previous 3 days. [Source](https://oxfordstrat.com/trading-strategies/narrow-range/)

**P11. Larry Connors: RSI-2** [T]
- Long when price is above the 200-period MA and RSI(2) is oversold (Connors' thresholds 5/95; some use 10/90); exit when price closes above the 5-period MA; shorts mirror; Connors reportedly used no stops. [Source](https://chartschool.stockcharts.com/table-of-contents/trading-strategies-and-models/trading-strategies/rsi-2); [Source](https://algotr.substack.com/p/this-simple-mean-reversion-strategy)
- These are daily-bar rules; an article titled "Day Trading Larry Connors RSI2 Mean-Reversion Strategies" exists but its intraday rules were not in the summary. [Source](https://www.mql5.com/en/articles/17636)

**P12. John Carter: TTM Squeeze** [T]
- The squeeze is a compression of the Bollinger Bands inside the Keltner channel (from *Mastering the Trade*, ch. 11); a script author attributes to Carter: enter after at least 5 squeeze dots or on the first "fired" dot, exit on the second bar of the new histogram color; Barchart: Carter recommends selling when you have had two bars in the new color. [Source](https://www.barchart.com/education/technical-indicators/ttm_squeeze); [Source](https://in.tradingview.com/script/wIeRUlFZ/)
- A generic plan places the stop below the squeeze-range low (not Carter's own rule). [Source](https://therighttrader.com/learn/indicator-strategies/ttm-squeeze-trading-strategy)

### Inferences
- **P1, rating B.** 5-minute bars; bull trend = close > EMA20 and EMA20 rising for 10 bars; during a pullback, count a "High 1" when a bar's high exceeds the prior bar's high, then after at least one further lower high, the next such bar is the "High 2"; entry = buy stop 1 tick above the signal bar (the bar before the trigger); skip if the signal bar is a doji (body < 30% of range) before 10:30; stop = 1 tick below the signal bar; target = measured move equal to the prior leg (fallback 2R).
- **P2, rating B-minus.** Opening reversal: within the first 12 five-minute bars, price breaks the first 15-minute range by less than 0.5x its height and a reversal bar closes back inside; enter on a stop beyond the reversal bar; stop beyond the extreme; target = one opening-range height. Highly interpretive; treat as exploratory.
- **P3, rating B.** 2-minute bars with SMA20 and SMA200 (SMA200 needs 400 minutes, so prior-day bars are required). Long when SMA20 is rising, price is above both, and a bar that touched within 0.1% of SMA20 is followed by a green bar closing above the prior bar's high ("color change"); buy stop above that bar; stop = its low; target = prior pivot high at >= 1R, then breakeven and half off. No trades during 09:30-09:32.
- **P4, rating B.** Elephant bar = range >= 2x the 10-bar average range and body >= 70% of range; the next bar is narrow (range <= 50% of the elephant) and its low stays above the elephant's midpoint; buy stop above the narrow bar's high; stop below its low; target 1R, then breakeven and half off.
- **P5, rating A-minus (needs prior-day high/low).** After price trades below the prior-day low, buy stop at prior-day low + $0.01; stop = session low at the moment of entry; exit (mine): half at 2R, remainder at the close. Short mirror at the prior-day high. Record whether the "2+ day pullback" context held (needs 3 daily bars) but do not gate on it.
- **P6, rating B (intraday adaptation is mine).** 5-minute bars: ADX14 > 30 and above its value 3 bars ago; first bar to touch EMA20 since ADX crossed 30; buy stop above the prior bar's high; stop = pullback low; target = highest high of the 20 bars before the pullback. ADX needs about 30 bars to stabilize, so seed with the prior session.
- **P7, rating B.** 5-minute bars: slow stochastic %D(10) rising for 5+ bars; %K(7, smoothed 4) declines at least 3 bars toward %D and then turns up; buy stop above that bar's high; exit at 1R or after 5 bars (scalp).
- **P8, rating A-minus (needs prior-day OHLC).** If the prior day opened in the top 20% and closed in the bottom 20% of its range: after today trades below the prior-day low, buy stop at prior-day low; stop = today's low; exit at the close. Mirror for the short setup. On 17 Dec 2026 this only applies if 16 Dec met the 80-20 condition; otherwise report "setup not present".
- **P9, rating A-minus on daily data, B as an intraday analogue.** Daily version needs 20+ daily bars. Intraday analogue (mine, same logic ICT uses): sweep of a prior intraday swing or prior-day extreme followed by a reclaim = I1/I3/P5.
- **P10, rating A once the stretch is defined (needs 10 daily bars).** See UNVERIFIED RECALL for the formula. Buy stop at open + stretch, sell stop at open - stretch, one-cancels-into-stop, exit at the close; report the NR7/NR4 status of 16 Dec as context.
- **P11, rating B (adaptation).** 5-minute bars: close > SMA200 (needs about 3 prior sessions), RSI(2) < 10 -> buy at close; exit on the first close above SMA5 or at 15:59; no stop per Connors. Label clearly as an intraday transplant of a daily method.
- **P12, rating B.** 5-minute bars; see UNVERIFIED RECALL for standard parameters. Enter in the direction of the momentum histogram on the first bar the squeeze releases after >= 5 squeeze bars; exit after two consecutive bars of weakening histogram; stop beyond the squeeze range.
- Typical instruments and charts (partly my background knowledge, not sourced here): Brooks teaches on the 5-minute S&P futures chart; Velez on stocks with 2- and 5-minute charts; Redler on large-cap stocks and index ETFs with daily levels; Raschke, Crabel, Connors and Carter wrote their rules for futures and daily bars, so every intraday use of P6-P12 on SOXL is an adaptation.

### Gaps
- Velez "bull 180 / bear 180": only an index entry in a document was found, no definition. UNVERIFIED RECALL: a bearish bar immediately and fully erased by a bullish bar closing at or above the bearish bar's open; buy above the second bar's high with the stop under its low.
- John Carter's opening gap fade rules were not found (search blocked). UNVERIFIED RECALL: fade the gap toward the prior close as the target, with position/stop rules that depend on gap size and premarket volume; I do not remember the thresholds with confidence.
- Raschke "first cross" rule not found. UNVERIFIED RECALL for *Street Smarts* details: Holy Grail stop at the new swing low with exit at a retest of the prior swing high; 80-20 and Turtle Soup entries are stops placed a few ticks beyond the prior extreme; Turtle Soup requires the prior 20-day extreme to be at least 4 sessions old with the stop one tick beyond the day's extreme.
- Crabel's stretch formula not in any summary. UNVERIFIED RECALL: the 10-day average of the distance from each day's open to the nearer of that day's high or low.
- TTM Squeeze parameters not in any summary. UNVERIFIED RECALL: Bollinger(20, 2.0) inside Keltner(20, 1.5 ATR), with a linear-regression momentum histogram.
- Al Brooks "always-in", wedge and opening-reversal definitions could not be sourced beyond flashcards; no primary Brooks page was reached. Mark Minervini was not researched (not intraday).

---

## 5. "Smart money" schools: ICT (Inner Circle Trader) and simplified versions (TJR, Casper SMC)

### Takeaway
No ICT primary material was reachable; every rule comes from broker education pages or community scripts, which agree on one skeleton: liquidity sweep -> market-structure shift with displacement -> entry on the retrace into the fair value gap, stop beyond the sweep or the gap candle, target 2R or the opposite liquidity pool. The time-boxed versions (Silver Bullet 10:00-11:00 ET; Casper SMC's first-5-minute-candle rule in the first hour) are the most codable. These are taught on index futures and forex; applying them to SOXL is a direct transfer of bar logic only.

### Cited Findings

**I1. ICT Silver Bullet (10:00-11:00 ET)** [T]
- Sequence: a liquidity sweep of a swing high/low, then the first fair value gap that forms in the opposite direction is the entry zone. [Source](https://www.tradingview.com/script/bWCnYln2/)
- Entry: limit order at the edge of the gap as price returns into it; some wait for a market-structure shift first; one rule set takes the first 5-minute gap after a sweep between 10:00 and 11:00 ET and discards a gap formed after 11:00 or without a prior sweep. [Source](https://audacity.capital/trading-guides/ict-silver-bullet-strategy/); [Source](https://www.tmgm.com/en/academy/trading-academy/silver-bullet-strategy); [Source](https://traderssecondbrain.com/strategies/ict-silver-bullet-first-fvg-after-10am)
- Stop: most commonly beyond the candle that created the gap; alternative beyond the sweep swing (wider, hit less often). Target: the opposing liquidity pool or a fixed multiple, most often 2R. [Source](https://audacity.capital/trading-guides/ict-silver-bullet-strategy/)
- Other windows listed: 3:00-4:00 AM and 2:00-3:00 PM New York time. [Source](https://www.tradingview.com/ideas/ictsilverbullet)

**I2. ICT Judas Swing at the New York open** [T]
- For stocks: mark the high/low of 9:15-9:30 AM, then 9:30-9:45 AM is the window for the Judas move and the break of the "CISD" level; one script builds the range over the 15 minutes before the open and looks for a sweep with rejection back inside. [Source](https://www.tradingview.com/script/vT3NRUzp-ICT-Judas-Swing-Flux-Charts)
- Confirmation: a market-structure shift (price reverses and breaks a relevant short-term swing point); "a liquidity sweep without a market structure shift can easily become a continuation"; entry on the retrace into the FVG left by the displacement leg instead of chasing the reversal candle. [Source](https://www.tmgm.com/en/academy/trading-academy/judas-swing); [Source](https://www.equiti.com/sc-en/news/trading-ideas/judas-swing-ict-false-breakout-liquidity-sweep/)
- A dedicated script exists for "Judas Swing NY 9:30am + CHoCH + FVG". [Source](https://cn.tradingview.com/script/mRmLRVSW-ICT-Setup-03-TradingFinder-Judas-Swing-NY-9-30am-CHoCH-FVG)

**I3. ICT 2022 mentorship model (generic)** [T]
- Liquidity raid -> market-structure shift -> displacement -> FVG -> retracement -> entry; a structure break alone is not enough, the move must pass a displacement filter; one script's default window is 9:30-14:00 New York time and suggests 10:00-11:00 for the Silver Bullet hour. [Source](https://www.tradingview.com/script/Doc312Ae/)
- Another script: bullish shift = first close above the latest swing high after a low sweep; the shift has five bars to leave a three-candle gap; the first gap counts and its edge nearest to price is the entry; a setup is skipped if price already reached 1R, closed through the gap, or touched the stop. [Source](https://www.tradingview.com/script/YejmvDrr/)
- Mentorship notes list the index kill zone as 8:30-11:00 AM EST (AM session). [Source](https://www.scribd.com/document/686138475/ICT-Notes)

**I4. ICT Opening Range Gap (prior close to 9:30 open)** [T]
- The gap is measured between the prior session close (4:14 or 4:16 PM ET for futures, depending on the script) and the 9:30 open; a script author attributes to ICT a 70% probability that price closes 50% or more of the opening range gap within the first 30 minutes of trading (not verified against ICT's own material). [Source](https://www.tradingview.com/script/gRgzwdXI/)

**I5. ICT first presented fair value gap after 9:30** [T]
- Definitions differ by script: the gap must form at 9:31 or later; or it is the first three-candle gap whose first candle opens at or after the session open and which forms within 30 minutes; one script disqualifies a gap whose creating candle fails to break the range of the preceding candles. [Source](https://in.tradingview.com/script/0bWY1jNF-CandelaCharts-1st-Presented-FVG); [Source](https://tradingview.com/script/K587gQPT-ICT-9-30am-First-FVG)

**I6. ICT Unicorn model** [T]
- Liquidity sweep, then a market-structure shift that turns the last opposing candle into a breaker block, then an FVG from the same displacement; the entry zone is the overlap of breaker and FVG; stop beyond the furthest extreme of the combined zone; target the identified liquidity. Definitions vary across scripts. [Source](https://www.tradingview.com/script/A9LMSD0g-Unicorn-Model/); [Source](https://cn.tradingview.com/script/LSZLk5vJ-ICT-Unicorn-Model-Kodexius)

**I7. ICT Power of Three (accumulation, manipulation, distribution)** [T]
- Three phases: a tight range, a sweep beyond it, then the real move usually opposite the sweep; session mapping varies (Asia / London "Judas" / New York, or fixed EST windows); entry is taken after the manipulation, on displacement or its FVG. [Source](https://www.tradingview.com/chart/GBPUSD/mg59WVBp-What-Is-ICT-PO3-and-How-Do-Traders-Use-It/); [Source](https://www.tradingview.com/script/byzJqthj-ICT-Power-Of-Three-Flux-Charts/)

**I8. TJR: sweep -> break of structure -> FVG** [T]
- "Sweep -> BOS -> FVG": a liquidity pool is raided (previous day/week high or low, session highs/lows, equal highs/lows), structure shifts, price returns to an FVG for entry. [Source](https://in.tradingview.com/script/xXrbltSH-TJR-v4-Strategy/)
- Playbook: demand a fast break of microstructure in the opposite direction within 1-5 minutes of the sweep, enter on the first clean retrace to the displacement origin, stop beyond the sweep extreme, invalid if price revisits and accepts beyond the stop. [Source](https://www.forex.in.rs/tjr-trader-strategy)
- A coded Asia-sweep variant: a strong candle (body > half an ATR) closes past the last 8-bar swing within 40 bars of the sweep; entry zone = order block or FVG; the vendor's backtest is promotional. [Source](https://blog.pickmytrade.trade/tjr-trading-strategy-asia-sweep-backtest/)

**I9. Casper SMC: first 5-minute candle + 1-minute FVG ("First Candle Rule")** [T]
- Video summary: after nine years he trades only the first 5-minute candle's high/low as the day's levels, entering on gap formations and engulfing patterns on the 1-minute chart with a fixed 3:1 reward-to-risk. [Source](https://recapio.com/digest/after-9-years-of-trading-here-s-what-works-by-casper-smc)
- Community script "Three-Step 9:30 Range Scalping": capture the high/low of 9:30-9:35; require a fair value gap and a body close outside the range; enter on the close of the third bar; stop at bar 2's extreme; take profit at 2R. [Source](https://in.tradingview.com/script/uX2xBOFa-Three-Step-9-30-Range-Scalping)
- 1-minute version: FVG + any of the 3 FVG candles closes outside the range; trap and reversal variants; first hour only; always 2:1. [Source](https://tr.tradingview.com/script/YyIeQ75b-Caspers-Super-Simple-Proven-Strategy)
- 5-minute variant with retest: after the breakout a candle wicks back below the range high with its body staying outside. [Source](https://www.tradingview.com/script/muLbjEdA-Casper-SMC-5m-ORB-Retest/)
- Another rule set: mark the first 5-minute candle; on the 1-minute chart confirm the break with an FVG and enter on an engulfing candle over the retest; 3R. [Source](https://traderssecondbrain.com/strategies/1-minute-opening-range-fvg-engulfing-retest)
- Conflict: scripts use 2R, the video summary says 3:1; one script uses the first 30 minutes instead of the first 5-minute candle. [Source](https://tw.tradingview.com/script/95ANcJKU-First-Candle-Rule-Casper-SMC)

### Inferences
- **Typical instruments and charts:** index futures (NQ/ES) and forex on 1- to 5-minute charts; none of the sources tests these models on a leveraged ETF.
- **Liquidity levels for SOXL (mine):** prior-day high/low, premarket high/low, 09:30-10:00 high/low, and intraday pivots (k = 5 on 1-minute bars).
- **I1, rating B+.** Window 10:00-10:59. A 1-minute bar sweeps one of the levels above (G11); the first opposite-direction FVG (G8) printed on 1-minute bars inside the window is the zone; limit entry at the zone's near edge; stop variant 1 = beyond the high/low of the 3-bar FVG pattern, variant 2 = beyond the sweep extreme; target 2R; cancel unfilled orders at 11:00; one trade per day. Also run on 5-minute bars as in the Trader's Second Brain rule.
- **I2, rating B (needs 09:15-09:29 premarket bars).** Range = 09:15-09:29 high/low; between 09:30 and 09:45 price sweeps one side and closes back inside; require MSS (G10) on 1-minute bars; entry = limit at the FVG left by the reversal leg; stop = sweep extreme; target = opposite side of the range, then 2R. Without premarket bars, substitute the first 5-minute range and say so.
- **I3, rating B.** Same engine as I1 without the 10:00 box: window 09:30-14:00; sweep -> first close beyond the latest opposing pivot -> FVG must appear within 5 bars -> limit at near edge -> stop beyond the sweep -> target 2R; skip if price reached 1R before the fill.
- **I4, rating B.** The source gives a tendency, not an entry. Test as a statistic (did SOXL retrace 50% of its opening gap by 10:00?) and, separately, as a trade: enter at the 09:30 open toward the gap midpoint, target = midpoint, stop = 1x gap size beyond the open, time stop 10:00. The stop and time stop are mine.
- **I5, rating B-minus.** Record the first 1-minute FVG from 09:31-10:00; trade idea (mine): limit entry on the first return into the gap in the gap's direction, stop beyond the gap's far edge, target 2R.
- **I6, rating B-minus; I7, rating C (framework, no trigger).** I6 can be coded as I3 plus the requirement that the FVG overlaps the body of the last opposing candle before the displacement.
- **I8, rating B.** I3 with the extra constraint that the BOS occurs within 5 one-minute bars of the sweep.
- **I9, rating A-minus (following the scripts).** Range = 09:30-09:34 high/low. On 1-minute bars from 09:35 to 10:30: a bullish FVG (bars 1-2-3) where bar 3 closes above the range high -> buy at bar 3's close; stop = bar 2's low; target = 2R (run 3R as the video variant). Mirror for shorts. One trade per direction.

### Gaps
- No ICT primary source (YouTube mentorship) was reachable; all thresholds (displacement size, swing definition, which liquidity counts) are script-author choices and differ across scripts.
- "The 9:30-9:45 opening range sweep" as a named TJR rule was not found; TJR's take-profit rule was not found.
- ICT order-block entry rules and the turtle-soup (ICT variant) entry were not separately sourced.
- No independently verified performance figures; the 70% opening-range-gap statistic is a script author's attribution.

---

## 6. Other widely viewed educators (Hougaard, Ripster, Brian Shannon, first-candle and ORB break-and-retest channels, and names not found)

### Takeaway
Outside the big schools, the rules that could actually be sourced are variants of one idea: mark an opening range (first 5-minute candle, first 15 minutes, second 15-minute bar, or the premarket range), then trade the break, the break-and-retest, or the failed break, with a stop at the range midpoint or far side and a fixed 1R-3R target. For about half of the named channels (Thomas Wade, TraderNick, Marco Trades, Rayner Teo, The Trading Channel, TraderTV Live/Jdun, Day Trading Addict, MoneyZG, Umar Ashraf's exact rule) no rule text was found.

### Cited Findings

**O1. Tom Hougaard: School Run (index method; transfers to a stock chart by bar logic)** [T]
- A breakout method on the DAX 15-minute chart: the second 15-minute candle after the open is the "School Run bar"; buy above its high or sell short below its low. (pooled) [Source](https://gist.ly/youtube-summarizer/mastering-the-dax-school-run-strategy-key-insights-updates); [Source](https://www.cmcmarkets.com/en-gb/opto/the-definitive-guide-to-trading-indices-with-tom-hougaard)
- Refinement: if the School Run bar forms entirely inside the overnight range (midnight to about 6:00 UK time), treat a breakout with skepticism and fade it instead. [Source](https://gist.ly/youtube-summarizer/mastering-the-dax-school-run-strategy-key-insights-updates)
- An "aggressive school run" and an "Advanced School Run" document exist (no rule text retrieved). [Source](https://www.scribd.com/document/690993408/Advanced-School-Run-Strategy)

**O2. Tom Hougaard: pre-open range breakout for the Dow open** [T]
- Observe the Dow pre-market from 13:30 to 14:29 UK time (8:30-9:29 ET), mark the high and low of those 59 minutes, place a buy order at the high; a forum user reported the rule as written did not work on the DAX and did better after moving the window to the open and adding a 5-minute directional filter. [Source](https://www.prorealcode.com/topic/breakout-strategy-for-the-dax-and-dow-open-trader-tom-2/)

**O3. "First Candle Rule" / first 5-minute candle break and retest (generic; Umar Ashraf attribution NOT confirmed)** [T]
- Mark the high and low of the first 5-minute candle (9:30-9:35); wait for a 5-minute candle to close completely outside the range, then a retest of the broken level without a close back inside; some versions execute on the 1-minute chart. Stop: range midpoint, or the first bar's low (longs) / high (shorts). Target: fixed 2:1. [Source](https://coconote.app/notes/6ffec81f-9d19-4c48-850e-134e01b7ff84); [Source](https://traderssecondbrain.com/strategies/first-5-minute-candle-break-retest-5-minute)
- The only page naming Umar Ashraf describes his risk-first planning, not this setup. [Source](https://www.forex.in.rs/edge-building-habits)

**O4. 15-minute ORB -> 5-minute close -> 1-minute retest (break-and-retest playbook)** [T]
- Mark the first 15-minute candle's high/low; on the 5-minute chart price must close above/below the range; on the 1-minute chart wait for a retest of the breakout level and enter on a confirming candle close; stop just beyond the invalidation point; first target the prior high/low. [Source](https://www.tradezella.com/playbooks/break-retest-playbook)
- Simple version: long on a break above the range, short below, stop on the other side of the range, target 1.5R. [Source](https://traderssecondbrain.com/strategies/15-minute-opening-range-breakout-nasdaq)

**O5. NQ/MNQ opening-range scripts popular with futures channels (futures; bar logic transfers)** [T]
- One script: range = first three 5-minute candles; enter on the first 5-minute close outside; stop at the range midpoint plus a few points; target 2R. Another: range 9:30-9:45, stop beyond the opposite side, target 1R. A retest version enters on the close of the retest candle and only when ES agrees with the direction; its target is smaller than its stop so it needs a high win rate. (pooled across community NQ/MNQ scripts; which script holds which rule is not certain, and several are closed-source) [Source](https://www.tradingview.com/script/alOnu5WR/); [Source](https://www.tradingview.com/script/IiKSCwyD/); [Source](https://www.tradingview.com/script/RMpC1oXB-Opening-Range-Breakout-NQ-Dynamic-Risk); [Source](https://de.tradingview.com/script/6HYQYnFl-15-Min-ORB-Real-Version-MNQ/)

**O6. Premarket range break + retest** [T]
- Use the premarket range as reference; wait for the first candle to close above the premarket high and enter only after a confirmation retest. [Source](https://cn.tradingview.com/scripts/premarketlow)
- A forum example uses a premarket-high breakout with a stop below VWAP and a 10:30 confirmation. [Source](https://forums.babypips.com/t/premarket-range-break-10-30-confirmation-strategy/1282095)

**O7. Ripster EMA clouds (10-minute chart)** [T]
- The 5-12 (or 5-13) EMA cloud acts as a fluid trendline for day trades; price above/below the 34-50 EMA cloud confirms bullish/bearish bias on any timeframe; the 8-9 cloud can be used for pullback levels; the system is used on the 10-minute chart for day trading. No explicit entry, stop or exit rules were found. [Source](https://www.tradingview.com/script/7LPOiiMN-Ripster-EMA-Clouds/)

**O8. Brian Shannon: 5-day moving average on intraday charts + anchored VWAP** [P + T]
- A stock below a declining 5-day moving average is not a long candidate; a stock above an advancing 5-day MA is not a short candidate; anchored VWAP refines entries and risk. (Shannon's own site; which of two posts is not identified in the summary) [Source](https://alphatrends.net/?p=660714); [Source](https://alphatrends.net/?p=623155)
- Intraday equivalents of the 5-day MA: 195 periods on 10-minute bars, 390 on 5-minute, 975 on 2-minute, 1950 on 1-minute. [Source](https://www.tradingview.com/script/xp1jCARi-5-Day-Moving-Average-Intraday-LevelUp/)
- Worked example (Dec 2025, Nvidia): once price retests an anchored VWAP level, drop to a 2-minute chart and wait for a market-structure break to confirm entry. [Source](https://www.fxreplay.com/strategies/nvidia-anchored-vwap-strategy)

**O9. Riley Coleman (partial)** [T]
- Auto-caption transcript of "7 Year Trading Strategy in 58 Seconds": on S&P 500 futures, wait 30 minutes after the open and see whether price has made a big move in one direction (the rest of the rule was not in the summary). [Source](https://tubescript.cc/transcript/8uIGzzic7UE)

**O10. Generic engulfing / EMA-pullback scalps seen on YouTube-style rule sites** [T]
- A 200-EMA engulfing strategy places the stop at twice the entry candle's length with a 2:1 target. [Source](https://traderssecondbrain.com/strategies/engulfing-200-ema-rsi-twice-candle-stop)
- EMA pullback scalp: a shallow dip into the 9/20 EMA zone in a strong intraday trend on the 3- or 5-minute chart. [Source](https://www.kotakneo.com/stockshaala/scalping-trading-strategies/ema-pullback-scalping/)
- Caution: one independent backtest of a 3-EMA pullback scalp reports it "loses everywhere we tried (12 markets)". [Source](https://traderssecondbrain.com/strategies/3-ema-pullback-1-minute-forex-scalp)

### Inferences
- **O1, rating A-minus (US adaptation is mine).** School Run bar = 09:45-09:59 fifteen-minute bar; buy stop above its high, sell stop below its low; stop = opposite side of the bar (not sourced); exit at 2R or the close. The overnight-range filter needs premarket data.
- **O2, rating A-minus (needs 08:30-09:29 premarket bars).** Buy stop at that range's high (mirror sell stop at the low is my addition); stop = range midpoint; exit at the close.
- **O3, rating A-minus.** Range = 09:30-09:34. Breakout = a 5-minute close outside. Retest = a later 1-minute bar touches the broken level without a 1-minute close back inside; enter at that bar's close; stop = range midpoint (variant: far side); target 2R; window to 11:00.
- **O4, rating A-minus.** Range = 09:30-09:44; trigger = 5-minute close outside; entry = close of the first 1-minute bar that tags the level and closes in the breakout direction; stop = far side of the range (variant: retest bar extreme); target 1.5R and 2R variants.
- **O5, rating A.** Both simple versions are fully specified except "a few points" (use 0). The ES-agreement filter maps to SOXX or QQQ direction for SOXL and needs a second symbol.
- **O6, rating A-minus (needs premarket high/low).** First 1-minute close above the premarket high, then entry on the first retest that holds; stop = below the retest low or VWAP; target 2R.
- **O7, rating B.** 10-minute bars: long bias while close > max(EMA34, EMA50); enter when a bar that dipped into the EMA5-EMA12 band closes back above EMA5; exit on a 10-minute close below EMA12. All triggers are mine; the source only describes roles of the clouds. EMA50 on 10-minute bars needs more than one session of data.
- **O8, rating B (needs 5 sessions of intraday data).** Longs only if price > SMA1950(1-minute) and that average is rising; anchor VWAPs at the prior day's open and at 09:30 today; after a touch of an anchored VWAP, enter on a 2-minute close above the most recent 2-minute pivot high; stop = retest low; target 2R.
- **O9, rating C as sourced** (rule incomplete). **O10, rating B**, low priority.
- Family view: O3, O4, O5, I9, A1-A3, P10, O1 are all opening-range rules that differ in (range length) x (trigger: touch, close, retest, FVG) x (stop: midpoint, far side, VWAP) x (target: 1R-3R, level, close). A parameter grid over those four dimensions covers most of what YouTube channels teach about the open.

### Gaps
- No rule text found for: Thomas Wade ("first 15 minutes"), TraderNick, Marco Trades, Rayner Teo, The Trading Channel, TraderTV Live / Jdun, Day Trading Addict (only a video title, "The Insane 1-5 Min Trading Strategy (Only 2 Hours a Day)", dated June 2026: [Source](https://www.pulse.bot/stock-trading/video/the-insane-1-5-min-trading-strategy-only-2-hours-a-day-7d8b1554-076f-4fc1-b7a8-27a3fdd3f1ff/)), MoneyZG, "The Moving Average", Scott Carney harmonics. I cannot confirm what these channels teach.
- Riley Coleman's "key level + 1-minute engulfing" rule was not found; only the 30-minute-wait fragment.
- Not searched because the budget ran out (UNVERIFIED RECALL of what they are, for the report writer's awareness only): Rob Smith's "The Strat" (bar types 1 inside / 2 directional / 3 outside; reversals such as 2-1-2 and 3-1-2 entered on the break of the prior bar with timeframe continuity), which would be testable on bars; Qullamaggie's opening-range-high entries (buy the break of the 1-, 5- or 60-minute opening-range high with the stop at the low of day), a swing entry executed intraday; Tim Bohen / Tim Sykes intraday patterns.
- Channel popularity (subscribers/views) not recorded for anyone.

---

## 7. Time-of-day rules given by these educators

### Takeaway
The sourced timing rules cluster into four codable filters: skip the first 1-5 minutes (Velez waits for the first 2-minute bar; general guides call the first 5 minutes erratic), do opening-drive setups before 09:45-10:00, do reversal/VWAP-cross scalps from 10:00, and stop most setups by 11:00-11:30 because of the lunch lull (resuming about 13:30-15:00). No sourced statement from Ross Cameron or Andrew Aziz on a hard stop time was found apart from Aziz's "no 9/20 after 11:00".

### Cited Findings
- (Note: the general time-of-day statements below were pooled from several trading-education guides; the URL on each bullet is the most likely page among those returned.)
- Oliver Velez waits until the first 2-minute candle is formed before trading the open. [Source](https://tradingsim.com/blog/how-oliver-velez-trades-the-open-like-a-boss-4-key-takeaways/)
- General guides: the opening minutes are "extremely erratic, filled with head fakes and false moves" and arguably the most volatile time of day; most advise staying out of the first 5 minutes. [Source](https://tradingsim.com/blog/first-hour-trading); [Source](https://www.daytrading.com/best-time-for-day-trading)
- A reversal time zone begins around 9:50 am and lasts about 20 minutes; the more volatile the preceding zone, the greater the chance the move extends into the 11 o'clock hour. No source describes a specific "10:00 reversal" rule. [Source](https://www.tradingsim.com/blog/day-trading-time-zones)
- Lunch lull: 11:30 AM-1:30 PM ET (choppy) in one source, 11:30 AM-2:00 PM in another; end times vary (1:30, 2:00, 2:15). [Source](https://chartswatcher.com/pages/blog/what-is-the-best-time-to-day-trade-7-key-windows-in-2025); [Source](https://luxalgo.com/blog/how-time-of-day-affects-trade-success)
- "Power hour" is used inconsistently: most sources mean 3:00-4:00 PM ET, one means 9:30-10:30 AM, another says it can start about 2:30 PM. [Source](https://sofi.com/learn/content/power-hour-stocks); [Source](https://www.investing.com/analysis/power-hours-the-top-times-to-trade-200422359)
- Bear Bull Traders: no 9/20 EMA trades after 11:00 ET; stocks in play usually hold or lose VWAP after the open and in the late morning. [Source](https://members.bearbulltraders.com/wp-content/uploads/2023/02/Strategy-9-20-Trade.pdf); [Source](https://bearbulltraders.com/wp-content/uploads/2018/01/Session-4.pdf)
- BBT has a deck titled "Andrew's secrets: trading the first 5 minutes" (title only). [Source](https://bearbulltraders.com/wp-content/uploads/pdfs/SW-Andrew%27s_secrets_trading_the_first_5_minutes.pdf)
- SMB windows: Gap Give and Go must trigger before 9:45; Hitchhiker must start forming before 9:59; Fashionably Late 10:00-10:45 and 10:46-1:30; RubberBand 10:00-10:45 and mid-day; Back$ide 10:00-10:45 and mid-day; Offsides Reversal skips the New York open and red-folder news. [Source](https://www.scribd.com/document/728219041/Gap-Give-and-Go-Cheat-Sheet); [Source](https://smbpowerpoints.s3.amazonaws.com/scalping_cheat_sheets_public/hitchhiker_scalp_cheat_sheet.pdf); [Source](https://www.smbtraining.com/blog/wp-content/uploads/2024/04/The-Fashionably-Late-Scalp-Cheat-Sheet.pdf); [Source](https://smbpowerpoints.s3.amazonaws.com/scalping_cheat_sheets_public/the_rubberband_scalp_cheat_sheet.pdf); [Source](https://www.fxreplay.com/strategies/smb-capital-offsides-scalping-strategy)
- ICT windows: Silver Bullet 10:00-11:00 (also 3:00-4:00 AM and 2:00-3:00 PM); index AM kill zone 8:30-11:00; Judas move 9:30-9:45. [Source](https://www.tradingview.com/ideas/ictsilverbullet); [Source](https://www.scribd.com/document/686138475/ICT-Notes); [Source](https://www.tradingview.com/script/vT3NRUzp-ICT-Judas-Swing-Flux-Charts)
- Casper SMC-style scripts trade only the first hour. [Source](https://tr.tradingview.com/script/YyIeQ75b-Caspers-Super-Simple-Proven-Strategy)
- Warrior's MACD scalp aims to finish inside a 30-minute window. [Source](https://www.warriortrading.com/in-depth-guide-to-my-macd-scalping-strategy-for-beginner-traders/)
- Riley Coleman fragment: wait 30 minutes after the open before judging direction. [Source](https://tubescript.cc/transcript/8uIGzzic7UE)
- Brooks-attributed statistic (via a community script): about 70% of days set the high or low by the end of the first hour. [Source](https://www.tradingview.com/script/O5iYj2EA/)
- A broker guide notes the first 15 minutes are the most volatile and unpredictable, which is why some traders wait for the 9:30-9:45 range before acting. [Source](https://www.equiti.com/sc-en/news/trading-ideas/opening-range-breakout-strategy/)

### Inferences
- Codable filters (mine): T1 "skip first N minutes" with N in {1, 2, 5, 15, 30}; T2 "morning only" = entries 09:30-11:00 (variant 11:30); T3 "no lunch" = no entries 11:30-13:30 (variant 14:00); T4 "10:00 turn" = test whether the 09:30-09:50 direction reversed during 09:50-10:10; T5 "power hour" = entries 15:00-15:59 only. Apply each as an overlay on every A/B-rated setup and report the change in results.
- Setups are naturally time-sorted: before 09:45 (S1, S2, A1-A3, I2, M1); 09:35-10:30 (S3, I9, O3-O5, O1); 10:00-11:00 (S5, S6, S7, I1); any time (M2-M6, S8, S9, S10, P1, P3-P7).
- One day of SOXL data can show which rules fired and how they did on that tape; it cannot rank the rules. A single session gives at most a handful of trades per setup, so "most accurate" should be reported as "worked on 17 Dec 2026", with the published multi-year results (A3, A4, A5) as the only evidence of persistence, and those are disputed by replications.

### Gaps
- No sourced quote from Ross Cameron on when he stops trading, and no sourced Aziz statement of "trade only 9:30-11:00"; the planned searches returned only general guides.
- No source for a specific "10:00 reversal" rule.
- Whether 17 Dec 2026 had scheduled macro news near 10:00 or 14:00 (relevant to the "skip red-folder news" filters) was not checked.

