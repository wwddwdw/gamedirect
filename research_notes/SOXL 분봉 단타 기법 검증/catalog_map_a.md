# 목록 → 기법 id 대응표 (A: 영어권 유튜브·기계식 지표 목록)

대상 목록: `english_youtube_setups.md`(M·A·S·P·I·O·T), `mechanical_indicator_systems.md`(Y·C·T).
새 기법은 `backtest/strategies_extra_a.py`에 있고 id가 모두 `a_`로 시작한다. `a_`가 없는 id는 기존 `strategies.py`의 것이다.

상태 표기
- **구현: id** — 그 id가 이 항목의 규칙을 옮긴 것(기존 또는 신규).
- **중복: id와 사실상 같음** — 논리가 같은 기법이 이미 있어 따로 만들지 않음.
- **검증 불가: 이유** — 분봉 자료로는 시험할 수 없거나 출처 규칙이 없음.
- **보류(미구현): 이유** — 시험은 가능하지만 이번 작업에서 만들지 않음(우선순위가 낮거나 출처 코드 추가 확인 필요). 시험했다고 읽으면 안 된다.

집계(두 목록 164개 항목): 구현 99(기존 기법 또는 이번에 만든 새 기법 66개에 대응), 중복 20, 검증 불가 18, 보류(미구현) 27.

## 1. english_youtube_setups.md

