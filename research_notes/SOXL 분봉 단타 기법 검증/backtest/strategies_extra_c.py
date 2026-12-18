"""커뮤니티·레버리지 ETF 목록(community_and_letf_methods.md, M01~M54)에서
strategies.py에 아직 없는 기법을 규칙으로 옮긴 추가 모듈.

- id는 모두 c_ 로 시작한다.
- desc의 "해석:" 뒤는 출처 문장이 아니라 목록 작성자의 기계적 해석(Interp)이거나, 엔진 제약 때문에 바꾼 부분이다.
- 엔진은 봉 종가에서 판단해 다음 1분봉 시가에 진입하므로, 출처가 역지정가(buy stop)·지정가 진입인 기법은
  '종가가 그 가격을 넘으면 다음 시가 진입'으로 옮겼다(각 desc에 표시).
- 과거 세션 통계(시각별 평균 변동, 시각별 거래량, 일봉 범위)는 모두 '당일보다 앞선 날'만 쓴다.
"""
from __future__ import annotations

import warnings

import numpy as np
import pandas as pd

from strategies import *  # noqa: F401,F403
from bt import Plan, Sig, adx, atr, bbands, cci, ema, macd, rsi, sma, stoch, supertrend, true_range  # noqa: F401


# ------------------------------------------------------------ 공통 도구
def day_slices(F):
    """[(시작, 끝)] 날짜별 봉 구간."""

    def calc():
        st = np.flatnonzero(F.is_first)
        return list(zip(st.tolist(), np.r_[st[1:], len(F)].tolist()))

    return F.ind("c_slices", calc)


def dfirst(F, arr):
    """그날 첫 봉의 값을 그날 모든 봉에 붙인다."""
    return pd.Series(np.asarray(arr, float)).groupby(F.day).transform("first").to_numpy()


def dcumsum(F, arr):
    return pd.Series(np.asarray(arr, float)).groupby(F.day).cumsum().to_numpy()


def prior_tod_mean(F, arr, look=14, minp=5):
    """같은 시각(개장 후 같은 번째 봉)의 값을 직전 look개 세션에 대해 평균한다(당일 제외).
    직전 세션이 minp개보다 적으면 NaN."""
    nb = 390 // F.n
    nd = int(F.day.max()) + 1
    M = np.full((nd, nb), np.nan)
    M[F.day, bso(F)] = np.asarray(arr, float)
    out = np.full_like(M, np.nan)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        for d in range(nd):
            lo = max(0, d - look)
            if d - lo >= minp:
                out[d] = np.nanmean(M[lo:d], axis=0)
    return out[F.day, bso(F)]


def noise_bands(F, look=14, minp=5, mult=1.0):
    """Zarattini·Aziz·Barbon '노이즈 영역'. sigma_t = 직전 look세션의 |그 시각 종가/그날 시가-1| 평균.
    상단 = max(당일 시가, 전일 종가)*(1+mult*sigma), 하단 = min(...)*(1-mult*sigma)."""

    def calc():
        do, pdc = F.ctx["dopen"], F.ctx["pdc"]
        sig = prior_tod_mean(F, np.abs(F.c / do - 1), look, minp)
        return np.fmax(do, pdc) * (1 + mult * sig), np.fmin(do, pdc) * (1 - mult * sig)

    return F.ind(("c_noise", look, minp, mult), calc)


def daily_from_frame(F):
    """표본 안의 정규장 일봉 (o, h, l, c): 날짜 번호로 색인. 당일 값은 장중에 쓰면 안 된다(전일까지만 사용)."""

    def calc():
        g = pd.DataFrame({"o": F.o, "h": F.h, "l": F.l, "c": F.c}).groupby(F.day)
        return g["o"].first().to_numpy(), g["h"].max().to_numpy(), g["l"].min().to_numpy(), g["c"].last().to_numpy()

    return F.ind("c_daily", calc)


def swing_conf(F, w):
    """(lo, hi): lo[i]가 참이면 i-w번째 봉이 좌우 w봉 기준 스윙 저점이고, 봉 i의 종가에서 확정된다."""

    def calc():
        k = 2 * w + 1
        return shf(F.l, w) == rmin(F.l, k), shf(F.h, w) == rmax(F.h, k)

    return F.ind(("c_sw", w), calc)


