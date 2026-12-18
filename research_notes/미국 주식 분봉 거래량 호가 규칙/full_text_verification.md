# Full-text verification: order-book imbalance, order flow and price impact (US equities, regular session)

> **Verification note (read first).** Unlike the four earlier notes files in this directory, every item under "Cited Findings" below was read in the **full text of the paper** (results sections, tables, figures), not in abstracts or search snippets. Full texts were obtained on 2026-12-18 as the arXiv PDFs served by arXiv's public bulk-data mirror (`storage.googleapis.com/arxiv-dataset`), converted with `pdftotext`; figures were rendered to images and read by eye. Links point to the arXiv abstract page of the **exact version read**. Journal versions were not opened and may differ in detail.
>
> **Conventions.**
> - **[CONTEMP]** = relationship inside the same time interval (cannot be traded on). **[PREDICTIVE]** = signal at time t versus price change after t.
> - **[NON-US: market]** = data are not US equities.
> - "(read from chart)" = value read by eye off a figure, approximate; not printed in the paper's text or tables.
> - "(my calculation)" = arithmetic I did from numbers in the paper; not a number printed in the paper.
> - Where this file and an earlier notes file disagree, this file reflects the paper's own text.
>
> Korean glossary for the writer: order flow imbalance (OFI) = 주문흐름 불균형(호가 잔량 변화 기준); queue imbalance = 최우선 호가 잔량 불균형; mid-price = 중간가; tick = 호가 단위; large-tick stock = 호가 단위가 상대적으로 큰(스프레드가 거의 항상 1틱인) 종목; price impact = 가격충격; metaorder = 분할 집행되는 하나의 큰 주문; out-of-sample = 표본 외; contemporaneous = 동시(같은 구간); reversal = 되돌림.

---

## 0. Corrections to earlier notes

Format: claim or status in the earlier notes → what the full text says. Details and table references are in the per-paper sections.

**A. Things the earlier notes got wrong, left conflicting, or could not label**