| ID | 이름 / 출처 | 상태 | 비고 |
|---|---|---|---|
| M1 | Gap and Go, 프리장 고가 돌파 / Ross Cameron(Warrior) | 구현: pmh_break, gap_go | 기존 두 기법이 가격 부분을 다룸. 갭 상승일·첫 30분 한정, '프리장 고가 재이탈 손절'은 기존에 없음(수정 제안 참조) |
| M2 | 불 플래그 '첫 신고가 봉' / Ross Cameron | 구현: a_m2_bullflag_1m | 기존 bull_flag_5m 은 5분봉 판 |
| M3 | 마이크로 풀백(1분봉) / Ross Cameron | 구현: a_m3_micro_pullback | 기존 ema9_pullback 은 9EMA 눌림 해석 |
| M4 | 플랫탑 돌파 후 되돌림 매수 / Ross Cameron | 구현: a_m4_flat_top_retest | |
| M5 | VWAP 돌파 후 마이크로 풀백 / Ross Cameron | 구현: a_m5_vwap_break_pullback | |
| M6 | MACD 필터 풀백 스캘프 / Ross Cameron | 구현: a_m6_macd_pullback | M3 진입에 MACD 조건·청산을 얹은 것 |
| M7 | 1분 '딥 매수·립 매도' 테이프 스캘프 / Ross Cameron | 검증 불가: 호가창(Level 2)·체결 테이프 필요 | |
| M8 | VWAP 재탈환 매수 / Humbled Trader | 중복: vwap_reclaim_vol와 사실상 같음 | 저점 상승 조건과 '직전 당일 고가' 목표만 다름. 손절·목표 수치는 출처에 없음 |
| A1 | 5분 ORB(손절=VWAP 상실) / Bear Bull Traders | 구현: a_a1_orb5_vwap | 15·30분 변형은 만들지 않음 |
| A2 | 1분 ORB(몸통 기준) / Bear Bull Traders | 구현: a_a2_orb1_body | |
| A3 | 5분 ORB 계량판 / Zarattini·Aziz 논문 | 구현: a_a3_orb5_dir, a_a3_orb5_dir_atr | 첫 봉 손절판과 일봉 ATR 5% 손절판 |
| A4 | VWAP 추세 규칙 / Zarattini·Aziz 논문 | 구현: a_a4_vwap_trend | |
| A5 | 노이즈 영역 장중 모멘텀 / Zarattini·Aziz·Barbon 논문 | 구현: a_a5_noise_area | 직전 14거래일 분봉이 있어야 신호가 나옴 |
| A6 | ABCD 패턴 / Bear Bull Traders | 구현: a_a6_abcd | 기존 hod_break 는 D 돌파만 본 것 |
| A7 | 9/20 EMA 매매(2분봉) / Bear Bull Traders | 구현: a_a7_ema9_20_2m | |
| A8 | Fallen Angel / Bear Bull Traders | 중복: vwap_reclaim_vol와 사실상 같음 | 갭 상승일·개장 15분 안 VWAP 하회라는 전제만 추가. 저유동 소형주용이라 ETF에는 억지 적용 |
| A9 | Rising Devil / Bear Bull Traders | 검증 불가: 프리장부터 누적한 VWAP이 필요(프레임은 정규장 분봉만) | |
| A10 | 1분봉 50SMA 눌림 / Bear Bull Traders TradeBook | 구현: a_a10_sma50_pullback | |
| A11 | VWAP Bounce & Break / BBT 트레이더 Brendon | 구현: a_a11_vwap_engulf | |
| A12 | 직전 봉 돌파 역추세 + 5분 9EMA 목표 / BBT TradeBook | 검증 불가: '과열' 전제 조건이 출처 요약에 없어 규칙을 완성할 수 없음 | 목록도 미확인 기억에 의존 |
| A13 | Red-to-green(전일 종가 돌파) / BBT·TradingView 지표 | 구현: red_to_green | |
| A14 | VWAP 반전·VWAP 가짜 돌파 / Aziz | 검증 불가: 이름만 있고 진입·손절 규칙이 출처에 없음 | 기존 vwap_reject 는 작성자 해석 |
| S1 | 오프닝 드라이브(연속판) / SMB Capital | 구현: a_s1_drive_pullback | 기존 open_drive 는 09:35 즉시 진입 판 |
| S2 | Gap Give and Go / SMB(출처 미확인 사본) | 구현: a_s2_gap_give_go | 목표가는 출처에 없음 |
| S3 | Hitchhiker Scalp / SMB Capital | 구현: a_s3_hitchhiker | |
| S4 | Spencer Scalp / SMB(사본) | 구현: a_s4_spencer | 손절·목표는 목록 작성자의 미확인 기억 |
| S5 | Fashionably Late Scalp / SMB Capital | 구현: a_s5_fashionably_late | 기존 vwap_ema9_cross 는 느슨한 판(수정 제안 참조) |
| S6 | RubberBand Scalp / SMB Capital | 구현: a_s6_rubberband | 5분봉 ATR 기준만. 일봉 ATR 기준(시가에서 3 일봉ATR)은 ETF에서 사실상 불가능 |
| S7 | Back$ide Scalp / SMB(사본) | 구현: a_s7_backside | |
| S8 | Second Chance Scalp / SMB Capital | 구현: a_s8_second_chance | |
| S9 | Base Hit Scalp(MACD) / SMB Capital | 구현: a_s9_base_hit | |
| S10 | Offsides: VWAP Flip / SMB(제3자) | 구현: a_s10_vwap_flip | |
| S11 | Offsides Reversal / SMB(제3자) | 보류(미구현): 출처의 손절·목표가 잘려 있어 기계적 해석이 전부 목록 작성자 추정(B-) | |
| S12 | Bella Scalp / SMB | 검증 불가: 체결 테이프 판독 | |
| S13 | Second Day Play / SMB PlayBook | 검증 불가: 전날 '인플레이' 맥락과 수준이 필요하고 규칙 미확보 | |
| S14 | 좁은 횡보 돌파(일반론) / SMB | 중복: a_s3_hitchhiker·a_s4_spencer와 사실상 같음 | S3/S4의 상위 개념, 별도 수치 규칙 없음 |
| P1 | High 2 / Low 2(5분봉) / Al Brooks | 구현: a_p1_high2 | |
| P2 | 개장 반전 / Al Brooks(제3자) | 중복: or_sweep와 사실상 같음 | 첫 15분 범위를 넘었다가 안으로 복귀. 봉 주기(5분)·목표(범위 폭)만 다름 |
| P3 | 20SMA/200SMA 2분봉 / Oliver Velez | 구현: a_p3_velez_20_200 | |
| P4 | 엘리펀트 바 + 좁은 봉 / Oliver Velez | 중복: three_bar_play와 사실상 같음 | 장대봉 뒤 좁은 봉이 상단 절반을 지키고 돌파. 목표 1R(출처) vs 2R(기존) |
| P5 | Red Dog Reversal / Scott Redler | 구현: reddog | 수정 제안 참조 |
| P6 | Holy Grail / Linda Raschke | 구현: holy_grail | 수정 제안 참조 |
| P7 | Anti(스토캐스틱 눌림) / Linda Raschke | 구현: a_p7_anti | |
| P8 | 80-20 / Raschke·Connors | 구현: a_p8_80_20 | 전일이 조건에 맞는 날에만 신호 |
| P9 | Turtle Soup / Raschke·Connors | 검증 불가: 20일 일봉 고저와 '며칠 지난 극값' 조건에 필요한 일봉 이력이 프레임에 없음 | 장중 유사형은 reddog·or_sweep |
| P10 | 시가±스트레치 ORB, NR7 / Toby Crabel | 구현: a_p10_crabel_stretch | NR7/NR4 는 맥락 정보라 조건으로 쓰지 않음 |
| P11 | RSI-2 / Larry Connors | 구현: rsi2_connors, rsi2_1m | |
| P12 | TTM Squeeze / John Carter | 구현: a_p12_ttm_squeeze_5m | 기존 squeeze_mom 은 1분봉·1봉 약화 청산 판 |
| I1 | Silver Bullet(10~11시) / ICT | 구현: a_i1_silver_bullet_sweep | 기존 fvg_silver 는 스윕 조건이 없는 판 |
| I2 | Judas Swing / ICT | 중복: reddog·or_sweep와 사실상 같음 | 09:15~09:29 범위는 자료가 없어 원 규칙 그대로는 검증 불가 |
| I3 | ICT 2022 모델(스윕→구조 전환→FVG) | 구현: a_i3_ict2022 | |
| I4 | 시가 갭 50% 메우기 / ICT(스크립트) | 중복: gap_fade와 사실상 같음 | 갭 반대 방향 진입. 목표가 갭의 50%(출처는 경향만 말함) vs 전일 종가 |
| I5 | 9:30 이후 첫 FVG / ICT | 구현: a_i5_first_fvg | |
| I6 | Unicorn 모델 / ICT | 보류(미구현): 브레이커 블록 정의가 스크립트마다 달라(B-) a_i3_ict2022 로 갈음 | |
| I7 | Power of Three / ICT | 검증 불가: 틀일 뿐 진입 규칙이 없음 | |
| I8 | 스윕→BOS→FVG / TJR | 중복: a_i3_ict2022와 사실상 같음 | '스윕 뒤 5분 안 구조 전환' 제한만 추가 |
| I9 | First Candle Rule(첫 5분봉+1분 FVG) / Casper SMC | 구현: a_i9_casper_fvg_2r, a_i9_casper_fvg_3r | 스크립트 2R, 영상 요약 3:1 |
| O1 | School Run / Tom Hougaard | 구현: a_o1_school_run | 야간 범위 필터는 자료 없음 |
| O2 | 개장 전 1시간 범위 돌파 / Tom Hougaard | 검증 불가: 08:30~09:29 프리장 분봉 필요(프리장 전체 고저만 있음) | 가장 가까운 것 pmh_break |
| O3 | 첫 5분봉 돌파·되돌림 / 'First Candle Rule' | 구현: a_o3_first_candle_retest | 기존 orb5_retest 는 1분봉 종가 돌파·스윙 손절 판 |
| O4 | 15분 범위→5분 종가→1분 되돌림 / TradeZella | 구현: a_o4_orb15_retest | |
| O5 | NQ/MNQ 시가 범위 스크립트 | 구현: a_o5_orb15_5mclose | (b) 09:30~09:45·반대편 손절·1R 은 orb15 의 파라미터 변형이라 생략. ES 동조 되돌림 판은 닫힌 스크립트라 수치 불명 → 검증 불가 |
| O6 | 프리장 범위 돌파 후 되돌림 | 구현: a_o6_pmh_retest | |
| O7 | EMA 클라우드(10분봉) / Ripster | 구현: a_o7_ripster_clouds | 진입·청산 방아쇠는 목록 작성자 해석 |
| O8 | 5일 이동평균 + 앵커드 VWAP / Brian Shannon | 보류(미구현): 진입 방아쇠가 전부 목록 작성자 가정(B) | |
| O9 | 30분 대기 후 방향 / Riley Coleman | 검증 불가: 규칙이 일부만 확보됨 | |
| O10 | 장악형·EMA 눌림 스캘프(일반) | 중복: engulf_ema·ema9_pullback와 사실상 같음 | |
| T1 | 개장 후 N분 건너뛰기 | 검증 불가: 독립 기법이 아닌 시간 필터 | trades.csv 의 진입 시각(tod)으로 사후 집계 가능 |
| T2 | 오전만(09:30~11:00) | 검증 불가: 독립 기법이 아닌 시간 필터 | results.csv 의 open90 창이 가장 가까움 |
| T3 | 점심 시간 제외 | 검증 불가: 독립 기법이 아닌 시간 필터 | 위와 같음 |
| T4 | 10시 반전 | 구현: ten_am_rev | 목록은 '10:00 반전' 규칙의 출처가 없다고 밝힘 |
| T5 | 파워 아워(15:00~) | 검증 불가: 독립 기법이 아닌 시간 필터 | 가장 가까운 것 intraday_mom |