def tsb_stop(F, raw_long, raw_short, k=0.5):
    """TradingSignalBot 규칙: 손절은 신호 봉 종가에서 최소 k*ATR(14) 떨어져야 한다."""
    a = A(F)
    return np.minimum(np.asarray(raw_long, float), F.c - k * a), np.maximum(np.asarray(raw_short, float), F.c + k * a)


def wicks(F):
    bd = np.maximum(np.abs(F.c - F.o), 1e-9)
    return bd, np.minimum(F.o, F.c) - F.l, F.h - np.maximum(F.o, F.c)


def sma_tr(F, n):
    return F.ind(("c_smatr", n), lambda: N(sma(true_range(F.df), n)))


NOSTOP = "none"  # build()에 넘기면 손절 없이 신호만 만든다


# ============================================================ M04 VWAP 추세 추종
def _vwap_trend(F):
    vw, _ = VW(F)
    sgn = np.sign(F.c - vw)
    prev = shf(sgn)
    prev[F.is_first] = 0.0
    L, Sx = (sgn > 0) & ~(prev > 0), (sgn < 0) & ~(prev < 0)
    return Plan(build(F, L, Sx, stop=NOSTOP, rr=0, tag="vwtrend"), reverse=True, cutoff_tod=387, flat_tod=388)


@strat("c_vwap_trend_za", "VWAP 추세 추종 (위면 매수·아래면 매도, 상시 반전)", "VWAP",
       "Zarattini·Aziz 'VWAP: the Holy Grail'(2023), QuantConnect 재현", 1,
       "1분봉 종가가 세션 VWAP(09:30 시작) 위면 매수, 아래면 매도(=SOXS). 교차할 때마다 반전해 항상 보유. "
       "첫 진입은 개장 1분 뒤, 15:59 강제 청산. 손절·익절 없음(출처 그대로). 하루 십수 회 거래라 비용에 매우 민감")
def c_vwap_trend_za(F):
    return _vwap_trend(F)


@strat("c_vwap_trend_za_5m", "5분봉 VWAP 추세 추종 (상시 반전)", "VWAP",
       "Zarattini·Aziz VWAP 추세 규칙의 5분봉판(Vestinda SOXL 글이 1·5분봉을 함께 언급)", 5,
       "5분봉 종가가 세션 VWAP 위면 매수, 아래면 매도. 교차마다 반전, 15:59 강제 청산, 손절·익절 없음. 해석: 5분봉 적용은 SOXL 소개 글의 언급만 근거")
def c_vwap_trend_za_5m(F):
    return _vwap_trend(F)


# ============================================================ M05·M31 첫 5분봉 방향
def _first5(F):
    o0 = dfirst(F, F.o)
    at = F.tod == 4
    return at, o0, dcum(F, F.h), dcum(F, F.l, "min")


@strat("c_orb5_dir_10r", "첫 5분봉 방향 진입 (손절=첫 봉 끝, 10R)", "시가 범위 돌파",
       "Zarattini·Aziz 'Can Day Trading Really Be Profitable?', Concretum(TQQQ 1분봉판)", 1,
       "5번째 1분봉 종가가 첫 봉 시가보다 높으면 09:35 시가에 매수, 낮으면 매도, 같으면 쉼(돌파를 기다리지 않음). "
       "손절=첫 5분 저가(매수)/고가(매도), 익절=10R, 아니면 장 마감 청산. 하루 1회")
def c_orb5_dir_10r(F):
    at, o0, hi, lo = _first5(F)
    return Plan(build(F, at & (F.c > o0), at & (F.c < o0), stop_arr=(lo, hi), rr=10.0, tag="f5"))


@strat("c_orb5_dir_atr5", "첫 5분봉 방향 진입 (손절=일봉 ATR의 5%)", "시가 범위 돌파",
       "Concretum 'ORB on TQQQ'(ATR 변형), QuantConnect 'Trade Plan', CXO 요약", 1,
       "5번째 1분봉 종가가 첫 봉 시가보다 높으면 09:35 시가에 매수, 낮으면 매도. 손절=진입가에서 전일 기준 14일 일봉 ATR의 5%, "
       "익절 없음, 장 마감 청산. 일봉 ATR이 없는 날은 신호 없음. 출처 통계상 10번 중 1번꼴로만 이기는 구조")
def c_orb5_dir_atr5(F):
    at, o0, _, _ = _first5(F)
    d = 0.05 * F.ctx["datr"] / F.c
    sigs = []
    for i in np.flatnonzero(at & (F.c != o0) & ~np.isnan(d)):
        sigs.append(Sig(i=int(i), side=1 if F.c[i] > o0[i] else -1, stop_pct=float(d[i]), tag="f5atr"))
    return Plan(sigs)