1. *Cont, Cucuringu & Zhang universe ("NASDAQ-100" vs "100 S&P 500 stocks", marked conflicting in `order_book_imbalance.md`)* → The paper uses "the top 100 components of S&P 500 index" by market capitalisation, with Nasdaq ITCH order-book data from LOBSTER, 2017-01-01 to 2019-12-31. It is **not** the Nasdaq-100 index (Section 2.1 of v4). See section 2.
2. *Cont, Cucuringu & Zhang time step ("10 seconds", marked unverified)* → Not cleanly resolvable. The first version (v1) says returns and OFIs are computed every 10 seconds (180 observations per 30-minute window). The final version (v4) says "every minute" yet prints the same R² values to two decimals (71.16, 64.64, 87.14, 83.83). The headline contemporaneous R² figures are therefore most likely 10-second results. Treat the time step of these figures as "10 seconds (v1) / stated as 1 minute (v4)". See section 2.
3. *Cont, Cucuringu & Zhang predictive result ("−19.07 and −17.62; units not confirmed")* → These are **out-of-sample R² in percent** from v1, Table 6 (own-stock best-level OFI −19.07%, own-stock integrated OFI −17.62%), for one-minute-ahead returns. The final version v4, Table 8, with a different lag set, reports −0.37 and −0.36 (unit not stated in that table's note). In both versions every model's out-of-sample R² for the next minute is **negative**. See section 2.
4. *Cont, Cucuringu & Zhang trading profit and cost treatment ("not obtained")* → v4 Table 11 gives annualised PnL 0.21 (own OFI) to 0.43 (cross-asset OFI); the paper states "the strategy ignores trading costs, as this is not the focus of our paper." See section 2.
5. *Xu, Gould & Howison sample period ("3 March to 19 May 2008" vs 2016, marked conflicting)* → The paper's own sample is 4 January 2016 to 30 December 2016 (six Nasdaq stocks). The 2008 dates belong to a different paper it reviews (Eisler et al. 2012). The secondary-site claim of an improvement of "about 10–15 percentage points of out-of-sample R²" **is not in the paper**; the paper reports reductions in out-of-sample RMSE. See section 5.
6. *arXiv 1707.01167 ("next 2 mid-price changes"; market/sample not verified as US)* → Confirmed and it **is US data**: Nasdaq TotalView-ITCH, 2 January to 31 March 2015, large-tick stocks (MSFT and INTC shown). See section 6.
7. *Lipton, Pesavento & Sotiropoulos (wording unconfirmed; market not verified)* → Wording confirmed, but the data are **one London-listed stock** (Vodafone, VOD.L, first quarter of 2012), not US equities. See section 6.
8. *DeepLOB and "FI-2010" results presented next to US studies* → FI-2010 is Nasdaq Nordic (Helsinki) data and the large-sample test is the London Stock Exchange. Neither is US. The Setup 1 figures flagged as "garbled/unverified" are confirmed as printed (F1 77.66 / 74.96 / 76.58). See section 7.
9. *Sato & Kanazawa, Tóth et al., Bouchaud et al. 2004* → All three are non-US (Tokyo; London; Paris). The earlier notes already flag most of this; confirmed here with samples. See sections 9 and 10.

**B. Things marked "unverified" in the earlier notes that the full text confirms**

10. *Cont, Kukanov & Stoikov sample details (April 2010, 50 randomly chosen S&P 500 stocks, 10-second intervals, half-hour windows, depth exponent about 1, impact at the open about 5 times that at the close)* → All confirmed (Sections 3.1 to 3.3, Tables 1 to 3). R² 65% (OFI) versus 32% (trade imbalance) confirmed (Tables 2 and 4). See section 1.
11. *Cont, Cucuringu & Zhang in-sample R² 87.14 and "about 71" (from a blog)* → Confirmed: 87.14 (integrated OFI) and 71.16 (best-level OFI), v4 Table 3. Out-of-sample 83.83 and 64.64 confirmed, v4 Table 5.
12. *Gould & Bonart (2014 sample year from a secondary source; 50–60% / 10–30% and 20–30% / 2–6%)* → Confirmed: 10 Nasdaq stocks, all 252 trading days of 2014; the percentage improvements are verbatim from the paper. See section 3.
13. *DeepLOB Setup 2 figures (84.47 / 83.40, 74.85 / 72.82, 80.51 / 80.35)* → Confirmed, Table II.
14. *Bouchaud, Gefen, Potters & Wyart (France Telecom sign-autocorrelation exponent about 0.2; "0.4" possibly the impact-decay exponent)* → Confirmed: γ about 1/5 (fit 0.24) for France Telecom; the 0.4 (fit 0.42) is the decay exponent of the impact kernel. See section 9.
15. *Bucci, Benzaquen, Lillo & Bouchaud (2/3 at end of day, 4/5 next day, about 1/2 of end-of-day impact after about 50 days, more than 8 million metaorders)* → Confirmed. New from the full text: an explicit intraday decay curve, and the authors' own statement that a fit with zero permanent impact cannot be excluded. See section 4.
16. *Brokmann et al. (recollection unverified)* → Confirmed in substance: after removing the traders' own prediction signal and correlated trades, impact "decays to a very small value beyond 10 days or so". See section 4.
17. *Ratliff-Crain et al. (cited in `intraday_bar_patterns.md`)* → Confirmed as cited. Addition: the lag-1 autocorrelation of 1-minute returns is negative for the Dow 30 stocks, but those returns are computed from last trade prices, so bid-ask bounce is included. See section 11.
18. *Gould & Bonart and arXiv 1707.01167 as cited in `tradability_practical_evidence.md` (line 29)* → Both statements match the papers.

**C. Things the earlier notes could not obtain and that are now filled in**

19. *Briola, Bartolucci & Aste horizons, MCC and probability of a correct transaction* → Obtained; see section 8. Key point: horizons are 10, 50 and 100 order-book updates, which is under 1 second to roughly 10 seconds or a little more; none reaches one minute.
20. *Sirignano & Cont sample window, target and accuracy* → Target is the direction of the **next mid-price move** (average interval 1.7 seconds), Nasdaq, January 2014 to March 2017. The text gives only relative accuracy gains; absolute accuracy appears only in a histogram. No trading or cost analysis exists in the paper. See section 8.
21. *"No intraday minute-level decay curve for impact" (gap in `trade_volume_price_impact.md`)* → Partly filled: Bucci et al. give a same-day decay curve, but in **volume time**, not minutes. See section 4.
22. *"2018–2023 SPY preprint"* → It is Vlasiuk & Smirnov, arXiv 2511.06177 (as `trade_volume_price_impact.md` already says). Its conditioning signal is a past **price** move, not order flow or volume, and it reports standardized responses without basis-point sizes or cost analysis. See section 11.

**D. Still unverified**

23. *Baule, Schlie & Zhou (2025), CESA Working Paper 14* → Not on arXiv; the host was not reachable from this session. **Full text not reachable.** Every figure attributed to it in `trade_volume_price_impact.md` (reversal strongest near 15 minutes, continuation below 1 minute in the first 30 minutes, and so on) remains snippet-level and unverified.
24. *Kolm, Turiel & Westray (deep order flow imbalance) and Aït-Sahalia, Fan, Xue & Zhou (high-frequency predictability)* → SSRN/NBER only. **Full text not reachable.** Not verified here.

---

## Bottom line for the end question (synthesis of the sections below)

"When buy-side order flow dominates, does the price keep rising in the following 1-minute bars, and for how long?"

- **Within the same interval the link is very strong; this is not a forecast.** In US large caps, net buying pressure at the best quotes explains about 65% of the variance of the price change over the same 10 seconds (section 1) and 64–84% out-of-sample when the model is given the same interval's order flow (section 2). These are [CONTEMP] results.
- **For the next minute, the one direct full-text test on US stocks found no usable statistical predictability.** For the 100 largest S&P 500 stocks (2017–2019), regressions of the next 1-minute return on the stock's own lagged order flow imbalance have negative out-of-sample R² in every specification (section 2).
- **A weak average drift does exist, peaks at 2–3 minutes, and is gone by about 12 minutes.** The first version of the same paper (appendix later dropped) shows that buying after a minute with positive OFI and selling after a negative one earns on average about 0.25 basis points after 1 minute, about 0.3 basis points after 2–3 minutes (read from chart), stays positive to about 12 minutes and turns slightly negative after that, all before any cost (section 2). For scale, the standard deviation of a 1-minute return in that sample is 4.81 basis points and the average quoted spread of AAPL in 2019 was 0.99 basis points (sections 2 and 8).
- **Order-book (queue) imbalance predicts only the next one or two price ticks**, strongly for large-tick stocks (out-of-sample AUC 0.75–0.81) and weakly for small-tick, high-priced stocks (AUC 0.58–0.64). The expected move is smaller than the spread (sections 3 and 6). Deep-learning studies on Nasdaq find order-book predictability lasting "from a few milliseconds to nearly half a second" (section 8).
- **Order flow itself is persistent, but prices are not**, because the price impact of each trade decays; on NYSE stocks in 2005 the average gain of a market order after paying the half-spread was "zero within error bars" (section 9).
- **Large institutional orders do push prices for hours, and the push partly reverses**: by the close about 2/3 of the peak impact remains, and the decay continues for weeks (section 4). This is a statement about the trader's own impact, not about a signal an outsider can observe in 1-minute bars.

---

## 1. Cont, Kukanov & Stoikov — "The price impact of order book events" (arXiv 1011.6402v3, March 2011; published in J. Financial Econometrics 2014)

Market: **US** (S&P 500 constituents; consolidated NBBO quotes). All results **[CONTEMP]**.

### Takeaway
Over 10-second intervals, the imbalance between buying and selling pressure at the best bid and ask (OFI) explains on average 65% of the price change in the same interval, about twice what signed trade volume explains (32%). The paper never tests whether OFI predicts a later interval.

### Cited Findings
- **Sample.** One calendar month, April 2010 (21 trading days); 50 stocks "selected by a random number generator from the S&P 500 constituents"; TAQ consolidated quotes and trades; national best bid and offer only (level 1); 09:30–16:00 (Section 3.1, Table 1) — [arXiv 1011.6402v3](https://arxiv.org/abs/1011.6402v3)
- **Time step and estimation.** Price changes and OFI are computed over Δt = 10 seconds; regressions are run separately in each half-hour window (273 windows per stock, about 180 observations each) (Section 3.1) — [arXiv 1011.6402v3](https://arxiv.org/abs/1011.6402v3)
- **[CONTEMP] Explanatory power.** Average R² of the regression of the 10-second mid-price change on the same interval's OFI is 65%; the slope is statistically significant in 97% of the half-hour samples (Table 2). The same regression on trade imbalance (signed volume) gives 32%; both together 67%; trade imbalance stays significant in only 31% of samples once OFI is included (Table 4) — [arXiv 1011.6402v3](https://arxiv.org/abs/1011.6402v3)
- **[CONTEMP] Range across stocks.** R² runs from 35% (CME) to 79% (BAC) (Table 2). Adding a quadratic term raises average R² only from 65% to 68% (Section 3.2) — [arXiv 1011.6402v3](https://arxiv.org/abs/1011.6402v3)
- **[CONTEMP] Other time scales.** On a subsample of stocks the authors varied Δt from 10 quote updates (usually under half a second) to 10 minutes: "The fit of our model generally increases with ∆t, but the rest of the results stays the same." No table of R² by interval length is printed (Section 3.2) — [arXiv 1011.6402v3](https://arxiv.org/abs/1011.6402v3)
- **[CONTEMP] Depth.** The impact coefficient is inversely proportional to average depth at the best quotes: β = c / AD^λ with average estimates λ = 0.98 and c = 0.45; λ = 1 is not rejected for 35 of the 50 stocks (Table 3) — [arXiv 1011.6402v3](https://arxiv.org/abs/1011.6402v3)
- **[CONTEMP] Time of day.** "Near the market open, depth is two times lower than it is on average… the price impact coefficient is two times higher near the market open than on average. Moreover, price impact is five times higher at the market open compared to the market close." (Section 3.3, Figure 5) — [arXiv 1011.6402v3](https://arxiv.org/abs/1011.6402v3)
- **[CONTEMP] Volume versus price change.** Regressing the absolute price change on the absolute OFI gives R² 58%; on traded volume raised to a fitted power, 23%; the fitted power averages 0.18; volume becomes insignificant once OFI is included (Section 4.2, Table 5) — [arXiv 1011.6402v3](https://arxiv.org/abs/1011.6402v3)
- **Autocorrelation remark.** "In our data the autocorrelations at a timescale of 10 seconds are small and quickly vanish" for both price changes and OFI (Section 3.2, Figure 1) — [arXiv 1011.6402v3](https://arxiv.org/abs/1011.6402v3)

### Inferences
- Because 10-second OFI and 10-second price changes each have small autocorrelation, a strong same-interval link does not imply that this interval's OFI forecasts the next interval's price change. The paper itself draws no predictive conclusion.
- The volume result matters for chart readers: in this sample, how much was traded in an interval says far less about the size of the price move than the imbalance of quote-level buying and selling pressure does, and nothing extra once that imbalance is known.

### Gaps
- No lagged (predictive) regression of any kind appears in the paper (a search of the text for "predict", "lag", "forecast" finds none in the results).
- No R² values by interval length are tabulated; "R² rises with the interval" is supported only by the one sentence quoted above.
- Sample is a single month in 2010.

---

## 2. Cont, Cucuringu & Zhang — "Cross-Impact of Order Flow Imbalance in Equity Markets" (arXiv 2112.13213; v4 of June 2023 and v1 of December 2021)

Market: **US** (Nasdaq order book for the 100 largest S&P 500 stocks). Contains both [CONTEMP] and [PREDICTIVE] results; this is the most direct full-text evidence found for the end question.

### Takeaway
With the same interval's order flow, a model explains 64–84% of the price change out of sample. With only past order flow, the forecast of the next 1-minute return has negative out-of-sample R² in every specification. A small average drift after one-sided order flow is visible in trading simulations that ignore costs; it is largest in the first 1 to 3 minutes and gone within roughly 10 to 30 minutes.

### Cited Findings

**Sample and set-up**
- Nasdaq ITCH data from LOBSTER; "top 100 components of S&P 500 index" by market capitalisation as of 2019-12-31; 2017-01-01 to 2019-12-31; top 10 book levels; the first and last 30 minutes of the session are excluded (windows 10:00–15:30) (v4 Section 2.1) — [arXiv 2112.13213v4](https://arxiv.org/abs/2112.13213v4)
- "Integrated OFI" is the first principal component of the OFIs at the 10 best levels; it explains 89.06% of their variance (v4 Table 2). The standard deviation of 1-minute returns in the sample is 4.81 basis points (v4 Table 1) — [arXiv 2112.13213v4](https://arxiv.org/abs/2112.13213v4)

**[CONTEMP] Same-interval explanatory power**
- In-sample adjusted R² (percent): own best-level OFI 71.16; with cross-asset OFIs added 73.87; own integrated OFI 87.14; with cross-asset terms 87.85 (v4 Table 3) — [arXiv 2112.13213v4](https://arxiv.org/abs/2112.13213v4)
- Out-of-sample R² (percent): own best-level OFI 64.64; with cross-asset 66.03; own integrated OFI 83.83; with cross-asset 83.62 (v4 Table 5). "Out-of-sample" here means coefficients estimated on the previous 30 minutes and applied to the next window using that window's **own contemporaneous** OFI; it is not a forecast of returns — [arXiv 2112.13213v4](https://arxiv.org/abs/2112.13213v4)
- By number of book levels used, out-of-sample R² rises 64.64 (1 level), 75.81, 79.47, 81.13, 82.05, 82.65, 83.01, 83.16 (8 levels), then 83.15, 83.11 (v4 Table B.1) — [arXiv 2112.13213v4](https://arxiv.org/abs/2112.13213v4)
- By tick-size-to-price quartile (lowest to highest), out-of-sample R² for best-level OFI is 44.38 / 62.51 / 77.55 / 70.70 and for integrated OFI 68.14 / 84.58 / 88.14 / 89.86 (v4 Table 6) — [arXiv 2112.13213v4](https://arxiv.org/abs/2112.13213v4)
- **Time-step ambiguity.** v4 Section 3.2 says "returns and OFIs are computed for every minute". v1 says "data associated with returns and OFIs are computed for every 10 seconds, i.e. h = 10 seconds" giving "180 observations for each regression", and prints identical R² values (71.16, 73.87, 64.64, 66.03, 87.14, 87.85, 83.83, 83.62) — [arXiv 2112.13213v1](https://arxiv.org/abs/2112.13213v1); [arXiv 2112.13213v4](https://arxiv.org/abs/2112.13213v4)

**[PREDICTIVE] Forecasting the next 1-minute return**
- Set-up in v4: 1-minute returns; predictors are the OFIs (or returns) measured over the previous 1, 2, 3, 5, 10, 20 and 30 minutes (lag set L = {1, 2, 3, 5, 10, 20, 30}, Eqns 12–17); coefficients re-estimated on "data from the previous 30 minutes"; own-stock models by OLS, cross-asset models by LASSO (v4 Section 4.1) — [arXiv 2112.13213v4](https://arxiv.org/abs/2112.13213v4)
- Out-of-sample R² for one-minute-ahead returns, mean (standard deviation across stocks): own best-level OFI −0.37 (0.10); cross-asset best-level OFI −0.10 (0.05); own integrated OFI −0.36 (0.08); cross-asset integrated OFI −0.10 (0.05); own lagged returns −0.36 (0.11); cross-asset lagged returns −0.10 (0.05) (v4 Table 8). The note to this table does not state "in percentage points", unlike the notes to Tables 3 and 5 — [arXiv 2112.13213v4](https://arxiv.org/abs/2112.13213v4)
- v1 (three lags: t, t−1, t−2; same 30-minute rolling window) prints the units as percent: own best-level OFI in-sample adjusted R² 0.24%, out-of-sample −19.07%; cross-asset 12.24% and −11.98%; own integrated OFI 0.26% and −17.62%; cross-asset 12.19% and −11.81%; own lagged returns 0.38% and −36.62%; cross-asset lagged returns 13.66% and −11.19% (v1 Table 6) — [arXiv 2112.13213v1](https://arxiv.org/abs/2112.13213v1)
- By how frequently a stock's book updates, the out-of-sample R² stays negative in every quartile: own OFI −0.38 to −0.34, cross-asset −0.12 to −0.09 (v4 Table E.1) — [arXiv 2112.13213v4](https://arxiv.org/abs/2112.13213v4)

**[PREDICTIVE] Trading simulations (all before costs)**
- Strategy in v4: a forecast-implied portfolio that "only executes an order when the one-minute-ahead return forecast exceeds the bid-ask spread". Annualised PnL, mean (standard deviation): own best-level OFI 0.21 (0.12); cross-asset best-level OFI 0.43 (0.17); own integrated OFI 0.23; cross-asset integrated OFI 0.39; own lagged returns 0.23; cross-asset lagged returns 0.40 (v4 Table 11). Stated caveat: "the strategy ignores trading costs, as this is not the focus of our paper." — [arXiv 2112.13213v4](https://arxiv.org/abs/2112.13213v4)
- v1 expresses PnL in basis points per minute, also ignoring costs: forecast-implied strategy 0.19 (own best-level OFI), 0.99 (cross-asset OFI), 0.20 (own integrated), 0.92 (cross-asset integrated), −0.14 (own lagged returns), 0.88 (cross-asset lagged returns) (v1 Table 9) — [arXiv 2112.13213v1](https://arxiv.org/abs/2112.13213v1)
- **Longer horizons (v4 Section 4.3, Figure 10; forecast horizons 1, 2, 3, 5, 10, 20, 30 minutes).** Only the 1-minute values are printed; the rest are read from the chart: cross-asset OFI model 0.43 at 1 minute, about 0.25 at 2 minutes, about 0.21 at 5, about 0.20 at 10, about 0.15 at 20 and 30 minutes; own-OFI model 0.21 at 1 minute, about 0.15 at 2 to 10 minutes, about 0.16 at 20 and 30 minutes; the benchmark line ("S&P100 ETF") sits at roughly 0.13. At horizon f the models forecast the cumulative return over the next f minutes. The text: "superior forecasting ability arises from cross-asset terms at short horizons. However, the PnL of cross-asset models declines more quickly over longer horizons." The introduction summarises that cross-impact terms are informative "over a short horizon of up to several minutes, but their predictability decays quickly through time" — [arXiv 2112.13213v4](https://arxiv.org/abs/2112.13213v4)

**[PREDICTIVE] The simplest rule: follow the sign of the last minute's own OFI (v1 Appendix E; this appendix is not in v4)**
- Rule: "long a stock if its current OFI is positive, and short if the current OFI is negative, then hold for a specific period"; the PnL for holding period h is the sign of the 1-minute OFI times the cumulative return over the next h minutes, averaged over all minutes and stocks (v1 Appendix E, Eqn 29) — [arXiv 2112.13213v1](https://arxiv.org/abs/2112.13213v1)
- Result: "the OFI over a given bucket, attains the highest PnL over the following 2-3 minutes; this PnL remains positive for up to approx 12 minutes, beyond which the PnL becomes slightly negative." (v1 Appendix E, Figure 15) — [arXiv 2112.13213v1](https://arxiv.org/abs/2112.13213v1)
- Values on Figure 15, y-axis "average PnLs (in bps)" (read from chart): about 0.25 basis points at a 1-minute hold, peak about 0.31 at 2–3 minutes, about 0.15 at 5 minutes, about 0.05 at 10 minutes, zero at about 12–13 minutes, about −0.1 to −0.2 for holds of 25 to 60 minutes — [arXiv 2112.13213v1](https://arxiv.org/abs/2112.13213v1)
- A second approach at 10-second resolution (regression of the next 10-second return on many lags of own OFI, model updated daily): "in the first bucket after the creation of a specific OFI, on average, the price is increasing because the first coefficient is positive. However, after the first phase, the coefficients are mostly negative, implying prices are decreasing. Finally, the OFI loses its impact on price dynamics at around 55 minutes after its arrival." (v1 Appendix E, Figure 17) — [arXiv 2112.13213v1](https://arxiv.org/abs/2112.13213v1)

### Inferences
- The v4 lag set means each own-stock regression fits 7 slopes plus an intercept on about 30 one-minute observations. An out-of-sample R² near −0.37 (if a fraction) or the −19% of v1 is what heavy over-fitting of noise looks like; it says the true next-minute signal is too small to estimate from 30 minutes of data, not that the signal is exactly zero. This reading is mine; the paper does not put it that way.
- The appendix-E curve is cumulative. A peak at 2–3 minutes followed by decline means the average return in minutes 4 onward is slightly **negative**: the small continuation is followed by a partial give-back, fully reversed by about 12 minutes.
- Scale: a gross edge of about 0.25–0.3 basis points is roughly one-sixteenth of the 4.81 basis-point standard deviation of a single 1-minute return in the same sample (my calculation), and below even the tightest quoted spreads of the largest stocks (AAPL averaged 0.99 basis points in 2019, section 8). A trader who crosses the spread twice cannot capture it.
- The identical R² tables in v1 (10 seconds) and v4 (text says 1 minute) suggest the v4 sentence is an editing slip or that the tables were not re-run; the 1-minute robustness table (v4 Table D.1: out-of-sample R² 59.67 / 61.46 / 78.88 / 78.91) refers to how often the model is updated, not to the return interval.

### Gaps
- Unit of v4 Table 8 (fraction or percent) is not stated. Either way all values are negative.
- v4 does not report out-of-sample R² for horizons beyond 1 minute, only PnL.
- Appendix E exists only in the first working-paper version and was removed from later versions; it has no standard errors, and the values above are read from a chart.
- No transaction-cost-adjusted result anywhere in either version.
- Sample ends in 2019 and excludes the first and last 30 minutes of the session, the periods where other studies locate the strongest intraday effects.

---

## 3. Gould & Bonart — "Queue Imbalance as a One-Tick-Ahead Price Predictor in a Limit Order Book" (arXiv 1512.03492v1, December 2015)

Market: **US** (Nasdaq). **[PREDICTIVE]**, but only for the direction of the very next mid-price change.

### Takeaway
The imbalance between the sizes of the best bid and best ask queues predicts the direction of the next mid-price change well for low-priced, large-tick stocks and only slightly for high-priced, small-tick stocks. Nothing in the paper speaks to horizons beyond that single next change.

### Cited Findings
- **Sample.** LOBSTER (Nasdaq only); 10 stocks; all 252 trading days of 2014; 10:00–15:30. Large-tick group (price below $50): MSFT, INTC, MU, CSCO, ORCL, mean spread $0.012–0.015. Small-tick group (price above $100): GOOG, AMZN, TSLA, PCLN, NFLX, mean spread $0.195–1.111 (Section 4, Table 1) — [arXiv 1512.03492v1](https://arxiv.org/abs/1512.03492v1)
- **Design.** Queue imbalance I = (bid size − ask size) / (bid size + ask size) is sampled at a random moment between two consecutive mid-price changes; the target is the direction (not the size) of the next mid-price change; 100 random observations per stock-day, 25,200 points per stock; random 80/20 split into training and test data (Section 5) — [arXiv 1512.03492v1](https://arxiv.org/abs/1512.03492v1)
- **[PREDICTIVE] Probability of an up-move.** "when I is close to 1, the probability of an upward price move is about 0.8 to 0.9 for large-tick stocks, but only about 0.6 to 0.7 for small-tick stocks." Fitted logistic slopes: 2.03–2.73 for the large-tick stocks, 0.50–0.85 for the small-tick stocks (Table 2) — [arXiv 1512.03492v1](https://arxiv.org/abs/1512.03492v1)
- **[PREDICTIVE] Out-of-sample classification (area under the ROC curve; 0.5 = no skill).** MSFT 0.762, INTC 0.798, MU 0.752, CSCO 0.805, ORCL 0.770; GOOG 0.581, AMZN 0.642, TSLA 0.602, PCLN 0.583, NFLX 0.627 (Table 4) — [arXiv 1512.03492v1](https://arxiv.org/abs/1512.03492v1)
- **[PREDICTIVE] Stated improvement over a no-information benchmark.** Binary classification improves "by about 50–60% for large tick stocks and about 10–30% for small-tick stocks"; probabilistic classification "by about 20–30% for large-tick stocks and about 2–6% for small-tick stocks" (Introduction; Tables 4 and 5) — [arXiv 1512.03492v1](https://arxiv.org/abs/1512.03492v1)
- **Open question stated by the authors.** "does I provide useful information about the direction of price movements further into the future? If so, how does this predictive power diminish over time?" (Conclusions) — [arXiv 1512.03492v1](https://arxiv.org/abs/1512.03492v1)

### Inferences
- For large-tick stocks the spread is almost always one tick, so the mid-price changes only when one queue is emptied; a queue that is much shorter is simply closer to being emptied. The predicted move is therefore half a tick of mid-price, which is no larger than the half-spread a market order pays. The paper offers the queue-depletion explanation; the cost comparison is mine.
- The split between large-tick and small-tick stocks also appears in the same-interval R² results of sections 2 and 5 and the deep-learning results of section 8, so it is a consistent feature across four independent US samples.

### Gaps
- The paper does not report how long, in seconds, the "next mid-price change" takes, and contains no trading simulation and no costs.
- The train/test split is random rather than chronological.
- Requires live size at the best quotes; cannot be reconstructed from 1-minute bars.

---

## 4. Institutional order impact and its decay: Bucci, Benzaquen, Lillo & Bouchaud (arXiv 1901.05332v2 and 1811.05230v1); Brokmann et al. (arXiv 1407.3390v1)

Market: **US** for the two Bucci et al. papers (Russell 3000 stocks; ANcerno institutional trade data). Brokmann et al. is a multi-region proprietary sample.

### Takeaway
A large institutional order moves the price while it is being executed; once it stops, the move starts to fade immediately. By the close about two-thirds of the peak impact is left, about four-fifths of that is left one day later, and the decay continues for weeks. The authors do not rule out that the purely mechanical part disappears completely.

### Cited Findings
- **Sample.** ANcerno database; 880 trading days from January 2007 to June 2010; Russell 3000 stocks; about 8 million metaorders, about 5% of total market volume; a metaorder is one investor, one broker, one stock, one direction within one day (Section 2.1) — [arXiv 1901.05332v2](https://arxiv.org/abs/1901.05332v2)
- **Same day.** The ratio of start-to-close impact to start-to-end-of-execution impact averages 0.66 ± 0.04 across order-size bins (Section 3.1, Figure 1) — [arXiv 1901.05332v2](https://arxiv.org/abs/1901.05332v2)
- **Same-day decay curve.** The ratio falls continuously with z, the market volume traded after the order ends divided by the market volume traded while it was executing, and follows I(z) = (1+z)^(1−β) − z^(1−β) with β = 0.22. Over z from 0 to 2 it looks like a plateau near 2/3, but on a wider range it "leaves no doubt that impact is in fact decaying to smaller values" (Section 3.1, Figure 2) — [arXiv 1901.05332v2](https://arxiv.org/abs/1901.05332v2)
- **Next day.** Impact measured at the next day's close is 0.83 times the impact at the first day's close (regression); the authors summarise "around 4/5" (Section 3.2) — [arXiv 1901.05332v2](https://arxiv.org/abs/1901.05332v2)
- **Weeks.** After correcting for the fact that the same investors keep trading in the same direction (sign autocorrelation of metaorders decays over about 26 days), the remaining impact levels off at about 0.42 ± 0.01 of the end-of-first-day impact in the one-parameter fit, 0.39 ± 0.05 in a two-parameter fit; with a different functional form the estimate is "a zero asymptotic value I∞ = 0.0 ± 0.19". Abstract: impact converges after about 50 days to about 1/2 of the end-of-first-day value; introduction: about 1/3 of peak impact (Section 3.3, Figure 3) — [arXiv 1901.05332v2](https://arxiv.org/abs/1901.05332v2)
- **Size dependence (companion paper, same data).** Impact is approximately linear in order size for orders below about 0.1% of daily volume and close to a square-root law for orders between about 0.1% and 10% of daily volume; the crossover participation rate is estimated at about 3.15 × 10^−3 — [arXiv 1811.05230v1](https://arxiv.org/abs/1811.05230v1)
- **Brokmann, Sérié, Kockelkoren & Bouchaud (proprietary fund data, about 1.6 million metaorders in Europe, US, Japan and Australia; mixed markets).** After removing the effect of the fund's own prediction signals and of its correlated orders, impact "decays to a very small value beyond 10 days or so"; mechanical impact "appears to be fully transient" — [arXiv 1407.3390v1](https://arxiv.org/abs/1407.3390v1)

### Inferences
- Values of the same-day decay formula (my calculation from the printed formula and β = 0.22; these numbers are not printed in the paper): fraction of end-of-execution impact remaining is 0.91 after additional market volume equal to 10% of the volume traded during execution, 0.79 after 50%, 0.72 after 100%, 0.64 after 200%, 0.54 after 500%, 0.47 after 1,000%. In words: after a buying programme that took 30 minutes ends, about 72% of its price push remains once the market has traded another "30 minutes' worth" of volume, and about 64% after two such amounts.
- This is the best available answer to "how long does volume-driven price pressure last, and how much comes back": the pressure lasts as long as the buying programme continues, and reverses gradually, not abruptly, afterwards.
- It is a statement about known institutional orders. A chart reader sees only total volume and cannot tell when a programme starts or stops, so the result explains why heavy one-sided volume is followed by partial reversal on average but does not hand over a timing rule.

### Gaps
- The decay curve is in volume time. The paper gives no minute-by-minute curve.
- Sample period 2007–2010 includes the financial crisis.
- "Impact is not just volatility" (Bucci, Mastromatteo, Benzaquen & Bouchaud, [arXiv 1905.04569v1](https://arxiv.org/abs/1905.04569v1)) was opened but only its abstract and data statement were read; no figures are taken from it.

---

## 5. Xu, Gould & Howison — "Multi-Level Order-Flow Imbalance in a Limit Order Book" (arXiv 1907.06230v2, October 2019)

Market: **US** (Nasdaq). All results **[CONTEMP]**.

### Takeaway
Adding order-flow imbalance from deeper book levels improves the same-interval fit of price changes, much more for large-tick stocks than for small-tick stocks. The paper contains no predictive test.

### Cited Findings
- **Sample.** LOBSTER (Nasdaq); AMZN, TSLA, NFLX (small-tick) and ORCL, CSCO, MU (large-tick); 4 January 2016 to 30 December 2016; 10:00–15:30; 10-second intervals within 30-minute windows (Section 4) — [arXiv 1907.06230v2](https://arxiv.org/abs/1907.06230v2)
- **Mean spreads.** AMZN $0.367, TSLA $0.192, NFLX $0.040, ORCL $0.012, CSCO $0.011, MU $0.011 (Table 1) — [arXiv 1907.06230v2](https://arxiv.org/abs/1907.06230v2)
- **[CONTEMP] Out-of-sample error, best-level OFI versus 10-level model (Ridge), in ticks.** AMZN 9.72 → 8.05, TSLA 5.35 → 4.53, NFLX 2.03 → 1.41, ORCL 0.25 → 0.08, CSCO 0.19 → 0.05, MU 0.22 → 0.08 (Table 10). Stated summary: improvement "about 65–75% for large-tick stocks and about 15–30% for small-tick stocks" — [arXiv 1907.06230v2](https://arxiv.org/abs/1907.06230v2)
- **Not in the paper.** The paper reports RMSE reductions; it does not report an improvement of "10–15 percentage points of out-of-sample R²" — [arXiv 1907.06230v2](https://arxiv.org/abs/1907.06230v2)

### Inferences
- As in Cont, Cucuringu & Zhang, "out-of-sample" here means a model fitted on one window and applied to another using that window's own order flow. It measures how stable the same-interval link is, not forecasting skill.

### Gaps
- Six stocks, one year. No lagged regressions.

---

## 6. How far ahead queue imbalance reaches: Gonzalez & Schervish (arXiv 1707.01167v2) and Lipton, Pesavento & Sotiropoulos (arXiv 1312.0514v1)

### Takeaway
Two further papers agree with Gould & Bonart that queue imbalance forecasts only the next one or two price ticks and that the expected move is smaller than the spread. One is US data; the other is a single London stock.

### Cited Findings
- **Gonzalez & Schervish — US.** Nasdaq TotalView-ITCH, 2 January to 31 March 2015, large-tick stocks (results shown for MSFT and INTC), first and last 30 minutes excluded. **[PREDICTIVE]** "Imbalance has strong predictive power over exactly the next 2 mid-price changes and then it decays to almost 0 for later mid-price changes." — [arXiv 1707.01167v2](https://arxiv.org/abs/1707.01167v2)
- **Lipton, Pesavento & Sotiropoulos — [NON-US: London Stock Exchange].** One stock, Vodafone (VOD.L), all trading days of the first quarter of 2012. **[PREDICTIVE]** "The price change until the next tick is well approximated by a linear function of the imbalance and is typically well below the bid-ask spread, even for highly imbalanced order books. In other words, although book imbalance might be used as a predictor for the next price movement, it does not by itself offer an opportunity for a straightforward statistical arbitrage." Figure 1 caption: "the average price move can be up to a third of the spread in a highly imbalanced book." — [arXiv 1312.0514v1](https://arxiv.org/abs/1312.0514v1)

### Inferences
- "Next two mid-price changes" is event time. For the most active Nasdaq stocks the average time between price changes was 0.18 seconds (AAPL) to several seconds in 2019 (section 8), so this is a horizon of seconds, far inside a single 1-minute bar.

### Gaps
- Neither paper converts its horizon into clock time or tests a 1-minute horizon.

---

## 7. Zhang, Zohren & Roberts — "DeepLOB" (arXiv 1808.03668v6)

Market: **[NON-US: Nasdaq Nordic (Helsinki) for the FI-2010 benchmark; London Stock Exchange for the large test]**. **[PREDICTIVE]**; horizons counted in order-book events.

### Takeaway
The widely quoted DeepLOB accuracy figures come from five Finnish stocks over ten days in 2010 and from London stocks in 2017, at horizons of a few seconds up to about 20 seconds. The authors' own trading test uses mid-prices and no costs, which they call unrealistic for a stand-alone strategy.

### Cited Findings
- **FI-2010, Setup 1 (Table I).** Horizon 10 events: accuracy 78.91%, F1 77.66%; 50 events: 75.01% / 74.96%; 100 events: 76.66% / 76.58% — [arXiv 1808.03668v6](https://arxiv.org/abs/1808.03668v6)
- **FI-2010, Setup 2 (Table II).** 10 events: 84.47% / 83.40%; 20 events: 74.85% / 72.82%; 50 events: 80.51% / 80.35% — [arXiv 1808.03668v6](https://arxiv.org/abs/1808.03668v6)
- **London Stock Exchange (Table IV).** 3 January to 24 December 2017; five stocks (LLOY, BARC, TSCO, BT, VOD); mean time between events 0.192 seconds; three classes (up, flat, down). Accuracy 70.17% at 20 events, 63.93% at 50, 61.52% at 100; on five stocks never used in training 68.62% / 63.44% / 61.46% — [arXiv 1808.03668v6](https://arxiv.org/abs/1808.03668v6)
- **Trading test.** "we use mid-prices without transaction costs"; the authors add that this "is not a reasonable assumption for a standalone strategy" and that "it is difficult to design profitable fully aggressive strategies with such short holding periods" (Section on trading simulation) — [arXiv 1808.03668v6](https://arxiv.org/abs/1808.03668v6)

### Inferences
- At 0.192 seconds per event, 20 events is about 4 seconds and 100 events about 19 seconds (my calculation). Accuracy already falls from 70% to 62% across that range, so the figures say nothing favourable about a 1-minute horizon.
- Three-class accuracy with a large "flat" class is not comparable to a two-class up/down hit rate.

### Gaps
- No US data in this paper. No cost-adjusted profit.

---

## 8. US deep-learning order-book studies: Sirignano & Cont (arXiv 1803.06917v1); Briola, Bartolucci & Aste (arXiv 2403.09267v4); Lucchese, Pakkanen & Veraart (arXiv 2211.13777v3)

Market: **US** (Nasdaq) for all three. **[PREDICTIVE]**; horizons are the next price move or a fixed number of order-book updates.

### Takeaway
On Nasdaq stocks, order-book models do predict the direction of the very next price move better than chance, and the skill is concentrated in large-tick stocks. The horizon over which this holds is measured in milliseconds to seconds, and the authors of the most recent studies say explicitly that a high classification score does not translate into trades that can be executed.

### Cited Findings
- **Sirignano & Cont, sample and target.** About 1,000 Nasdaq stocks, order books reconstructed from Nasdaq Level III data with LOBSTER, 1 January 2014 to 31 March 2017; training on January 2014 to May 2015; tests on June–August 2015 and on January–March 2017; target is whether the **next mid-price move** is up or down; the average time step between price moves is 1.7 seconds (Sections 2 and 3) — [arXiv 1803.06917v1](https://arxiv.org/abs/1803.06917v1)
- **Sirignano & Cont, accuracy.** The text gives relative gains only: a stock-specific deep network beats a stock-specific linear model by "between 5% to 10% for most stocks", and a single universal model trained on all stocks improves on the stock-specific linear model "by around 10%". Absolute accuracy appears only in a histogram (Figure 4; read from chart): stock-specific linear models centred near 60–61%, the universal deep model centred near 68–70%. Models trained on 19 months beat those trained on 1, 3 and 6 months by 7.2%, 3.7% and 1.6% (Table 2) — [arXiv 1803.06917v1](https://arxiv.org/abs/1803.06917v1)
- **Briola et al., sample.** 15 Nasdaq stocks, 09:40–15:50; three separate periods, each about 10 weeks of training and 2 weeks of testing: tests 23 May–6 June 2017, 19 October–1 November 2018, 14–27 August 2019 (Table 2). Small-tick: CHTR, GOOG, GS, IBM, MCD, NVDA; medium: AAPL, ABBV, PM; large-tick: BAC, CSCO, KO, ORCL, PFE, VZ — [arXiv 2403.09267v4](https://arxiv.org/abs/2403.09267v4)
- **Briola et al., horizons.** 10, 50 and 100 order-book updates. In clock time: 10 updates take mostly under 1 second; 50 updates mostly 1–10 seconds; 100 updates at least 10 seconds for most small-tick stocks and 1–10 seconds for large-tick stocks (Table 7 and accompanying text) — [arXiv 2403.09267v4](https://arxiv.org/abs/2403.09267v4)
- **Briola et al., forecast quality (Matthews correlation coefficient; 0 = random, 1 = perfect).** At 10 updates: small-tick 0.11, medium 0.13, large-tick 0.29. At 50: 0.04, 0.085, 0.36. At 100: 0.01 (described as "the model is producing random forecasts"), 0.036, 0.26 (results section, per-class averages) — [arXiv 2403.09267v4](https://arxiv.org/abs/2403.09267v4)
- **Briola et al., probability that a forecast corresponds to a complete correct transaction (p_T).** At 10 updates: 0.06–0.12 small-tick, about 0.14 medium, 0.10 large-tick. At 50: 0.04, 0.09, 0.15. At 100: about 0.04, 0.05, 0.15 — [arXiv 2403.09267v4](https://arxiv.org/abs/2403.09267v4)
- **Briola et al., stated conclusion.** "achieving high scores on these traditional machine learning metrics does not necessarily translate into the generation of actionable trading signals"; backtests would have to assume orders are always executed, with zero market impact and zero transaction costs, and "the combination of all or part of these assumptions ruins any attempt to produce a reliable backtest" — [arXiv 2403.09267v4](https://arxiv.org/abs/2403.09267v4)
- **Lucchese et al., sample.** LOBSTER, 2 January 2019 to 31 January 2020, 10 Nasdaq stocks chosen from 115 (LILAK, QRTEA, XRAY, CHTR, PCAR, EXC, AAL, WBA, ATVI, AAPL); horizons of 10 to 1,000 order-book updates. Average quoted spreads range from 0.99 basis points (AAPL) to 15.92 basis points (LILAK) (Section 3, Table 1) — [arXiv 2211.13777v3](https://arxiv.org/abs/2211.13777v3)
- **Lucchese et al., how far ahead.** "For most of the stocks under consideration, we were able to identify predictability up to 50 order book events ahead at the 99% confidence level" (Section 4.1, Table 4). Conclusion: predictability "was found to persist up to 50-300 order book updates ahead… Such predictable horizons might vary from a few milliseconds to nearly half a second, depending on the stock under consideration." The average time between consecutive price changes in the sample "ranges from 0.18 to 8.38 seconds". The authors leave open "whether the predictability identified in this paper is actually tradable" and note that "in the high-frequency context, predictability is not always exploitable due to technological limitations and market microstructure issues" — [arXiv 2211.13777v3](https://arxiv.org/abs/2211.13777v3)

### Inferences
- Three independent Nasdaq studies place the usable horizon of order-book information between milliseconds and roughly ten seconds. A person looking at a screen and placing an order by hand acts on a time scale of seconds at best, after the documented effect has largely passed.
- The large-tick stocks where prediction works best are also those where the predictable move (one tick) equals the full spread, so the taker pays about what the forecast is worth (see section 3).

### Gaps
- Sirignano & Cont contains no transaction-cost or trading analysis at all, and no absolute accuracy figure in text or tables.
- None of the three papers tests a 1-minute or longer horizon.

---

## 9. Why persistent order flow does not make prices predictable: Bouchaud, Gefen, Potters & Wyart (arXiv cond-mat/0307332v2); Bouchaud, Farmer & Lillo (arXiv 0809.0822v1)

Market: **[NON-US: Paris]** for the first; the second is a review covering mostly **[NON-US: London and Paris]** with one explicit NYSE result.

### Takeaway
Buy and sell orders are strongly persistent: buys tend to follow buys for thousands of trades. Prices nonetheless stay close to unpredictable because the impact of each trade fades over time by just the amount needed to offset that persistence. The one US data point in these papers says a market order, after paying the half-spread, earned nothing on average.

### Cited Findings
- **Sample (Bouchaud et al. 2004).** Paris Bourse, mainly France Telecom, 2001–2002; about 10,000 trades per day, "typically one trade every 5 seconds" — [arXiv cond-mat/0307332v2](https://arxiv.org/abs/cond-mat/0307332v2)
- **Persistence of trade signs.** The autocorrelation of trade signs decays as a power law of the number of trades, with exponent γ about 1/5 for France Telecom (fit 0.24) and about 2/3 for Total — [arXiv cond-mat/0307332v2](https://arxiv.org/abs/cond-mat/0307332v2)
- **Decaying impact.** The impact of a single trade must decay as a power law with exponent β = (1−γ)/2, about 0.4, for prices to remain diffusive; the fitted value is 0.42. The average price response to a trade rises by about a factor of 2 between 1 and roughly 100–1,000 trades later, then declines. Without decay, the persistence of order flow would amplify the response about 50-fold by 1,000 trades — [arXiv cond-mat/0307332v2](https://arxiv.org/abs/cond-mat/0307332v2)
- **Review, London and Paris.** Sign-autocorrelation exponent about 0.6 for a panel of 20 London stocks and 0.2 to 0.7 in Paris; Vodafone's sign autocorrelation is still measurable after 10^4 trades, about 10 days. NYSE long memory is "mentioned in Lillo and Farmer [2004], but have not been published in detail" — [arXiv 0809.0822v1](https://arxiv.org/abs/0809.0822v1)
- **Review, the US data point (Section 7).** The average gain of a market order, defined as the subsequent price move in its direction minus half the spread, "is close to zero, which means that the spread compensates for the average impact, at least measured on short time scales ℓ (between a few seconds to a few days). More precisely, on liquid NYSE stocks in 2005 (when market makers were still present), one finds that E[G_M] is zero within error bars, which means that, after transaction costs, market orders lose money on average." For Paris stocks in 2002 the same quantity is about 0.3 of the half-spread, "3 − 5 bp per trade, close to the transaction costs" — [arXiv 0809.0822v1](https://arxiv.org/abs/0809.0822v1)
- **Review, asymmetric response.** Because order flow is predictable, the price responds to the **surprise** in order flow: "the most likely outcome has the smallest impact" — [arXiv 0809.0822v1](https://arxiv.org/abs/0809.0822v1)

### Inferences
- This is the mechanism behind sections 1 and 2: a run of buying is, in part, expected by liquidity providers, so the part of the run that continues as expected moves the price less and less. Observing that buyers dominated the last minute therefore tells much more about what order flow will do next than about what the price will do next.

### Gaps
- Lags are in numbers of trades, not minutes. The main quantitative results are from Paris and London around 2000–2002; the NYSE statement is a single sentence without a table.

---

## 10. Other non-US papers cited in the earlier notes: Tóth, Palit, Lillo & Farmer (arXiv 1108.1632v2); Sato & Kanazawa (arXiv 2411.13965v3)

### Takeaway
Both are confirmed as described in the earlier notes and both are non-US. They support the mechanism (order splitting; square-root impact) but give no direct evidence on US 1-minute bars.

### Cited Findings
- **Tóth et al. — [NON-US: London Stock Exchange].** Six stocks (AZN, BLT, BSY, LLOY, PRU, VOD), June 2000 to June 2009, with exchange-member identity codes. At a lag of one trade, about 75% of the sign autocorrelation comes from the same member trading again and about 25% from different members; at lags of 10 to 250 trades the cross-member part is negative. Persistence "on short timescales (corresponding to 500 transactions or less, typically about an hour) is overwhelmingly due to autocorrelated trading by individual members", that is, order splitting rather than herding — [arXiv 1108.1632v2](https://arxiv.org/abs/1108.1632v2)
- **Sato & Kanazawa — [NON-US: Tokyo Stock Exchange].** Order-book data with trader identifiers, 4 January 2012 to 2 November 2019. The exponent of price impact versus metaorder size averages 0.489 ± 0.0015 across stocks (cross-stock standard deviation about 0.063) and 0.493 ± 0.0050 at the trader level, consistent with a square-root law for every stock — [arXiv 2411.13965v3](https://arxiv.org/abs/2411.13965v3)

### Inferences
- If one-sided order flow in a minute bar mostly reflects one participant splitting a large order, its continuation depends on how much of that order is left, which outsiders cannot observe.

### Gaps
- Whether the 75/25 split and the "about an hour" figure hold for US stocks today is not established by any paper read here.

---

## 11. Search for a direct test: "1-minute order flow or signed volume → next 1-minute return" in 2015–2026 US data

### Takeaway
On arXiv, the only direct tests on recent US stock data are those in Cont, Cucuringu & Zhang (section 2). No full-text source was found that establishes a tradable next-minute continuation after buy-dominated flow or volume in US equities after 2019. Two neighbouring papers examine price-only signals and find weak reversal, not continuation.

### Cited Findings
- **Vlasiuk & Smirnov, "Push-response anomalies in high-frequency S&P 500 price series" (unreviewed preprint, November 2025) — US, SPY only.** NBBO mid-prices from TAQ, January 2018 to December 2023, about 2.6 × 10^9 quote events over about 1,512 regular sessions. **[PREDICTIVE], price → price.** The conditioning signal is a past price move ("push"), not order flow or volume. At short lags expected responses are near zero; at lags of roughly 5,000 to 150,000 events the response is a reversal ("positive pushes mapping to negative expected responses and negative pushes mapping to positive responses"), stronger after large negative pushes. Results are in standardized units; no basis-point effect sizes, no conversion to clock time and no cost analysis are given — [arXiv 2511.06177v1](https://arxiv.org/abs/2511.06177v1)
- **Ratliff-Crain, Van Oort, Bagrow, Koehler & Tivnan, "Revisiting Cont's Stylized Facts for Modern Stock Markets" — US, Dow 30 stocks, October 2018 to March 2019, all reported trades (consolidated tape), 09:30–16:00.** **[PREDICTIVE], price → price.** "linear autocorrelation of the 1-minute returns in our sample is rather weak and difficult to differentiate from white noise past lags of about eight minutes. The first-lag ACF values are negative and outside the range of the white noise returns." Trade-by-trade returns have lag-1 autocorrelation between −0.35 and −0.5. Returns are computed from the **last trade price** in each interval (Sections 3 and 4.1, Figure 2). Lag-1 values for 1-minute returns on Figure 2 (read from chart): between about −0.05 and −0.45 depending on the stock — [arXiv 2311.07738v2](https://arxiv.org/abs/2311.07738v2)
- **Web search results (2026-12-18).** Searches for arXiv papers testing lagged 1-minute order flow imbalance or signed volume against next-minute returns in US stocks or SPY/QQQ returned the Cont, Cucuringu & Zhang paper, the Vlasiuk & Smirnov preprint, and off-target items (contemporaneous-fit studies, options-volume signals, non-US or crypto data). No additional US study with a 1-minute predictive test was identified.

### Inferences
- From the SPY event counts, 2.6 × 10^9 events over 1,512 sessions is about 73 quote events per second, so 5,000 events is roughly 70 seconds and 150,000 events roughly 34 minutes on average (my calculation; the paper gives no clock-time conversion). On that reading the SPY reversal sits at about 1 to 30 minutes, which is at least not in conflict with the "give-back after 2–3 minutes" pattern in section 2.
- The negative lag-1 autocorrelation of 1-minute returns in the Dow 30 sample is measured on last-trade prices, so part or all of it can be bid-ask bounce (trades alternating between bid and ask) and not a reversal an investor could capture. The paper names bid-ask bounce for the trade-level result; applying it to the 1-minute result is my reading.
- Taken together: recent US full-text evidence shows either no next-minute predictability (statistical tests) or a very small average continuation followed by reversal (gross simulations). None shows that price "keeps rising" for several 1-minute bars after buy-dominated flow in a way that survives the spread.

### Gaps
- **Full text not reachable (not on arXiv; hosts outside this session's network):** Baule, Schlie & Zhou (2025), "The Term Structure of Intraday Return Autocorrelations", CESA Working Paper 14; Kolm, Turiel & Westray, "Deep order flow imbalance" (SSRN); Aït-Sahalia, Fan, Xue & Zhou, "How and when are high-frequency stock returns predictable?" (NBER). Claims attributed to these in the earlier notes remain abstract- or snippet-level.
- No study was read that tests **signed trade volume from 1-minute bars** (as an individual would compute it from chart data) against the next bars for US stocks after 2019. Cont, Cucuringu & Zhang use order-book OFI, which needs full quote data.
- No study read here covers the first and last 30 minutes of the session with a predictive test; the Nasdaq studies in sections 2, 3, 5 and 6 exclude them.
- Whether results from 2017–2019 hold in 2024–2026 is untested in the sources read.

---

## Appendix: versions read and items not opened

| Paper | Version read | Market |
|---|---|---|
| Cont, Kukanov & Stoikov | arXiv 1011.6402v3 | US |
| Cont, Cucuringu & Zhang | arXiv 2112.13213v4 and v1 | US |
| Gould & Bonart | arXiv 1512.03492v1 | US |
| Bucci, Benzaquen, Lillo & Bouchaud (slow decay) | arXiv 1901.05332v2 | US |
| Bucci, Benzaquen, Lillo & Bouchaud (crossover) | arXiv 1811.05230v1 | US |
| Bucci, Mastromatteo, Benzaquen & Bouchaud | arXiv 1905.04569v1 (abstract and data statement only) | US |
| Brokmann, Sérié, Kockelkoren & Bouchaud | arXiv 1407.3390v1 | Mixed (Europe, US, Japan, Australia) |
| Xu, Gould & Howison | arXiv 1907.06230v2 | US |
| Gonzalez & Schervish | arXiv 1707.01167v2 | US |
| Lipton, Pesavento & Sotiropoulos | arXiv 1312.0514v1 | London |
| Zhang, Zohren & Roberts (DeepLOB) | arXiv 1808.03668v6 | Helsinki; London |
| Sirignano & Cont | arXiv 1803.06917v1 | US |
| Briola, Bartolucci & Aste | arXiv 2403.09267v4 | US |
| Lucchese, Pakkanen & Veraart | arXiv 2211.13777v3 | US |
| Bouchaud, Gefen, Potters & Wyart | arXiv cond-mat/0307332v2 | Paris |
| Bouchaud, Farmer & Lillo | arXiv 0809.0822v1 | London, Paris, some NYSE |
| Tóth, Palit, Lillo & Farmer | arXiv 1108.1632v2 | London |
| Sato & Kanazawa | arXiv 2411.13965v3 | Tokyo |
| Vlasiuk & Smirnov | arXiv 2511.06177v1 | US (SPY) |
| Ratliff-Crain et al. | arXiv 2311.07738v2 | US (Dow 30) |

Not opened (available on arXiv but outside the time budget): Zarinelli et al. (arXiv 1412.2152), Tóth et al. 2011 (arXiv 1105.1694), Eisler et al. (arXiv 0904.0900). Not reachable: Baule, Schlie & Zhou (CESA WP 14); Kolm, Turiel & Westray (SSRN); Aït-Sahalia et al. (NBER); the journal versions of all papers above.