## 2. mechanical_indicator_systems.md

| ID | 이름 / 출처 | 상태 | 비고 |
|---|---|---|---|
| Y1 | MACD + 200EMA / Trading Rush | 구현: macd_200ema, macd_200ema_5m | |
| Y2 | ADX·RSI 모듈 / SirPoggy(Trading Rush 파생) | 보류(미구현): 원 코드에서 RSI·ADX 모듈이 기본값으로 꺼져 있고 조합이 선택식 | 가장 가까운 것 adx_di |
| Y3 | '승률 87%' 전략 / Trading Rush | 검증 불가: 규칙 미확보 | |
| Y4 | 3 EMA + Stoch RSI + ATR / Trade Pro | 구현: a_y4_tradepro_3ema_srsi | |
| Y5 | 2 EMA(50/200) + Stoch RSI + ATR / Trade Pro | 구현: a_y5_tradepro_2ema_srsi | |
| Y6 | Cipher B 다이버전스 + EMA 눌림 / Trade Pro | 보류(미구현): 과매도 WaveTrend 교차와 EMA50 재돌파가 같은 봉에 겹쳐야 해 거의 발생하지 않음 | |
| Y7 | 트리플 SuperTrend + Stoch RSI + 200EMA / Trade Pro | 구현: triple_st | Mel0nTek 포트 기준. ATR 손절 2.7/익절 1.6 포트는 만들지 않음 |
| Y8 | Stochastic + RSI + MACD / Data Trader·TradeIQ | 구현: stoch_rsi_macd | 진입 순서는 목록의 미확인 기억 |
| Y9 | 4시간 범위 재진입 / Data Trader | 검증 불가: '하루 첫 4시간 봉'이 정규장 하루(6.5시간)에 맞지 않음 | 가장 가까운 것 or_sweep |
| Y10 | UT Bot + STC + Hull / My Trading Journey | 구현: a_y10_utbot_stc_hull | |
| Y11 | Braid Filter + ADX + EMA100 | 구현: a_y11_braid_adx | |
| Y12 | BB_Buy and Sell + SuperTrend | 구현: a_y12_bb_buy_st | |
| Y13 | LSMA + Hull 교차(1:5) | 중복: a_y14_hull_lsma와 사실상 같음 | 목표 배수(5R)만 다름 |
| Y14 | Hull Suite + LSMA(1분봉, 1:4) | 구현: a_y14_hull_lsma | |
| Y15 | PSAR + 200EMA/50SMA + Squeeze + HawkEye / TradeIQ | 구현: a_y15_psar_ma_sqz_hvi | |
| Y16 | 인사이드 바 + EMA50 | 중복: inside_bar와 사실상 같음 | EMA 길이(50 vs 20)만 다름 |
| Y17 | HalfTrend + Hull Butterfly(5분봉) | 구현: a_y17_halftrend_hbo | |
| Y18 | 2×EMA(12/40) + DPO / Trade with Pat | 구현: a_y18_ema_dpo | |
| Y19 | MACD-BB + SSL Hybrid + VSF | 검증 불가: 기준선 색 변화로 눌림을 판정하는 부분이 재량적(목록 등급 C/B) | |
| Y20 | 단측 가우시안 필터 + SuperTrend | 보류(미구현): 필터가 외부 라이브러리(loxx)에 의존 | |
| Y21 | SSL Hybrid + QQE MOD + Waddah Attar / Daily Investments | 구현: a_y21_ssl_qqe_wae | |
| Y22 | Index Scalp / Daily Investments | 구현: a_y22_index_scalp | |
| Y23 | Crazy Scalping(TMO+적응 밴드) / TradeIQ | 보류(미구현): 전체 코드 확인 필요 | |
| Y24 | Coral Trend 눌림 / TradeIQ | 구현: a_y24_coral_pullback | |
| Y25 | EMA 8/13/21 눌림 + 1시간 추세 / ForexSignals TV | 보류(미구현): 손절 기준 미확보 | |
| Y26 | 5분 Hitman Scalp / Soheil PKO | 구현: a_y26_hitman | |
| Y27 | Chandelier Exit + ZLSMA(하이킨아시) | 구현: a_y27_ce_zlsma_ha | |
| Y28 | PSAR + ZLSMA + BBPT(1분봉) | 보류(미구현): BBPT 임계선 미확보 | |
| Y29 | Hull Suite + Stoch RSI / DashTrader | 구현: a_y29_hull_srsi | |
| Y30 | Boom Hunter Pro + Hull + Volatility Osc | 보류(미구현): Ehlers 필터 오실레이터 전체 코드 확인 필요 | |
| Y31 | SSL Hybrid + WaveTrend / kevinmck100 | 보류(미구현): 켈트너·봉 크기 조건 미확보 | |
| Y32 | SSL Hybrid + QQE | 보류(미구현): ATR 배수 등 미확보 | |
| Y33 | VuManChu Cipher B 원 신호 | 중복: wavetrend와 사실상 같음 | WaveTrend 길이(9/12 vs 10/21)만 다름 |
| Y34 | 50/100(/150) EMA + 스토캐스틱 1분 스캘핑 | 구현: ema_ribbon_stoch | The Secret Mindset 귀속은 미확인 |
| Y35 | SuperScalp Pro(SuperTrend + EMA 50/100/200) | 중복: supertrend_ema200와 사실상 같음 | SuperTrend(21, 1.0)·EMA 정렬로 파라미터만 다름 |
| Y36 | 1분 볼린저 + RSI + ADX | 구현: a_y36_bb_rsi_adx | |
| Y37 | RSI(2) 스캘핑 + 추적 손절 | 구현: a_y37_rsi2_tsl | |
| Y38 | 5분 스캘핑(MACD 히스토그램 볼린저) | 보류(미구현): 5분봉 안에서 1분봉 값을 쓰는 구조라 옮기는 방법 확정 필요 | |
| Y39 | PSAR 반전 + SMA50(1분봉) | 구현: a_y39_psar_sma50 | |
| Y40 | 5분 MACD 스캘프 / Joel on Crypto | 보류(미구현): 선택 스위치가 많아 기본 규칙 확정 필요 | |
| Y41 | 윌리엄스 프랙탈 + EMA | 보류(미구현): (a)는 발표된 코드의 방향이 뒤집혀 있음 | |
| Y42 | Oscillating SSL Channel(3·5분봉) | 구현: a_y42_ssl_osc_3m | |
| Y43 | CCI 스캘핑 | 중복: cci_100과 사실상 같음 | CCI 16·WMA5 필터만 다름 |
| Y44 | Super Scalper 5/15분 | 보류(미구현): 우선순위 낮음(코드 재확인 필요) | |
| Y45 | 저지연 트리플 EMA + 세션 필터 | 보류(미구현): 우선순위 낮음(코드 재확인 필요) | |
| Y46 | freqtrade Scalp(1분) | 구현: a_y46_ft_scalp | |
| Y47 | freqtrade BinHV45(1분) | 보류(미구현): 임계값(천분율)이 코인용이라 SOXL에 그대로 쓰기 어려움 | |
| Y48 | freqtrade Low_BB(1분) | 보류(미구현): 하단 밴드의 98% 이하라는 임계값이 코인용이라 SOXL 1분봉에서는 사실상 발생하지 않음 | |
| Y49 | freqtrade ClucMay72018(5분) | 보류(미구현): 위와 같은 이유(하단 밴드의 98.5%) | |
| Y50 | freqtrade Quickie(5분) | 보류(미구현): 우선순위 낮음 | |
| Y51 | freqtrade Strategy001(5분) | 구현: a_y51_ft_strategy001 | |
| Y52 | freqtrade CMCWinner(15분) | 보류(미구현): MFI·CMO 지표 추가 필요, 우선순위 낮음 | |
| C1 | 두 EMA 교차 | 구현: ema9_20, ema5_13, ema8_21, ema20_50, ema9_20_5m | 12/40+DPO 판은 a_y18_ema_dpo. HLHB·DMI·RSI 필터 변형은 만들지 않음 |
| C2 | 세 EMA 정렬 + 눌림 | 구현: a_y4_tradepro_3ema_srsi | 8/14/50 정렬 판. 16/48/200 은 a_y26_hitman |
| C3 | MACD 교차 + 200EMA, MACD+RSI 변형 | 구현: macd_200ema | MACD+RSI 변형은 구현: a_c3_macd_rsi |
| C4 | RSI(14) 30/70 + 볼린저 | 구현: bb_rsi_rev | 출처 청산은 RSI>70, 기존은 중심선 |
| C5 | Connors식 RSI(2) | 구현: rsi2_connors, rsi2_1m | |
| C6 | 볼린저 평균 회귀 | 구현: bb_rsi_rev, bb_reentry | Y36 판은 구현: a_y36_bb_rsi_adx |
| C7 | 볼린저 돌파(추세) | 중복: bb_walk와 사실상 같음 | SMA55·1σ 상시 반전 판은 만들지 않음 |
| C8 | BB/켈트너 스퀴즈 돌파 | 구현: squeeze_mom | 5분봉 Carter 판은 구현: a_p12_ttm_squeeze_5m |
| C9 | 스토캐스틱 과매도·과매수 교차 | 구현: stoch_14_3_3, stoch_5_3_3_kr | |
| C10 | 켈트너 돌파 + DMI | 중복: keltner_break와 사실상 같음 | 길이 81·배수 2.5와 +DI 조건은 반영 안 됨 |
| C11 | 돈치안 돌파 | 구현: donchian20 | |
| C12 | PSAR 반전 + 이동평균 필터 | 구현: psar_ema_macd | SMA50 판은 구현: a_y39_psar_sma50 |
| C13 | ADX 임계 + DI 방향 | 구현: adx_di | ADX 상승·거래량 조건 판은 구현: a_c13_adx_dmi_trend |
| C14 | CCI ±100 | 구현: cci_100 | |
| C15 | 하이킨아시 색 전환 + EMA | 구현: heikin_ema | |
| C16 | 이동평균의 핀 바 / Pin Bar Magic | 보류(미구현): 추적 손절 방식과 '3봉 뒤 진입 취소'의 세부를 확인하지 못함(1시간봉용) | |
| C17 | EMA 위 장악형 | 중복: engulf_ema와 사실상 같음 | |
| C18 | 인사이드 바 돌파 | 중복: inside_bar와 사실상 같음 | |
| C19 | 연속 상승·하락 종가 | 보류(미구현): 방향·청산이 설정에 따라 달라 기본 규칙 확정 필요 | |
| C20 | 일목균형표 | 구현: ichimoku_tk, ichimoku_cloud | 후행스팬 확인은 기존에 없음 |
| C21 | VWAP 교차 + 확인 / EmperorBTC | 보류(미구현): 14봉 누적 VWAP·피보나치 피벗 등 조건이 많음 | |
| C22 | VWAP 평균 회귀(롤링 VWAP + RSI2) / HYE | 보류(미구현): '몇 % 아래' 파라미터 미확보 | |
| C23 | 시가 범위 돌파(고정 손절·익절) / Pro Trading Art | 중복: orb5와 사실상 같음 | 손절 1%·익절 2% 고정, 범위 0.4% 이상 조건만 다름 |
| C24 | 카마릴라 피벗 | 구현: camarilla | 목록도 수준 규칙은 확인 못 함 |
| T1 | SuperTrend | 구현: supertrend, supertrend_5m | 'Supertrend + RSI' 조합판은 세부를 확인하지 못해 만들지 않음 |
| T2 | UT Bot Alerts | 구현: ut_bot, ut_bot_2 | |
| T3 | Squeeze Momentum [LazyBear] | 구현: squeeze_mom | |
| T4 | WaveTrend [LazyBear] | 구현: wavetrend | |
| T5 | SSL Channel | 구현: ssl_ema200 | 길이 25 판은 구현: a_y42_ssl_osc_3m |
| T6 | SSL Hybrid | 구현: a_y21_ssl_qqe_wae | 기준선만 사용 |
| T7 | Chandelier Exit | 구현: chandelier | 수정 제안 참조 |
| T8 | Range Filter | 구현: range_filter | |
| T9 | Twin Range Filter | 보류(미구현): range_filter 의 파라미터 변형에 가까워 우선순위 낮음 | |
| T10 | QQE MOD | 구현: a_y21_ssl_qqe_wae | |
| T11 | Hull Suite | 구현: hull_slope | |
| T12 | Schaff Trend Cycle | 구현: a_y10_utbot_stc_hull | |
| T13 | Williams Vix Fix | 검증 불가: 바닥 표시 지표일 뿐 진입·청산 규칙이 출처에 없음 | |
| T14 | HalfTrend | 구현: a_t14_halftrend | |
| T15 | Waddah Attar Explosion | 구현: a_y21_ssl_qqe_wae | |
| T16 | Market Cipher류(VuManChu) | 중복: wavetrend와 사실상 같음 | Y33 과 같음 |

