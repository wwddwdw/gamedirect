# 커뮤니티·레버리지 ETF 기법 목록(M01~M54) → 백테스트 기법 id 대응표

- 대상 목록: `community_and_letf_methods.md` (54개 항목)
- 새 기법 파일: `backtest/strategies_extra_c.py` (id가 모두 `c_`로 시작). 기존 기법은 `backtest/strategies.py`.
- 상태 표기: **구현** = 이 항목의 규칙을 그대로(또는 목록의 "Interp" 해석대로) 옮긴 기법 id / **중복** = 기존 기법과 사실상 같은 규칙 / **검증 불가** = 사유 표시.
- 목록에서 `[GitHub-read]`가 아닌 항목은 검색 요약만 본 것이라, 규칙 자체가 원문과 다를 수 있다.
- 집계: 54개 항목 중 새 기법이 하나 이상 있는 항목 46개(M31은 M05와 같은 기법을 공유), 기존 기법과 중복이라 새로 만들지 않은 항목 4개(M14, M27, M36, M54), 검증 불가 4개(M37, M39, M49, M50). 새 기법은 모두 70개. 구현한 항목 안에서도 일부 변형은 검증 불가다(M05의 선물 확인, M08 v2, M16의 TSI판, M24의 Back$ide 등, M32의 NQ 확인, M36의 Trend Surge — 표의 비고 참고).
- 합성 자료 점검: `BT_EXTRA=c`로 돌려 오류 0건, 미래 참조 차이 0건. 합성 자료에서 거래가 한 번도 없던 4개(`c_silver_bullet_sweep`, `c_smb_open_drive_rvol`, `c_hermes_vwap_rsi`, `c_ib_ext_fade_p617`)는 조건을 풀어 신호가 나오는 것을 확인했다(조건이 드문 것이지 오류가 아님).

## 1. 항목별 대응