@strat("c_orb5_dir_volgate", "첫 5분봉 방향 + 개장 거래량 조건", "시가 범위 돌파",
       "QuantConnect 포럼 사전등록 검증(표본 밖 실패 보고)", 1,
       "첫 5분봉 방향으로 09:35 진입하되, 09:31~09:34 거래량이 직전 14세션 같은 구간 평균 이상인 날만. 손절=5분 범위 반대편, 15:55 청산, 익절 없음. "
       "해석: '09:31~09:34 봉'을 개장 첫 1분을 뺀 4개 1분봉(09:31~09:35)으로 봄. 해석: 직전 세션이 14개 미만이면 있는 만큼(최소 5개) 평균, 5개 미만이면 신호 없음")
def c_orb5_dir_volgate(F):
    at, o0, hi, lo = _first5(F)
    v14 = dcumsum(F, F.v) - dfirst(F, F.v)
    ref = F.ind("c_v14ref", lambda: prior_tod_mean(F, v14, 14, 5))
    ok = at & (v14 >= ref)
    return Plan(build(F, ok & (F.c > o0), ok & (F.c < o0), stop_arr=(lo, hi), rr=0, tag="f5vol"), flat_tod=384)


# ============================================================ M06 고전 ORB (GitHub 규칙 그대로 / ATR 폭 필터)
def _orb_first_close(F, minutes, last_tod, width_ok=None, rr=2.0, tag="orb"):
    orh, orl = opening_range(F, minutes)
    out = (F.c > orh) | (F.c < orl)
    if width_ok is not None:
        out &= width_ok(orh, orl)
    first = first_per_day(F, out)  # 하루 한 번, 첫 이탈만
    return Plan(build(F, first & (F.c > orh), first & (F.c < orl), stop_arr=(orl, orh), rr=rr, tag=tag), cutoff_tod=last_tod)


@strat("c_orb15_tsb", "15분 ORB (5분봉 종가, 하루 첫 이탈 1회)", "시가 범위 돌파",
       "TradingSignalBot/tradingview-strategies(GitHub) '통상 가르치는 ORB'", 5,
       "개장 후 15분 범위. 5분봉 종가가 처음으로 범위 밖에서 마감하면 그 방향으로 진입(하루 1회, 첫 이탈만). 손절=범위 반대편, 익절=2R. "
       "해석: 출처는 목표를 1R/2R/3R로 병기 → 2R 사용. 해석: '마지막 진입 시각'이 출처에 없어 15:00으로 둠")
def c_orb15_tsb(F):
    return _orb_first_close(F, 15, 329, tag="orb15tsb")


@strat("c_orb30_atrwidth", "30분 ORB + 범위 폭 ATR 필터", "시가 범위 돌파",
       "Substack 'The 30 Minute Edge'(NAS100)", 5,
       "개장 후 30분 범위의 폭이 ATR(14)의 0.3~2.5배인 날만, 5분봉 종가 첫 이탈 방향으로 하루 1회 진입, 15:00 이후 진입 없음. "
       "해석: ATR(14)을 전일 기준 일봉 ATR로 봄(출처 요약에 주기 없음). 해석: 손절=범위 반대편·익절=2R(출처 요약에 청산 규칙 없음, 일반 ORB 관례)")
def c_orb30_atrwidth(F):
    datr = F.ctx["datr"]

    def ok(orh, orl):
        w = orh - orl
        return (w >= 0.3 * datr) & (w <= 2.5 * datr)

    return _orb_first_close(F, 30, 329, width_ok=ok, tag="orb30atr")


# ============================================================ M07 ORB 돌파 뒤 첫 VWAP 눌림
@strat("c_orb30_vwap_pullback", "ORB 돌파 뒤 첫 VWAP 눌림", "시가 범위 돌파",
       "Substack 'What Works in Trading'이 검증한 인스타 릴스 기법", 5,
       "5분봉. 시가 범위가 깨진 뒤 VWAP으로 처음 되돌아올 때 돌파 방향으로 진입(하루 1회), 손절=최근 범위의 1.5배, 익절=2R, 진입 10:00~15:00. "
       "해석: 시가 범위=09:30~10:00, 돌파=5분봉 종가가 범위 밖, 눌림=저가가 VWAP 이하이면서 종가는 VWAP 위(매도는 대칭), 최근 범위=직전 10개 5분봉의 고가-저가")