## 기존 구현 수정 제안

`strategies.py`의 기존 기법이 목록이 전하는 출처 규칙과 다른 곳이다(파일은 고치지 않았다).

| id | 다른 점 | 고칠 방향 |
|---|---|---|
| orb5_zarattini | `src`가 'Zarattini·Barbon·Aziz 논문'인데, 코드(첫 봉 고가 돌파 시 진입·일봉 ATR 10% 손절)는 목록에서 '미확인 기억'으로만 적힌 세 번째 논문 내용이다. 목록이 확인한 논문(A3)은 '첫 5분봉 방향으로 두 번째 5분봉 시가에 진입, 손절=첫 봉 극값(TQQQ 변형은 14일 ATR의 5%), 도지면 쉼' | `desc`에 '세 번째 논문(미확인) 기준'이라고 밝히거나 a_a3_orb5_dir 을 논문 규칙으로 쓰기 |
| vwap_ema9_cross | Fashionably Late 원문은 거리 D를 '교차 시점 VWAP − 당일 저가'로 재고 손절=VWAP−D/3, 목표=VWAP+D. 기존은 종가 기준 거리·진입가 기준 3R. 시간대(10:00~13:30)와 '9EMA 평평하면 제외' 조건도 없음 | a_s5_fashionably_late 로 대체하거나 `desc`에 느슨한 판이라고 표기 |
| reddog | Redler 원 규칙은 전일 저가(고가)만 대상이고 회복 시한이 없으며 손절=진입 시점의 당일 저가. 기존은 프리장 저가도 포함, '3봉 안 회복' 제한, 손절=최근 5봉 저가−0.1ATR | 3봉 제한 제거·손절을 당일 저가로, 프리장 수준은 별도 기법(ICT 스윕)으로 분리 |
| holy_grail | 출처는 ADX(14)>30 '이면서 상승 중', 추세 시작 뒤 '첫' 20EMA 눌림, 목표=눌림 전 고점. 기존은 ADX 상승 조건·첫 눌림 제한이 없고 목표 2R | ADX 상승 조건과 첫 눌림 제한 추가, 목표를 직전 20봉 고점으로 |
| rsi2_connors | Connors 원 규칙은 손절 없음(기존 2ATR 손절), 원 임계값 5/95(기존 10/90). 일봉 규칙을 5분봉에 옮긴 것임은 맞음 | 손절 제거판을 기준으로 하거나 `desc`에 표기 |
| squeeze_mom | Carter 귀속 규칙은 '스퀴즈 점 5개 이상 뒤 첫 해제 봉 진입, 히스토그램 색이 바뀐 지 2봉째 청산'. 기존은 스퀴즈 길이 조건이 없고 1봉 약화에 청산 | a_p12_ttm_squeeze_5m 참고 |
| fvg_silver | Silver Bullet 출처들은 '유동성 스윕이 먼저 있고 그 반대 방향의 첫 FVG'만 인정(스윕 없는 갭은 버림). 기존은 스윕 조건 없이 10~11시의 모든 FVG를 받음 | 스윕 조건 추가(a_i1_silver_bullet_sweep) |
| first15_dir | `src`의 'Thomas Wade·Hougaard': 목록은 Thomas Wade 규칙을 찾지 못했고, Hougaard의 School Run 은 '두 번째 15분봉의 고저 돌파'이지 첫 15분봉 방향 추종이 아님 | `src`를 '국내 첫 15분봉 매매(출처 미확인)' 정도로 |
| orb5 | `src`의 'Umar Ashraf': 목록은 이 귀속을 확인하지 못함(O3) | `src`에서 삭제 |
| inside_bar | `src`의 'Rayner Teo': 목록은 Rayner Teo 규칙을 찾지 못함. 확인된 출처는 Strategy Myth-Busting #10(인사이드 바 + EMA50, 4시간봉) | `src` 수정, EMA 50 이 출처 값 |
| engulf_ema | `src`의 'Riley Coleman, The Trading Channel': 목록은 두 채널의 규칙을 찾지 못함 | `src`를 '출처 미확인(유튜브 공통)'으로 |
| ema_ribbon_stoch | The Secret Mindset 귀속 미확인. 확인된 페이지('1 Minute Scalper')는 EMA 50/100, Stoch(5,3,3)이 20을 상향 돌파(기존은 %K/%D 교차), 청산 규칙 없음 | `src` 수정, 방아쇠를 20선 상향 돌파로 |
| stoch_rsi_macd | `src`가 Trading Rush 인데 목록은 Data Trader 영상·TradeIQ(SignalCave 정리)로 귀속. 진입 순서 자체가 미확인 기억 | `src` 수정, `desc`에 '기억에 의한 규칙' 표기 |
| triple_st | (`src`는 이미 수정됨, 아래는 손절 규칙만) Mel0nTek 포트는 세 SuperTrend 가 모두 상승이면 손절=중간선, 둘만 상승이면 손절=느린 선. 기존은 중간선이 하락이면 2ATR 손절 | 손절선을 포트대로 |
| ssl_ema200 | `src`의 'Trade Pro SSL 스캘핑': 목록에 Trade Pro 의 SSL 규칙은 없음(SSL 계열 출처는 Daily Investments, kevinmck100 등) | `src` 수정 |
| supertrend_ema200 | `src`의 'TradingLab 계열': 목록은 TradingLab 규칙을 복원하지 못함. 가장 가까운 출처는 SuperScalp Pro(SuperTrend 21×1.0 + EMA 50/100/200, 5분봉) | `src` 수정 |
| heikin_ema | `src`의 'The Secret Mindset 계열': 목록은 해당 채널 규칙을 복원하지 못함 | `src`를 '출처 미확인'으로 |
| psar_ema_macd, bb_rsi_rev, ichimoku_tk | `src`의 Trading Rush: 목록은 이 영상들의 규칙·승률을 확인하지 못함(MACD+200EMA 만 확인) | `src`에 '미확인' 표기 |
| hod_break | `src`의 'Bear Bull Traders ABCD': BBT 의 ABCD 는 C(지지) 근처에서 확인 봉 뒤 진입·손절=횡보 저가이지 D(당일 고가) 돌파 매수가 아님 | `src`에서 ABCD 삭제(a_a6_abcd 로 분리) |
| pmh_break, gap_go | Gap and Go(제3자 안내): 갭 상승일, 개장 30분 안의 프리장 고가 돌파, 손절=프리장 고가 아래 또는 첫 5분 저가. pmh_break 는 갭·시간 조건이 없고 gap_go 는 프리장 고가가 아닌 첫 5분 고가를 씀 | 둘을 합친 조건이 출처에 가까움 |
| red_to_green | 확인된 정의는 '전일 종가 아래에서 시작해 위로 올라섬(매수)'뿐. 기존은 반대 방향(매도)도 하고 시가 위치 조건이 없음 | `desc`에 표기 |
| vwap_reject | Aziz 의 'VWAP false breakout'은 이름만 확인됨(규칙 없음) | `src`에 '규칙은 작성자 해석' 표기 |
| chandelier (bt.chandelier) | everget 원본 기본값은 '종가로 극값 계산'(최고 종가−3ATR). bt.py 는 최고 고가·최저 저가를 씀 | 기본값을 종가 기준으로 바꾸거나 `desc`에 표기 |
| range_filter | 원 스크립트 신호는 '가격이 필터 위 + 필터 상승'이 반대 상태 뒤 처음 나올 때. 기존은 필터 방향 전환만 봄 | 가격>필터 조건 추가 |