| ID | 기법 (출처) | 상태 | 비고 |
|---|---|---|---|
| M01 | 상대강도 + SPY 추세선 돌파 (r/RealDayTrading "A Simple Strategy") | 구현: `c_rdt_rs_trendline` | 목록의 해석을 코드로 옮김. SPY 대신 QQQ. QQQ 자료가 없으면 거래 없음. 원문은 개별 종목용이고 손절 규칙이 없음 |
| M02 | RS/RW 기본 셋업: VWAP·8EMA 반등 뒤 고점 기준 AVWAP 돌파 (r/RealDayTrading) | 구현: `c_rdt_avwap_hod` | 목록의 해석. "L+/H-" 표기와 피봇 손절은 요약에 설명이 없어 뺌 |
| M03 | VWAP 쪽 규칙 + 일봉 하이킨아시 2일 연속 (r/RealDayTrading, 필터 묶음) | 구현: `c_rdt_avwap_hod_ha` | 단독 진입 규칙이 아니라 필터라서 M02 진입에 얹은 변형으로 구현. VWAP 쪽 규칙은 `c_rdt_avwap_hod`, `c_rdt_rs_trendline`에도 들어 있음 |
| M04 | VWAP 추세 추종 (Zarattini·Aziz 2023) | 구현: `c_vwap_trend_za`, `c_vwap_trend_za_5m` | 기존 `vwap_cross`는 다른 규칙(5봉 조건·2R)이라 따로 구현 |
| M05 | 첫 5분봉 방향 ORB와 변형 (Zarattini·Aziz) | 구현: `c_orb5_dir_10r`(기본), `c_orb5_dir_atr5`(변형 a·e), `c_orb5_dir_volgate`(변형 d) | 변형 b는 M31과 같음. 변형 c(09:25 NQ 선물 봉 색)는 **검증 불가: 없는 자료 필요**(선물·프리장 분봉). 기존 `orb5_zarattini`는 다른 논문 규칙(2절 참고) |
| M06 | 고전 ORB: 5/15/30/60분 범위 밖 첫 종가 | 구현: `c_orb15_tsb`(GitHub 규칙 그대로), `c_orb30_atrwidth`(ATR 폭 필터) / 기존 `orb5`, `orb15`, `orb30`, `orb5_opp_1r`, `ib60` | VIX 필터판(Lay Quant)은 VIX 자료가 없어 뺌 |
| M07 | ORB 돌파 뒤 첫 VWAP 눌림 ("viral reel") | 구현: `c_orb30_vwap_pullback` | 범위 길이·"최근 범위"는 목록의 해석 |
| M08 | ORB 되돌림(리테스트) | 구현: `c_orb30_retest_p617`(v1, Prat617) / 기존 `orb5_retest`(5분 범위판) | v2(dws-data, 시가 범위 거래량 프로파일 되돌림)는 **검증 불가: 기계적으로 옮길 수 없음**(임계값·어느 레벨·필터가 README에 없음) |
| M09 | VWAP 반등·거부 캔들 눌림 | 구현: `c_vwap_bounce_p617`(Prat617) / 기존 `vwap_pullback`(30분 이상 VWAP 위 조건과 비슷한 15봉 조건), `vwap_reject` | useThinkScript의 "스토캐스틱 2개 동시 과매도"는 설정값이 없어 뺌 |
| M10 | VWAP 표준편차 밴드 역추세 | 구현: `c_vwap_2sd_touch_once`(b), `c_vwap_z18_p617`(c) / 기존 `vwap_2sd_fade`(a와 같음) | (d) "VWAP 아래 N틱"은 N이 없어 뺌 |
| M11 | EMA 9/21(9/20) 교차 계열 | 구현: `c_ema9_21_200_tsb`(a), `c_ema9_dip_vwap`(b) / 기존 `ema9_20`, `ema8_21`, `ema9_20_vwap`(d와 비슷, ADX 기준값은 출처에 없음), `vwap_ema9_cross`(c와 비슷: 9EMA·VWAP 교차) | |
| M12 | MACD 0선 아래 교차 + 200EMA | 중복: `macd_200ema`, `macd_200ema_5m`와 사실상 같음 / 구현: `c_macd_200ema_15m_tsb`(출처 기본인 15분봉, 최소 0.5ATR 손절) | |
| M13 | RSI 일반 다이버전스 | 구현: `c_rsi_div_tsb` | 5분봉 적용(출처 기본 15분) |
| M14 | SuperTrend 전환 | 중복: `supertrend`, `supertrend_5m`와 사실상 같음 | 출처는 손절=전환 봉의 선 값, 목표 1R/2R/3R(기존은 추적 손절·반전) |
| M15 | 스윙 레벨 돌파 뒤 되돌림 | 구현: `c_break_retest_tsb` | |
| M16 | 프리장 고가/저가 돌파(되돌림 포함) | 구현: `c_pm_break_5m_close`, `c_pm_break_retest` / 기존 `pmh_break`(1분봉 종가판) | a1cturner의 TSI·MACD·EMA 정렬판은 **검증 불가: 기계적으로 옮길 수 없음**(지표 설정·정렬 조건 미기재) |
| M17 | 전일 고가/저가 스윕 뒤 복귀 | 구현: `c_pd_sweep_tsb_15m`(TSB), `c_pd_sweep_p617`(Prat617) / 기존 `reddog`(3봉 창, 프리장 레벨 포함) | |
| M18 | Red-to-green / green-to-red | 구현: `c_r2g_vol_pdh` / 기존 `red_to_green` | 거래량 조건·전일 고가 목표를 넣은 "검증 가능한 판" |
| M19 | 3봉·4봉 플레이 | 구현: `c_four_bar_play`(4봉) / 중복: 3봉은 기존 `three_bar_play`와 사실상 같음 | 수치는 모두 목록의 해석 |
| M20 | TheStrat 조합 | 구현: `c_strat_212_rev`, `c_strat_212_cont`, `c_strat_312`, `c_strat_22_rev`, `c_strat_212_rev_ftfc` / 기존 `inside_bar`(TheStrat 밖의 인사이드 바 규칙) | |
| M21 | ICT Silver Bullet | 구현: `c_silver_bullet_sweep`(v2) / 기존 `fvg_silver`(v1) | v2의 "09:00 1시간 봉"은 프리장 분봉이 없어 09:30~10:00 고저로 대체 |
| M22 | 마이크로 풀백 / Gap-and-Go (Warrior 계열) | 구현: `c_micro_pullback_hod` / 기존 `ema9_pullback`, `gap_go` | 소형주 조건(유통주식·뉴스·갭 스캔)은 ETF에 적용 불가 → 가격 부분만 |
| M23 | Andrew Aziz 플레이북 | 구현: `c_aziz_920_2m`(a), `c_abcd_flag_1m`(b) / 기존 `orb5`(c), `vwap_reject`·`red_to_green`·`hod_break`·`bull_flag_5m`(d에 이름만 나온 것들) | |
| M24 | SMB Capital 스캘프 | 구현: `c_fashionably_late_strict`, `c_smb_open_drive_rvol` / 기존 `vwap_ema9_cross` | Back$ide·Hitchhiker·Second Chance는 **검증 불가: 기계적으로 옮길 수 없음**(요약에 규칙이 거의 없음) |
| M25 | "노이즈 영역" 장중 모멘텀 (Zarattini·Aziz·Barbon) | 구현: `c_noise_area_base`, `c_noise_area_vwap` | 14세션 평균. 표본 초반은 2절·3절 참고 |
| M26 | NAS100 "깨지지 않는 전략" (Algovibes, Darthh 재현) | 구현: `c_nas_noise_breakout` | |
| M27 | Raschke Holy Grail | 중복: `holy_grail`와 사실상 같음 | 2절 참고(ADX "상승 중" 조건) |
| M28 | freqtrade 커뮤니티 스캘프 묶음 | 구현: `c_ft_scalp_1m`, `c_ft_cluc_5m`, `c_ft_macd_cci_5m`, `c_ft_quickie_5m`, `c_ft_simple_5m`, `c_ft_adxmom_5m` / 중복: BbandRsi는 기존 `bb_rsi_rev`와 진입이 사실상 같음(청산만 RSI>70) | 모두 매수 전용(출처 그대로) |
| M29 | useThinkScript 1분 스캘프 | 구현: `c_ema10_scalp_halfatr` | 신호 봉 정의는 목록의 해석. 프리장 고가+TSI판은 M16 참고 |
| M30 | SOXL 노이즈 밴드 + VWAP, 20분 간격 (Maxlovinger) | 구현: `c_soxl_noise_vwap_20m` | SOXL 전용 규칙 |
| M31 | TQQQ 첫 1분봉 5개 방향 (Concretum) | 구현: `c_orb5_dir_10r`(H/L 손절·10R), `c_orb5_dir_atr5`(ATR 5% 손절) | M05와 같은 규칙 |
| M32 | 기초지수 신호로 3배 ETF 매매 | 구현: `c_idx_trend_switch`(QQQ/SQQQ 봇 → SOXL/SOXS), `c_soxl_pml_qqq_soxx`(Medium 글) | NQ 09:25 봉 확인은 **검증 불가: 없는 자료 필요**. TradersPost 글은 진입 규칙이 없음 |
| M33 | 불/베어 펀드 양쪽 역지정가 (Elite Trader) | 구현: `c_pair_flip_buystop` | 0.10달러 추적 손절은 1분봉으로 순서를 알 수 없어 근사 |
| M34 | SOXL 1분봉 VWAP+RSI 역추세 ("Hermes" 봇) | 구현: `c_hermes_vwap_rsi` | 매수 전용 |
| M35 | SOXL 1분봉 10분 ORB 모멘텀 ("WQ Brain" 봇) | 구현: `c_wq_orb10` | |
| M36 | SOXL SuperTrend 계열 | 중복: 버클리 캡스톤판(5분봉 ST 11/3.2)은 `supertrend_5m`(10/3)과 파라미터만 다름 / Trend Surge v4.2·v3.0.2는 **검증 불가: 장중 단타가 아님**(45분봉 스윙, VIX 필요) | 가장 가까운 장중판은 기존 `supertrend_ema200` |
| M37 | 고정 폭(센트·%) 브래킷 스캘프 | 검증 불가: 기계적으로 옮길 수 없음(진입 규칙이 없음) | %브래킷은 `c_idx_trend_switch`(1%/2%), `c_wq_orb10`(2.5%/4%), `c_hermes_vwap_rsi`, `c_ft_scalp_1m`에 각각 들어 있음 |
| M38 | 장 막판 모멘텀·레버리지 ETF 리밸런싱 | 구현: `c_rebal_flow_1530`(±3% 조건) / 기존 `intraday_mom`(Gao 부호 규칙) | |
| M39 | "SOXL Breakout" 트레이딩뷰 지표 | 검증 불가: 전용 지표(규칙을 못 읽음, 09:25 프리장 봉 필요) | |
| M40 | SOXL 재량 레벨 아이디어 (VWAP 아래로 꺾이면 매도) | 구현: `c_soxl_vwap_rollover` | 목록의 해석 |
| M41 | Crabel 스트레치 ORB (+NR4/NR7/인사이드 데이) | 구현: `c_crabel_stretch`, `c_crabel_stretch_nr` | 일봉은 표본 안 정규장 봉으로 계산(직전 10세션 필요) |
| M42 | Mark Fisher ACD | 구현: `c_acd_a_c` | 목록의 해석 |
| M43 | Elite Trader 15분 시가 범위 스캘프 | 구현: `c_or15_scalp_1min` | 1분 시간 손절이라 결과는 근사 |
| M44 | Trade2Win 5분 범위 중간값 + 실패 돌파 | 구현: `c_t2w_failed_break_pivot` | 지정가 체결을 다음 시가 진입으로 근사 |
| M45 | 갭 메우기 (Forex Factory 규칙) | 구현: `c_gap_fade_ff` / 기존 `gap_fade`(큰 갭만 거래하는 다른 규칙) | 기준값 ×3 (목록의 해석) |
| M46 | Forex Factory 5분 시스템 (50SMA 각도 + 10/21EMA 구간) | 구현: `c_ff_5min_sma50_zone` | 목록의 해석 |
| M47 | Initial Balance 계열 | 구현: `c_ib_break_pullback`, `c_ib_low_reclaim_vwap`, `c_ib_ext_fade_p617` / 기존 `ib60` | |
| M48 | Kenny Glick 이중 VWAP 갭 반전 | 구현: `c_dual_vwap_gap_rev` | 프리장 분봉이 없어 2일 VWAP을 전일 정규장 시가부터 계산 |
| M49 | Quantified Strategies 7개 셋업 | 검증 불가: 전용·유료 자료(7개 중 5개 규칙이 유료 구간) | 공개된 두 개는 M25(`c_noise_area_*`)와 M05d(`c_orb5_dir_volgate`)로 따로 구현 |
| M50 | NYSE TICK 극단값 역추세 | 검증 불가: 없는 자료 필요($TICK) | |
| M51 | 오버나이트 고가/저가 첫 접촉 역추세 | 구현: `c_overnight_fade_first_touch` | 손절 폭은 출처에 없음(해석). 같은 저장소의 다른 기법들은 규칙·결과가 README에 없어 뺌 |
| M52 | Raschke "Anti" (3-10 오실레이터) | 구현: `c_raschke_anti` | 오실레이터 구성은 통상 정의를 씀(요약에 없음) |
| M53 | 카마릴라 H3/L3 역추세, H4/L4 돌파 | 구현: `c_camarilla_h3l3_fade`, `c_camarilla_h4l4_break` / 기존 `camarilla` | 2절 참고 |
| M54 | 플로어 피봇 (P/R1/S1) | 중복: `pivot_bounce`와 사실상 같음 | 목록에 완전한 규칙·공식 출처가 없음 |