def c_orb30_vwap_pullback(F):
    orh, orl = opening_range(F, 30)
    vw, _ = VW(F)
    r10 = rmax(F.h, 10) - rmin(F.l, 10)
    sigs = []
    for a, b in day_slices(F):
        side = 0
        for i in range(a, b):
            if np.isnan(orh[i]):
                continue
            if side == 0:
                side = 1 if F.c[i] > orh[i] else (-1 if F.c[i] < orl[i] else 0)
                continue
            hit = (F.l[i] <= vw[i] < F.c[i]) if side == 1 else (F.h[i] >= vw[i] > F.c[i])
            if hit and not np.isnan(r10[i]):
                sigs.append(Sig(i=i, side=side, stop_pct=float(1.5 * r10[i] / F.c[i]), rr=2.0, tag="orbvw"))
                break
    return Plan(sigs, start_tod=30, cutoff_tod=329)


# ============================================================ M08 ORB 되돌림(리테스트) - Prat617 #5
@strat("c_orb30_retest_p617", "30분 ORB 되돌림 재돌파 (EMA20·거래량 확인)", "시가 범위 돌파",
       "Prat617/strategic #5 (GitHub, 승률 주장은 미검증)", 5,
       "5분봉. 09:30~10:00 범위(폭이 ATR14의 0.3배 이상)를 종가로 돌파한 뒤, 저가가 범위 상단에 닿은 봉 이후 종가가 다시 상단 위에서 마감하고 "
       "종가>EMA20, 거래량≥20봉 평균의 1.2배면 매수(매도 대칭). 익절=돌파선+범위 폭, 15:45 청산, 하루 1회. "
       "해석: 손절=진입가-범위 폭의 0.5배(README에 손절 없음, 2:1 광고에 맞춤). 해석: ATR14는 5분봉 ATR")
def c_orb30_retest_p617(F):
    orh, orl = opening_range(F, 30)
    e20, vm, a14 = E(F, 20), VMA(F, 20), A(F)
    sigs = []
    for a, b in day_slices(F):
        st = {1: 0, -1: 0}  # 0 대기, 1 돌파함, 2 되돌림 닿음
        for i in range(a, b):
            if np.isnan(orh[i]) or np.isnan(a14[i]):
                continue
            w = orh[i] - orl[i]
            if w < 0.3 * a14[i]:
                continue
            done = False
            for side, lv in ((1, orh[i]), (-1, orl[i])):
                beyond = side * (F.c[i] - lv) > 0
                touch = (F.l[i] <= lv) if side == 1 else (F.h[i] >= lv)
                if st[side] == 0:
                    if beyond:
                        st[side] = 1
                    continue
                if st[side] == 1 and touch:
                    st[side] = 2
                if st[side] == 2 and beyond and side * (F.c[i] - e20[i]) > 0 and F.v[i] >= 1.2 * vm[i]:
                    sigs.append(Sig(i=i, side=side, stop=float(F.c[i] - side * 0.5 * w), target=float(lv + side * w), tag="orbrt"))
                    done = True
                    break
            if done:
                break
    return Plan(sigs, flat_tod=374)


# ============================================================ M09 VWAP 반등(거부 캔들) - Prat617 #3
@strat("c_vwap_bounce_p617", "VWAP 거부 캔들 반등 (꼬리:몸통≥2)", "VWAP",
       "Prat617/strategic #3 (GitHub, 승률 주장은 미검증)", 5,
       "5분봉. 개장 때 VWAP 위였으면 매수만, 아래였으면 매도만. 종가가 VWAP의 0.20% 이내이고, 추세 반대쪽 꼬리가 몸통의 2배 이상인 거부 캔들이며 "
       "거래량≥20봉 평균의 1.2배면 진입. 손절=1.5ATR(14), 익절=2.5ATR(14), 하루 3회까지, 15:45 청산. "
       "해석: '개장 때 VWAP의 어느 쪽'을 첫 5분봉 종가와 그 봉 VWAP의 비교로 정함. 해석: 하루 3회는 신호 기준")