## 결과를 크게 바꿀 수 있는 해석

1. **스톱·지정가 주문 → 다음 1분봉 시가 진입.** 엔진은 봉 중간 체결을 지원하지 않는다. '고가 돌파 즉시 매수'(School Run, Crabel 스트레치, 불 플래그, 마이크로 풀백, High 2 등)는 돌파가 일어난 봉이 끝난 뒤 다음 시가에 들어가고, '수준에 지정가'(FVG 변, 플랫탑 선, 20EMA 터치 등)는 수준에 닿은 봉이 끝난 뒤 다음 시가에 들어간다. 돌파 봉이 크게 뻗으면 실제보다 불리하게, 닿고 바로 반대로 가면 실제보다 유리하게 체결된다. 손절 폭이 좁은 기법(a_m2~a_m6, a_m4, a_i1, a_i3, a_i5, a_s8)일수록 영향이 크다.
2. **분할 청산·본절 이동 없음.** '절반 익절 후 본절'류는 한 목표에서 전량 청산으로 옮겼다. 두 목표면 첫 목표, 세 목표면 가운데 목표를 썼다(예외는 각 `desc`에 표시: a_a7 은 2차 목표인 당일 고가, a_s3 은 치트시트 평균 손익비에 맞춘 2R). a_y5 의 '1R 도달 시 본절'도 빠졌다.
3. **가격 손절이 없는 기법.** 출처 코드에 손절이 없어 신호 청산·장 마감 청산만 있는 것: a_a4_vwap_trend, a_a5_noise_area, a_a7_ema9_20_2m, a_y12_bb_buy_st, a_y26_hitman, a_y27_ce_zlsma_ha, a_y42_ssl_osc_3m, a_o7_ripster_clouds, a_c3_macd_rsi, a_t14_halftrend. 이들은 R 배수가 계산되지 않으므로 수익률(%)로만 비교해야 한다.
4. **출처에 없는 손절·익절을 채운 것.** a_y10(10봉 저가·1.5R: 목록 작성자의 대안), a_y15(PSAR 점·1.5R), a_y21(10봉 저/고가 손절), a_y36(외환 90틱 → 3xATR), a_p7(최근 4봉 저가), a_s2(2R), a_s4(횡보 폭의 2배). 이 값이 바뀌면 결과가 달라진다.
5. **봉 주기 선택.** 출처가 밝힌 주기가 1·2·3·5·15분이면 그대로, 30분·1시간이면 5분봉, 밝히지 않은 '스캘핑' 스크립트는 1분봉 또는 5분봉으로 정했다. 5분봉으로 '정한' 것: a_y5, a_y12, a_y15, a_y18, a_y22, a_y24, a_y27, a_y29, a_c13. 1분봉으로 정한 것: a_y37, a_c3, a_t14. 1시간봉 출처를 5분봉으로 옮긴 것은 없다(Pin Bar Magic 은 보류).
6. **'횡보'·'눌림'의 수치 정의.** SMB 계열(a_s2, a_s3, a_s4)은 '직전 N봉 고저폭이 그 전 당일 고저폭의 35% 이하'라는 목록 작성자의 정의를 썼고, Warrior 계열의 '쉼'은 '고가를 높이지 못한 봉', 불 플래그의 눌림은 '음봉 2~3개'로 정했다. 임계값(35%, 봉 수)에 따라 신호 수가 크게 달라진다.
7. **스윙(피벗) 판정.** 좌우 2봉 피벗을 쓰며 피벗 봉에서 2봉이 지나야 확정된다(a_a6, a_s7, a_s10, a_i3, a_y14, a_y17, a_y18, a_p3). 좌우 봉 수를 바꾸면 손절 위치와 신호가 달라진다.
8. **ICT 계열의 '유동성 수준'.** 전일 고저, 프리장 고저, 첫 30분 고저만 썼다(아시아·런던 세션 고저와 장중 스윙 고저는 쓰지 않음). 프리장 자료가 없으면 해당 수준은 빠진다.
9. **매수 전용 출처.** Warrior 계열(a_m2~a_m6, a_m4)과 freqtrade(a_y46, a_y51)는 출처대로 매수만 한다. 하락한 날에는 신호가 적거나 손실만 날 수 있다. 반대로 a_s2(갭 하락일 매도)와 a_c3(매도 진입)은 출처에 없는 대칭 확장이다.
10. **a_y36 의 매도 조건 수정.** 원 코드의 매도 조건('종가>상단 밴드')은 오타로 보여 매수와 대칭('종가>하단 밴드')으로 고쳤다. 코드 그대로면 매도는 거의 나오지 않는다.
11. **a_y15 의 이동평균 조건.** 스크립트 주석('가격이 두 이동평균 아래')과 실제 코드(종가>EMA200, 종가>SMA50, SMA50>EMA200)가 다르다. 코드를 따랐다.
12. **a_s6_rubberband 의 ATR 기준.** 치트시트가 ATR의 봉 주기를 밝히지 않아 5분봉 ATR14를 썼다. 일봉 ATR의 3배라면 SOXL에서 신호가 거의 없다.
13. **a_a5_noise_area 의 갭 보정**(상단 기준가=max(시가, 전일 종가))과 **a_p10_crabel_stretch 의 스트레치 공식**(10일 평균 '시가→가까운 극값' 거리)은 목록 작성자의 미확인 기억에 따른 것이다.
14. **a_a1/a_a2 의 'VWAP 상실' 손절**은 1분봉 종가 기준으로 옮겼고 보호 손절(범위 반대편)은 출처에 없는 추가다. **a_s9_base_hit** 의 '평평한 MACD' 수치, **a_p8_80_20** 의 1분봉 종가 회복 판정도 수치화한 해석이다.
15. **지표 초기값.** Coral Trend 와 Laguerre RSI 는 원 코드가 0에서 시작하는데 첫 종가에서 시작하도록 했다(초반 수십 봉만 다름). Hull Butterfly 의 기준선은 자료 시작부터의 누적 평균이라 표본 시작일에 따라 조금 달라진다.