## 2. 기존 구현 수정 제안

`strategies.py`는 고치지 않았다. 아래는 이 목록(M01~M54)이 전하는 출처 규칙과 비교했을 때의 차이다. 다른 목록(유튜브·국내)을 근거로 만든 기법일 수 있으므로, "출처 표기"에 관한 항목은 그쪽 목록과 한 번 더 대조해야 한다.

| 기존 id | 차이 | 고칠 내용 |
|---|---|---|
| `vwap_ema9_cross` | SMB 치트시트 문구는 "**우상향하는** 9EMA가 **평평하거나 우하향하는** VWAP을 교차", 시간대는 10:00~13:30. 기존은 기울기 조건과 시간 제한이 없고 개장 10분 뒤부터 모든 교차에 진입 | 기울기·시간 조건 추가(그렇게 만든 것이 `c_fashionably_late_strict`). 손절·목표의 "측정 이동" 공식은 치트시트 요약에 없고 목록 작성자의 기억(미검증)이라는 점을 desc에 적을 것 |
| `open_drive` | src가 "SMB Capital 'Opening Drive'"인데, 이 목록의 SMB 자료에서 Opening Drive는 "상대거래량 2배 초과 종목이 거래량을 싣고 당일 고가를 돌파, 손절=직전 높아진 저점"이다. 기존 규칙(첫 5분이 강하면 09:35 진입, 범위 중간 손절, 2R)은 이 목록에 없다 | src를 다른 근거로 바꾸거나 규칙을 바꿀 것(목록 문구에 가까운 것이 `c_smb_open_drive_rvol`) |
| `orb5_zarattini` | 이름·desc가 "첫 봉 방향, 종가 청산"이라 M05(QQQ/TQQQ 논문: 돌파를 기다리지 않고 09:35 시가 진입, 손절=첫 봉 끝, 10R)와 혼동된다. 기존 규칙(첫 봉 고가 돌파 시 진입, 손절=일봉 ATR의 10%)은 같은 저자들의 다른 논문(Stocks in Play)의 것으로 보이며(이 목록에는 그 논문의 규칙이 실려 있지 않아 내 배경지식에 따른 판단 — 원문 확인 필요), 그 논문의 핵심인 상대거래량 상위 종목 선별은 빠져 있다 | 원문을 확인한 뒤 desc에 "Stocks in Play 논문판, 종목 선별 제외"라고 밝힐 것. M05 본래 규칙은 `c_orb5_dir_10r`, `c_orb5_dir_atr5` |
| `orb1`, `orb5`, `orb15`, `orb30`, `orb5_opp_1r` | M06의 GitHub 규칙은 "하루 한 번, 첫 이탈만"인데 기존은 매수·매도를 따로 첫 1회씩 허용해 하루 2회(양방향)까지 나온다. 11:30(30분은 12:30) 진입 마감도 출처에 없다 | 하루 1회로 제한하거나 desc에 "방향별 1회"라고 적을 것(문구 그대로는 `c_orb15_tsb`) |
| `red_to_green` | M18의 검증 가능한 판은 "거래량이 직전 1분봉 이상인 첫 종가 돌파, 손절=돌파 봉 저가(또는 전일 종가 바로 아래), 목표=전일 고가", 매도 쪽은 "전일 저가가 2R 이상 떨어져 있을 때만". 기존은 거래량 조건이 없고 손절=최근 5봉·익절 2R | `c_r2g_vol_pdh`로 대체하거나 병기 |
| `camarilla` | 레벨 공식(H3=종가+0.275×범위, H4=+0.55×범위)은 맞다. 다만 M53은 역추세 손절을 H4/L4 바로 밖, 목표를 안쪽 레벨로, 돌파는 "H4 위 종가 + 20EMA 위", 손절=H3, 14:00 이후는 레벨의 힘이 약해짐, 3번 넘게 닿은 레벨은 건너뜀이라고 전한다. 기존은 1.5ATR 손절·1.5R, 돌파는 최근 5봉 손절·2R, 20EMA 조건 없음 | 레벨 기준 손절·목표와 20EMA·시간 조건 추가(`c_camarilla_h3l3_fade`, `c_camarilla_h4l4_break`) |
| `gap_fade` | M45의 포럼 규칙은 정반대 구간을 거래한다: 작은 갭만(ES 0.5% 이하, 3배 ETF로는 약 1.5%) 메우기를 노리고 0.75%(≈2.25%) 넘는 갭은 건너뛴다. 목록의 통계도 큰 갭일수록 당일에 덜 메워진다(1~2% 갭 35%). 기존은 1% 이상 갭만 거래하고 09:35에 진입 | 갭 크기 조건을 뒤집은 판을 함께 볼 것(`c_gap_fade_ff`). 기존 src("r/Daytrading 'gap fill', John Carter")는 이 목록으로 확인되지 않음 |
| `intraday_mom` | Gao 외 규칙(전일 종가→10:00 부호로 15:30 진입, 종가 청산)과 같지만 3% 손절은 논문에 없다 | desc에 "손절 3%는 추가한 것"이라고 적거나 제거 |
| `holy_grail` | M27은 "ADX(14)>30**이고 상승 중**"이며 손절 규칙은 출처에 없다(목록 해석: 닿은 봉의 저가 아래). 기존은 "상승 중" 조건이 없고 손절=최근 5봉 저가 | ADX 상승 조건 추가, 손절이 해석임을 표시 |
| `reddog` | M17 TSB 규칙은 "첫 이탈 봉을 포함해 4봉 안에 복귀, 레벨당 하루 1회, 정오까지". 기존은 3봉 창이고 횟수·시간 제한이 없어 같은 레벨에서 여러 번 진입한다 | 차이를 desc에 적을 것(문구 그대로는 `c_pd_sweep_tsb_15m`) |
| `fvg_silver` | M21 v1의 손절은 "FVG의 먼 쪽 끝"인데 기존은 갭을 만든 첫 봉의 저가/고가(더 멀다) | 손절을 FVG 먼 쪽 끝으로 하거나 desc에 차이 표시 |
| `supertrend`, `supertrend_5m` | M14 GitHub 규칙은 "전환 봉에서 진입, 손절=그 봉의 선 값, 목표 1R/2R/3R"(1시간봉 기본). 기존은 목표 없이 선을 따라가며 상시 반전 | 청산 방식이 다르다는 점을 desc에 표시 |
| `three_bar_play` | src의 "Jared Wesley(Live Traders)" 본인 설명은 찾지 못했고 제3자 설명(TradingSim, TradingView 스크립트)에 근거한다(목록 M19) | src를 "Velez·Wesley 계열(제3자 설명)"로 |
| `ib60` | M47이 전하는 IB 규칙은 되돌림 진입·IB 폭 필터·IB 폭의 0.5배 목표 등이고, 기존의 "돌파 즉시 진입, 목표=IB 폭"은 이 목록에 출처가 없다(목록은 futures.io 글을 열지 못했다고 밝힘) | src를 확인하거나 "일반 관례"로 표기 |
| `pmh_break` | M16은 "3분/5분봉 종가가 범위 밖", 손절은 "반대 방향 종가". 기존은 1분봉 종가·최근 5봉 손절·2R | 차이를 desc에 표시(`c_pm_break_5m_close`) |
| src에 "r/Daytrading"이 들어간 기법 전반 | 이 목록 작성 때 r/Daytrading 원문은 열리지 않았다(r/RealDayTrading 미러만 확인). 이 목록만으로는 그 표기를 뒷받침할 수 없다 | 다른 목록에 근거가 없으면 "커뮤니티 통용" 정도로 낮출 것 |