def c_vwap_bounce_p617(F):
    vw, _ = VW(F)
    a = A(F)
    bd, lw, uw = wicks(F)
    bias = dfirst(F, np.sign(F.c - vw))
    near = (np.abs(F.c / vw - 1) <= 0.002) & (F.v >= 1.2 * VMA(F, 20)) & (bso(F) >= 1)
    L = first_n_per_day(F, near & (bias > 0) & (lw >= 2 * bd), 3)
    Sx = first_n_per_day(F, near & (bias < 0) & (uw >= 2 * bd), 3)
    return Plan(build(F, L, Sx, stop="atr1.5", rr=0, target=(F.c + 2.5 * a, F.c - 2.5 * a), tag="vwb"), flat_tod=374)


# ============================================================ M10 VWAP 밴드 역추세
@strat("c_vwap_2sd_touch_once", "VWAP ±2σ 첫 접촉 역추세 (하루 1회, 종가 청산)", "VWAP",
       "TradingView 'S&P VWAP Band Reversion'", 1,
       "VWAP+2σ에 닿으면 매도, VWAP-2σ에 닿으면 매수. 하루 1회만, 장 마감에 청산, 손절 없음(출처 요약 그대로). "
       "해석: 지정가 대신 '직전 봉의 밴드에 고가/저가가 닿은 봉' 다음 시가에 진입. 해석: 밴드가 의미를 갖도록 개장 20분 뒤부터")
def c_vwap_2sd_touch_once(F):
    vw, sd = VW(F)
    up, dn = shf(vw + 2 * sd), shf(vw - 2 * sd)
    ok = (bso(F) >= 20) & (shf(sd) > 0)
    first = first_per_day(F, ok & ((F.h >= up) | (F.l <= dn)))
    return Plan(build(F, first & (F.l <= dn) & ~(F.h >= up), first & (F.h >= up) & ~(F.l <= dn), stop=NOSTOP, rr=0, tag="vw2once"))


@strat("c_vwap_z18_p617", "VWAP z점수 ±1.8 + 소진 캔들/RSI", "VWAP",
       "Prat617/strategic #4 (GitHub)", 5,
       "5분봉. (종가-VWAP)/σ가 -1.8 아래이고 아랫꼬리가 몸통의 2배 이상이거나 RSI(14)<25면 매수(+1.8 위·윗꼬리·RSI>75는 매도). "
       "ATR(14)이 최근 100봉의 80퍼센타일보다 높으면 진입 금지. 손절=1.5ATR, 하루 3회까지, 15:45 청산. 해석: 목표=VWAP(요약에 목표 미기재). 해석: 개장 15분 뒤부터")
def c_vwap_z18_p617(F):
    vw, sd = VW(F)
    a, r = A(F), R(F, 14)
    bd, lw, uw = wicks(F)
    with np.errstate(divide="ignore", invalid="ignore"):
        z = np.where(sd > 0, (F.c - vw) / sd, 0.0)
    calm = a <= pd.Series(a).rolling(100).quantile(0.8).to_numpy()
    ok = calm & (bso(F) >= 3)
    L = first_n_per_day(F, ok & (z < -1.8) & ((lw >= 2 * bd) | (r < 25)), 3)
    Sx = first_n_per_day(F, ok & (z > 1.8) & ((uw >= 2 * bd) | (r > 75)), 3)
    return Plan(build(F, L, Sx, stop="atr1.5", rr=0, target=(vw, vw), tag="vwz"), flat_tod=374)


# ============================================================ M11 EMA 9/21 계열
@strat("c_ema9_21_200_tsb", "EMA 9/21 교차 + 200EMA (5분봉)", "이동평균",
       "TradingSignalBot/tradingview-strategies(GitHub)", 5,
       "5분봉. 종가가 200EMA 위일 때 9EMA가 21EMA를 상향 교차하면 매수, 200EMA 아래에서 하향 교차하면 매도(교차당 1회). "
       "손절=최근 10봉 저가/고가(단 진입가에서 최소 0.5ATR), 익절=2R. 해석: 출처 목표 1R/2R/3R 중 2R, 5분봉 적용")
def c_ema9_21_200_tsb(F):
    e9, e21, e200 = E(F, 9), E(F, 21), E(F, 200)
    L, Sx = xup(e9, e21) & (F.c > e200), xdn(e9, e21) & (F.c < e200)
    return Plan(build(F, L, Sx, stop_arr=tsb_stop(F, rmin(F.l, 10), rmax(F.h, 10)), rr=2.0, tag="x921"))