## 실제 자료로 돌릴 때 필요한 이력

- 직전 14거래일 분봉: a_a5_noise_area. 직전 10거래일: a_p10_crabel_stretch. 표본 안의 전일 정규장: a_p8_80_20. 일봉 ATR14(`ctx["datr"]`): a_a3_orb5_dir_atr.
- 긴 이동평균: 5분봉 EMA/SMA200(a_y15, a_y26, a_c13), HMA180(a_y29), EMA150(a_y22), 15분봉 EMA100(a_y11), 2분봉 SMA200(a_p3), 10분봉 EMA50(a_o7), 1분봉 EMA200(a_y37). 표본이 2~3일뿐이면 이 기법들은 초반 값이 덜 수렴했거나 신호가 없다.
- 프리장 고저(`pmh`, `pml`)가 없으면 a_o6_pmh_retest 는 신호가 없고 a_s8, a_i1, a_i3, a_s2 는 그 수준만 빼고 돈다.
- 합성 자료에서 거래가 0건이었던 것: a_p8_80_20(전일 조건을 채운 날에 회복 신호가 없었음), a_s1_drive_pullback(강한 첫 5분봉이 나온 5일 중 2~3봉 눌림이 없었음), a_y11_braid_adx(ADX가 두 봉 연속 3.5 넘게 오르는 조건이 494봉 중 4번뿐). 조건을 풀면 신호가 나오는 것을 확인했으므로 드문 조건 때문이지 오류가 아니다.