## 3. 결과를 크게 바꿀 수 있는 해석 선택

1. **역지정가·지정가 진입을 "종가 확인 뒤 다음 시가"로 옮김.** 엔진 제약이다. 돌파형(`c_crabel_stretch*`, `c_or15_scalp_1min`, `c_four_bar_play`, `c_strat_*`, `c_micro_pullback_hod`, `c_pair_flip_buystop`)은 실제보다 늦고 불리한 가격에, 지정가형(`c_t2w_failed_break_pivot`, `c_ib_break_pullback`, `c_vwap_2sd_touch_once`, `c_overnight_fade_first_touch`)은 지정가와 다른 가격에 체결된다. 손절·목표 폭이 좁은 기법일수록 영향이 크다.
2. **1분 안의 순서를 알 수 없는 기법.** `c_pair_flip_buystop`(0.1달러 추적 손절), `c_or15_scalp_1min`(1분 시간 손절, ±0.2%), `c_ema10_scalp_halfatr`(0.5ATR 목표)은 1분봉으로는 근사치일 뿐이다. 엔진은 같은 봉에서 손절과 익절이 겹치면 손절로 본다.
3. **과거 세션 수.** 노이즈 밴드(`c_noise_area_*`, `c_nas_noise_breakout`), 개장 거래량(`c_orb5_dir_volgate`), 상대거래량(`c_smb_open_drive_rvol`)은 출처가 14세션 평균인데, 표본 초반에는 5~13세션 평균으로 대체했고 5세션 미만인 날은 신호가 없다. 검증일(12월 17일)은 14세션을 쓴다. `c_ib_ext_fade_p617`은 출처의 20세션 대신 있는 만큼(최대 20) 쓴다. `c_crabel_stretch*`는 10세션이 꼭 있어야 해서 표본 11일째부터, `c_acd_a_c`는 6일째부터 신호가 난다. 그래서 "다른 날" 비교 표본은 기법마다 날짜 수가 다르다.
4. **3배 ETF 환산.** 지수·선물용 수치를 3배 했다: 갭 기준(`c_gap_fade_ff`: 0.06%/1.5%/2.25%), IB 폭 필터(`c_ib_break_pullback`: 0.9~4.5%), NQ 20포인트 손절(`c_ib_low_reclaim_vwap`: 0.3%), ES 1포인트(`c_or15_scalp_1min`: 0.2%). SOXL은 반도체 지수 3배라 나스닥·S&P의 3배보다 변동이 더 커서, 이 환산으로도 필터가 대부분의 날을 걸러내거나 손절이 너무 좁을 수 있다.
5. **출처에 없는 손절·목표를 채운 곳.** `c_orb30_atrwidth`(반대편 손절·2R), `c_ema9_dip_vwap`(2R), `c_vwap_z18_p617`(목표=VWAP), `c_overnight_fade_first_touch`(0.5%), `c_smb_open_drive_rvol`(2R), `c_soxl_pml_qqq_soxx`(2R), `c_raschke_anti`(최근 5봉 손절), `c_camarilla_h3l3_fade`(목표=반대편 L3/H3). TSB 계열의 "1R/2R/3R"은 모두 2R(MACD는 1.5R)로 통일했다.
6. **손절이 아예 없는 기법.** 출처에 손절이 없으면 넣지 않았다: `c_vwap_trend_za*`, `c_noise_area_*`, `c_soxl_noise_vwap_20m`, `c_vwap_2sd_touch_once`, `c_rdt_*`, `c_pm_break_5m_close`, `c_aziz_920_2m`, `c_t2w_failed_break_pivot`, `c_rebal_flow_1530`, `c_ft_macd_cci_5m`, `c_ft_quickie_5m`, `c_ft_simple_5m`, `c_ft_adxmom_5m`. 이들은 결과표의 위험 대비 수익(R)이 비어 있고, 하루 손실이 클 수 있다.
7. **매수 전용과 대칭.** 출처가 매수 전용이라고 밝힌 것(`c_ft_*`, `c_hermes_vwap_rsi`, `c_ib_low_reclaim_vwap`, `c_soxl_pml_qqq_soxx`, `c_t2w_failed_break_pivot`)은 매수만 한다. 하락한 날에는 신호가 없거나 불리하다. 출처가 매수 쪽만 설명했지만 대칭이 자연스러운 것(`c_micro_pullback_hod`, `c_abcd_flag_1m`, `c_rdt_*`, `c_soxl_vwap_rollover`, `c_dual_vwap_gap_rev`)은 매도(=SOXS 매수)도 넣고 desc에 적었다.
8. **봉 주기.** 출처 기본이 15분·1시간봉인 TSB 규칙을 5분봉에 적용했다(`c_rsi_div_tsb`, `c_break_retest_tsb`, `c_ema9_21_200_tsb`). 15분봉 그대로 둔 것은 `c_macd_200ema_15m_tsb`, `c_pd_sweep_tsb_15m`. 15분봉 200EMA는 약 8세션이 지나야 안정된다.
9. **다른 종목.** SPY 자리에 QQQ를 썼다(`c_rdt_rs_trendline`, `c_idx_trend_switch`). `c_rdt_rs_trendline`의 베타는 표본 안 이전 날들로 추정하므로 표본 3일째부터 신호가 난다. QQQ·SOXX·SOXS 자료가 없으면 해당 기법은 거래가 0건으로 나온다(오류 아님).
10. **프리장 분봉이 없어 바꾼 것.** `c_silver_bullet_sweep`(09:00 1시간 봉 → 09:30~10:00 고저), `c_dual_vwap_gap_rev`(전일 프리장 시가 기준 → 전일 정규장 시가 기준), `c_pd_sweep_tsb_15m`(03:00~09:30 구간 제외, 프리장에서 이미 넘은 레벨은 제외), `c_overnight_fade_first_touch`(오버나이트 고저 → 프리장 고저).
11. **Prat617 저장소의 시간표를 적용하지 않음.** 같은 저장소의 안내(10:00까지 대기, IB 역추세는 10:30~11:30, VWAP 반등은 10:30~12:30·14:00~15:45)는 개별 규칙이 아니라 안내라서 넣지 않았다. 넣으면 `c_vwap_bounce_p617`, `c_ib_ext_fade_p617`, `c_vwap_z18_p617`의 거래 수가 줄어든다.
12. **재진입 제한.** `c_ema10_scalp_halfatr`에는 출처에 없는 "청산 후 10분 대기"를 넣었다(없으면 합성 자료에서 하루 80회 넘게 거래). `c_ft_*`와 `c_idx_trend_switch`는 조건이 유지되는 동안 청산 직후 다시 진입한다(원 봇의 동작 방식).
13. **하루 횟수 제한은 신호 기준.** "하루 3회까지"(`c_vwap_bounce_p617`, `c_vwap_z18_p617`, `c_ff_5min_sma50_zone`)·"2회까지"(`c_pd_sweep_p617`)는 체결이 아니라 신호 개수로 셌다. 보유 중에 나온 신호도 횟수에 들어가 실제 거래는 더 적을 수 있다.
14. **변동성 목표 비중·분할 청산·본전 손절은 반영하지 않음.** 엔진이 한 번에 전량 진입·청산만 하므로 `c_noise_area_*`의 비중 조절, Silver Bullet·IB 탈환의 본전 이동, Aziz·SMB의 분할 청산은 빠졌다.
15. **중간부터 받은 날은 과거 통계에서 뺌.** 분봉이 09:30부터 있지 않은 날은 시가·누적 거래량·일중 범위가 틀리므로 "과거 n세션" 계산(노이즈 밴드, 개장 거래량, 상대거래량, Crabel 스트레치, ACD, 일봉 하이킨아시, 2일 VWAP)에 넣지 않는다. 지금 `data/` 폴더의 12월 16일(12:21부터)이 여기에 해당한다. 그런 날 자체에는 신호가 날 수 있다.
16. **"최근 n봉" 손절은 당일 봉만 사용.** `c_ema9_21_200_tsb`, `c_macd_200ema_15m_tsb`의 "최근 10봉 저가/고가"와 `c_orb30_vwap_pullback`의 "최근 범위"는 전날 봉으로 넘어가지 않게 했다(공용 `build`의 swing 손절과 같은 방식). 장 초반에는 봉이 적어 손절이 출처보다 가깝다.
17. **지금 있는 실제 자료로는 상당수가 신호를 낼 수 없음.** `data/`에는 12월 16일 오후와 17일 이틀뿐이고, 프리장 분봉이 없으며, 분봉이 1분에 가격 하나로 만든 것이라 꼬리가 없다(`data_note.md`). 그래서 (가) 과거 여러 세션이 필요한 기법(3번·15번 항목), (나) 프리장 고저가 필요한 기법(`c_pm_break_*`, `c_overnight_fade_first_touch`, `c_soxl_pml_qqq_soxx`)은 17일에 거래가 0건이고, (다) 꼬리·봉 범위·ATR에 기대는 기법(`c_vwap_bounce_p617`, `c_vwap_z18_p617`, `c_four_bar_play`, `c_strat_*`, `c_silver_bullet_sweep`, ATR 손절·목표 전부)은 값이 실제와 다르다. 0건은 "기법이 안 통했다"가 아니라 "자료가 없어 판정 못 함"으로 읽어야 한다.