@strat("c_ema9_dip_vwap", "VWAP·9>20EMA 추세에서 9EMA 하향 이탈 눌림 매수", "이동평균",
       "TradingView 'Day Trade VWAP + EMA 9/20'", 1,
       "1분봉. 종가>VWAP이고 9EMA>20EMA일 때 종가가 9EMA 아래로 내려오면(눌림) 매수, 반대 조건은 매도. "
       "해석: 손절=최근 5봉 저가/고가-0.1ATR(출처는 '최근 스윙 또는 21EMA 밖 몇 틱'), 익절=2R(출처에 목표 없음), 종가가 20EMA 반대편이면 신호 없음")
def c_ema9_dip_vwap(F):
    vw, _ = VW(F)
    e9, e20 = E(F, 9), E(F, 20)
    L = (F.c > vw) & (e9 > e20) & xdn(F.c, e9) & (F.c > e20) & (bso(F) >= 5)
    Sx = (F.c < vw) & (e9 < e20) & xup(F.c, e9) & (F.c < e20) & (bso(F) >= 5)
    return Plan(build(F, L, Sx, stop="swing5", rr=2.0, buf_atr=0.1, tag="dip9"), cooldown=3)


# ============================================================ M12 MACD + 200EMA (15분봉, 출처 기본)
@strat("c_macd_200ema_15m_tsb", "15분봉 MACD 교차 + 200EMA", "오실레이터",
       "TradingSignalBot/tradingview-strategies(GitHub, 15분봉용)", 15,
       "15분봉. 종가>200EMA이고 MACD(12,26,9)선이 0 아래에서 시그널을 상향 교차하면 매수(반대 대칭). "
       "손절=최근 10봉 저가/고가(최소 0.5ATR), 익절=1.5R. 해석: 출처 목표 1R/1.5R/2R 중 1.5R. 200EMA는 15분봉 200개(약 8세션)라 표본 초반에는 덜 안정적")
def c_macd_200ema_15m_tsb(F):
    m, sg, _ = MACD(F)
    e200 = E(F, 200)
    L = (F.c > e200) & xup(m, sg) & (m < 0) & (sg < 0)
    Sx = (F.c < e200) & xdn(m, sg) & (m > 0) & (sg > 0)
    return Plan(build(F, L, Sx, stop_arr=tsb_stop(F, rmin(F.l, 10), rmax(F.h, 10)), rr=1.5, tag="macd15"))


# ============================================================ M13 RSI 일반 다이버전스
@strat("c_rsi_div_tsb", "RSI 다이버전스 (스윙 저점 2개)", "오실레이터",
       "TradingSignalBot/tradingview-strategies(GitHub)", 5,
       "5분봉. 스윙 저점=앞뒤 3봉보다 낮지 않은 저가(뒤 3봉이 끝난 뒤 사용). 최근 두 스윙 저점이 5~40봉 떨어져 있고, 둘째가 가격은 더 낮은데 RSI(14)는 2 이상 높고, "
       "첫째의 RSI≤35면 둘째가 확정되는 봉 종가에 매수(고점은 대칭, 첫째 RSI≥65). 손절=둘째 스윙 밖 0.1ATR(최소 0.5ATR), 익절=2R. "
       "해석: 5분봉 적용(출처 기본 15분), 두 스윙이 같은 날일 때만, 목표 1R/2R/3R 중 2R")
def c_rsi_div_tsb(F):
    lo, hi = swing_conf(F, 3)
    r, a = R(F, 14), A(F)
    sigs = []
    prev = {1: None, -1: None}
    for i in np.flatnonzero(lo | hi):
        p = i - 3
        for side, flag, px in ((1, lo[i], F.l), (-1, hi[i], F.h)):
            if not flag:
                continue
            q = prev[side]
            prev[side] = p
            if q is None or F.day[q] != F.day[i] or not (5 <= p - q <= 40) or np.isnan(r[q]) or np.isnan(a[i]):
                continue
            if side == 1:
                ok = px[p] < px[q] and r[p] >= r[q] + 2 and r[q] <= 35
            else:
                ok = px[p] > px[q] and r[p] <= r[q] - 2 and r[q] >= 65
            if ok:
                raw = px[p] - side * 0.1 * a[i]
                stop = min(raw, F.c[i] - 0.5 * a[i]) if side == 1 else max(raw, F.c[i] + 0.5 * a[i])
                sigs.append(Sig(i=int(i), side=side, stop=float(stop), rr=2.0, tag="rsidiv"))
    return Plan(sigs)
