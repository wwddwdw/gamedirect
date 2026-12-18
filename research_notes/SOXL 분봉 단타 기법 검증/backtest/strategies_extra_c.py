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


def full_day(F):
    """날짜별 bool: 그날 분봉이 09:30부터 있는가. 중간부터 받은 날은 시가·누적 거래량·일중 범위가 틀리므로 과거 통계에서 뺀다."""

    def calc():
        ok = np.zeros(int(F.day.max()) + 1, bool)
        ok[F.day[F.is_first]] = F.tod[F.is_first] == 0
        return ok

    return F.ind("c_fullday", calc)


def prior_tod_mean(F, arr, look=14, minp=5):
    """같은 시각(개장 후 같은 번째 봉)의 값을 직전 look개 세션에 대해 평균한다(당일 제외).
    09:30부터 자료가 있는 세션만 쓰고, 그런 세션의 값이 minp개보다 적으면 NaN."""
    nb = 390 // F.n
    nd = int(F.day.max()) + 1
    M = np.full((nd, nb), np.nan)
    M[F.day, bso(F)] = np.asarray(arr, float)
    M[~full_day(F)] = np.nan
    out = np.full_like(M, np.nan)
    for d in range(1, nd):
        W = M[max(0, d - look):d]
        cnt = (~np.isnan(W)).sum(axis=0)
        with np.errstate(divide="ignore", invalid="ignore"):
            out[d] = np.where(cnt >= minp, np.nansum(W, axis=0) / cnt, np.nan)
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
        bad = ~full_day(F)  # 중간부터 받은 날은 일봉으로 쓰지 않는다
        out = [g["o"].first().to_numpy(float), g["h"].max().to_numpy(float), g["l"].min().to_numpy(float), g["c"].last().to_numpy(float)]
        for x in out:
            x[bad] = np.nan
        return tuple(out)

    return F.ind("c_daily", calc)


def swing_conf(F, w):
    """(lo, hi): lo[i]가 참이면 i-w번째 봉이 좌우 w봉 기준 스윙 저점이고, 봉 i의 종가에서 확정된다."""

    def calc():
        k = 2 * w + 1
        return shf(F.l, w) == rmin(F.l, k), shf(F.h, w) == rmax(F.h, k)

    return F.ind(("c_sw", w), calc)


def droll(F, arr, n, how):
    """당일 봉만으로 계산한 최근 n봉 최저/최고(개장 직후에는 그때까지 있는 봉만). 전날 봉(밤사이 갭 건너편)을 섞지 않는다."""
    r = pd.Series(np.asarray(arr, float)).groupby(np.asarray(F.day)).rolling(n, min_periods=1)
    return (r.min() if how == "min" else r.max()).reset_index(level=0, drop=True).sort_index().to_numpy()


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
       "해석: 시가 범위=09:30~10:00, 돌파=5분봉 종가가 범위 밖, 눌림=저가가 VWAP 이하이면서 종가는 VWAP 위(매도는 대칭), 최근 범위=최근 10개 5분봉(당일 봉만)의 고가-저가")
def c_orb30_vwap_pullback(F):
    orh, orl = opening_range(F, 30)
    vw, _ = VW(F)
    r10 = droll(F, F.h, 10, "max") - droll(F, F.l, 10, "min")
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
       "손절=최근 10봉 저가/고가(단 진입가에서 최소 0.5ATR), 익절=2R. 해석: 출처 목표 1R/2R/3R 중 2R, 5분봉 적용, 손절용 10봉은 당일 봉만")
def c_ema9_21_200_tsb(F):
    e9, e21, e200 = E(F, 9), E(F, 21), E(F, 200)
    L, Sx = xup(e9, e21) & (F.c > e200), xdn(e9, e21) & (F.c < e200)
    return Plan(build(F, L, Sx, stop_arr=tsb_stop(F, droll(F, F.l, 10, "min"), droll(F, F.h, 10, "max")), rr=2.0, tag="x921"))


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
       "손절=최근 10봉 저가/고가(최소 0.5ATR, 당일 봉만), 익절=1.5R. 해석: 출처 목표 1R/1.5R/2R 중 1.5R. 200EMA는 15분봉 200개(약 8세션)라 표본 초반에는 덜 안정적")
def c_macd_200ema_15m_tsb(F):
    m, sg, _ = MACD(F)
    e200 = E(F, 200)
    L = (F.c > e200) & xup(m, sg) & (m < 0) & (sg < 0)
    Sx = (F.c < e200) & xdn(m, sg) & (m > 0) & (sg > 0)
    return Plan(build(F, L, Sx, stop_arr=tsb_stop(F, droll(F, F.l, 10, "min"), droll(F, F.h, 10, "max")), rr=1.5, tag="macd15"))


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


# ============================================================ M15 스윙 레벨 돌파 뒤 되돌림
@strat("c_break_retest_tsb", "스윙 레벨 돌파 뒤 되돌림(브레이크 앤 리테스트)", "가격 행동",
       "TradingSignalBot/tradingview-strategies(GitHub)", 5,
       "5분봉. 레벨=가장 최근에 확정된 스윙 고점(좌우 5봉, 5번째 뒤 봉이 끝난 뒤 사용). 종가가 레벨을 0.75ATR(14) 이상 넘으면 돌파. "
       "그 뒤 12봉 안에 저가가 레벨+0.1ATR 이하로 내려오고 종가는 레벨 위인 봉이 나오면 그 종가에 매수(먼저 종가가 레벨 아래로 돌아가면 무효, 레벨당 1회). "
       "손절=되돌림 봉 저가-0.1ATR(최소 0.5ATR), 익절=2R. 매도는 스윙 저점으로 대칭. 해석: 5분봉 적용(출처 기본 15분), 당일 스윙만, 목표 1R/2R/3R 중 2R")
def c_break_retest_tsb(F):
    lo, hi = swing_conf(F, 5)
    a = A(F)
    sigs = []
    for s0, s1 in day_slices(F):
        lvl = {1: np.nan, -1: np.nan}
        st = {1: 0, -1: 0}
        brk = {1: -1, -1: -1}
        for i in range(s0, s1):
            if np.isnan(a[i]):
                continue
            for side in (1, -1):
                conf = hi[i] if side == 1 else lo[i]
                if conf and i - 5 >= s0 and st[side] == 0:
                    lvl[side] = F.h[i - 5] if side == 1 else F.l[i - 5]
                    continue
                lv = lvl[side]
                if np.isnan(lv):
                    continue
                d = side * (F.c[i] - lv)
                if st[side] == 0:
                    if d >= 0.75 * a[i]:
                        st[side], brk[side] = 1, i
                    continue
                if i - brk[side] > 12 or d < 0:
                    st[side], lvl[side] = 0, np.nan
                    continue
                touch = (F.l[i] <= lv + 0.1 * a[i]) if side == 1 else (F.h[i] >= lv - 0.1 * a[i])
                if touch and d > 0:
                    raw = (F.l[i] if side == 1 else F.h[i]) - side * 0.1 * a[i]
                    stop = min(raw, F.c[i] - 0.5 * a[i]) if side == 1 else max(raw, F.c[i] + 0.5 * a[i])
                    sigs.append(Sig(i=i, side=side, stop=float(stop), rr=2.0, tag="brt"))
                    st[side], lvl[side] = 0, np.nan
    return Plan(sigs)


# ============================================================ M16 프리장 범위 돌파
@strat("c_pm_break_5m_close", "프리장 범위 5분봉 종가 돌파 (반대 종가에 청산)", "기준 가격",
       "TradingView 아이디어 'Trading around PreMarket Levels'", 5,
       "5분봉 종가가 처음으로 프리장 고가 위에서 마감하면 매수(프리장 저가 아래는 매도). 손절 대신 5분봉 종가가 다시 그 레벨 반대편에서 마감하면 청산. "
       "해석: 목표=전일 고가/저가(진입 시 이미 지났으면 목표 없이 장 마감까지), 프리장 고저=04:00~09:29")
def c_pm_break_5m_close(F):
    pmh, pml, pdh, pdl = F.ctx["pmh"], F.ctx["pml"], F.ctx["pdh"], F.ctx["pdl"]
    L, Sx = first_per_day(F, F.c > pmh), first_per_day(F, F.c < pml)
    tg = (np.where(pdh > F.c, pdh, np.nan), np.where(pdl < F.c, pdl, np.nan))
    return Plan(build(F, L, Sx, stop=NOSTOP, rr=0, target=tg, tag="pm5"), exit_long=F.c < pmh, exit_short=F.c > pml)


@strat("c_pm_break_retest", "프리장 레벨 돌파 뒤 되돌림 진입", "기준 가격",
       "TradingView 'Tristan's Box', 프리장 저가 break-and-retest 아이디어", 5,
       "5분봉 종가가 프리장 고가를 넘은 뒤, 저가가 그 레벨 이하로 내려왔다가 종가는 레벨 위에서 마감하는 첫 봉에 매수(프리장 저가 쪽은 대칭 매도). "
       "손절=되돌림 봉 저가/고가 밖 1센트. 해석: 목표=그 시점의 당일 고가/저가(출처의 '가장 최근 장중 저점에서 일부 청산'을 전량 청산으로)")
def c_pm_break_retest(F):
    pmh, pml = F.ctx["pmh"], F.ctx["pml"]
    bu = shb(dcum(F, (F.c > pmh).astype(float)) > 0) & ~F.is_first
    bd_ = shb(dcum(F, (F.c < pml).astype(float)) > 0) & ~F.is_first
    L = first_per_day(F, bu & (F.l <= pmh) & (F.c > pmh))
    Sx = first_per_day(F, bd_ & (F.h >= pml) & (F.c < pml))
    return Plan(build(F, L, Sx, stop_arr=(F.l - 0.01, F.h + 0.01), rr=0, target=(HOD(F), LOD(F)), tag="pmrt"))


# ============================================================ M17 전일 고저 스윕 뒤 복귀
@strat("c_pd_sweep_tsb_15m", "전일 고가/저가 스윕 뒤 복귀 (15분봉, 4봉 안)", "기준 가격",
       "TradingSignalBot/tradingview-strategies(GitHub) 'liquidity sweep'", 15,
       "15분봉. 12:00 전에 전일 고가 위에서 거래된 봉이 나오면 매도 준비, 그 봉을 포함해 4봉 안에 종가가 다시 전일 고가 아래로 마감하면 그 종가에 매도"
       "(아니면 그 레벨은 그날 끝, 레벨당 하루 1회). 전일 저가는 대칭 매수. 손절=스윕의 가장 먼 가격+0.1ATR(14), 익절=2R. "
       "해석: 출처 시간대 03:00~12:00 중 정규장만 사용, 프리장에서 이미 레벨을 넘은 날은 그 레벨 제외, 목표 1R/2R/3R 중 2R")
def c_pd_sweep_tsb_15m(F):
    pdh, pdl, pmh, pml = F.ctx["pdh"], F.ctx["pdl"], F.ctx["pmh"], F.ctx["pml"]
    a = A(F)
    sigs = []
    for s0, s1 in day_slices(F):
        for side, lv, used in ((-1, pdh[s0], pmh[s0] >= pdh[s0]), (1, pdl[s0], pml[s0] <= pdl[s0])):
            if np.isnan(lv) or used:
                continue
            for k in range(s0, s1):
                if F.tod[k] >= 150:
                    break
                if not (F.h[k] > lv if side == -1 else F.l[k] < lv):
                    continue
                for j in range(k, min(k + 4, s1)):
                    back = F.c[j] < lv if side == -1 else F.c[j] > lv
                    if back and not np.isnan(a[j]):
                        ext = F.h[k:j + 1].max() if side == -1 else F.l[k:j + 1].min()
                        sigs.append(Sig(i=j, side=side, stop=float(ext - side * 0.1 * a[j]), rr=2.0, tag="pdsw"))
                        break
                break
    return Plan(sigs)


@strat("c_pd_sweep_p617", "전일 고가/저가 이탈 뒤 복귀 → VWAP 목표", "기준 가격",
       "Prat617/strategic #6 (GitHub, 승률 주장은 미검증)", 5,
       "5분봉, 09:30~12:30만. 전일 저가 아래로 찔렀다가 종가가 다시 전일 저가 위에서 마감하고 거래량≥20봉 평균의 1.2배면 매수(전일 고가는 대칭 매도). "
       "손절=최근 3봉 저가/고가, 목표=신호 시점의 세션 VWAP, 하루 2회까지, 15:45 청산. 해석: '찔렀다'=최근 3봉 안에 레벨 이탈, VWAP이 진입 방향 쪽에 없으면 신호 없음")
def c_pd_sweep_p617(F):
    pdh, pdl = F.ctx["pdh"], F.ctx["pdl"]
    vw, _ = VW(F)
    ok = (F.tod + F.n <= 180) & (F.v >= 1.2 * VMA(F, 20))
    L = ok & (rmin(F.l, 3) < pdl) & (F.c > pdl) & ((shf(F.c) <= pdl) | (F.l < pdl)) & (vw > F.c)
    Sx = ok & (rmax(F.h, 3) > pdh) & (F.c < pdh) & ((shf(F.c) >= pdh) | (F.h > pdh)) & (vw < F.c)
    keep = first_n_per_day(F, L | Sx, 2)
    return Plan(build(F, L & keep, Sx & keep, stop="swing3", rr=0, target=(vw, vw), tag="pdsw2"), flat_tod=374)


# ============================================================ M18 Red-to-green (거래량 확인판)
@strat("c_r2g_vol_pdh", "전일 종가 재돌파 + 거래량 (목표=전일 고가)", "기준 가격",
       "The Right Trader 'red to green move', TradingView R2G/G2R Tracker", 1,
       "전일 정규장 종가 아래에 있던 가격이 1분봉 종가로 처음 그 위에 올라서고, 그 봉 거래량이 직전 1분봉 이상이면 매수. 손절=그 봉 저가, 목표=전일 고가. "
       "반대(green-to-red)는 매도: 손절=신호 봉 고가, 목표=전일 저가(2R 이상 떨어져 있을 때만 진입). 방향별 하루 1회")
def c_r2g_vol_pdh(F):
    pdc, pdh, pdl = F.ctx["pdc"], F.ctx["pdh"], F.ctx["pdl"]
    pc = shf(F.c)
    pc[F.is_first] = F.o[F.is_first]
    vok = (F.v >= shf(F.v)) & (bso(F) >= 1)
    L = first_per_day(F, (pc <= pdc) & (F.c > pdc) & vok)
    Sx = first_per_day(F, (pc >= pdc) & (F.c < pdc) & vok & ((F.c - pdl) >= 2 * (F.h - F.c)))
    tg = (np.where(pdh > F.c, pdh, np.nan), pdl)
    return Plan(build(F, L, Sx, stop="bar", rr=0, target=tg, tag="r2gv"))


# ============================================================ M19 4봉 플레이
@strat("c_four_bar_play", "4봉 플레이 (점화봉 + 쉬는 봉 2개)", "가격 행동",
       "TradingSim·TradingView '3/4 Bar Plays' (Oliver Velez·Jared Wesley 계열, 제3자 설명)", 1,
       "넓은 점화봉 뒤 좁은 봉 2개가 점화봉 상단에서 쉬고, 다음 봉이 쉬는 봉 고가를 넘으면 매수(반대 대칭). 손절=쉬는 봉 저가, 익절=2R. "
       "해석: 점화봉=범위가 직전 10봉 평균의 2배 이상·몸통이 범위의 70% 이상·거래량이 10봉 평균의 1.5배 이상, 쉬는 봉=범위가 점화봉의 50% 이하·저가가 점화봉 중간 이상·"
       "고가가 점화봉 고가에서 점화봉 범위의 25% 이내. 해석: 역지정가 대신 종가가 쉬는 봉 고가를 넘으면 다음 시가 진입")
def c_four_bar_play(F):
    rg, bd = rng(F), body(F)
    big = (rg >= 2 * shf(rmean(rg, 10))) & (F.v >= 1.5 * shf(rmean(F.v, 10)))
    ih, il, ir = shf(F.h, 3), shf(F.l, 3), shf(rg, 3)
    mid = (ih + il) / 2

    def rest(k, up):
        base = shf(rg, k) <= 0.5 * ir
        if up:
            return base & (shf(F.l, k) >= mid) & (np.abs(shf(F.h, k) - ih) <= 0.25 * ir)
        return base & (shf(F.h, k) <= mid) & (np.abs(shf(F.l, k) - il) <= 0.25 * ir)

    rh, rl = np.fmax(shf(F.h), shf(F.h, 2)), np.fmin(shf(F.l), shf(F.l, 2))
    ok = bso(F) >= 3
    L = ok & shb(big & (bd >= 0.7 * rg), 3) & rest(2, True) & rest(1, True) & (F.c > rh)
    Sx = ok & shb(big & (-bd >= 0.7 * rg), 3) & rest(2, False) & rest(1, False) & (F.c < rl)
    return Plan(build(F, L, Sx, stop_arr=(rl, rh), rr=2.0, tag="4bp"))


# ============================================================ M20 TheStrat 조합
def block_open(F, minutes):
    key = F.day.astype(np.int64) * 1000 + F.tod // minutes
    return pd.Series(F.o).groupby(key).transform("first").to_numpy()


def _thestrat(F, combo, ftfc=False):
    ph, pl = shf(F.h), shf(F.l)
    up, dn = F.h > ph, F.l < pl
    t1, t2u, t2d, t3 = ~up & ~dn, up & ~dn, dn & ~up, up & dn
    if combo == "22rev":
        L, Sx, need = shb(t2d) & t2u, shb(t2u) & t2d, 2
    else:
        first = {"212rev": (t2d, t2u), "212cont": (t2u, t2d), "312": (t3, t3)}[combo]
        L, Sx, need = shb(first[0], 2) & shb(t1) & t2u, shb(first[1], 2) & shb(t1) & t2d, 3
    h2, l2 = shf(F.h, 2), shf(F.l, 2)
    L = L & (bso(F) >= need) & (F.c > ph) & (h2 > F.c)
    Sx = Sx & (bso(F) >= need) & (F.c < pl) & (l2 < F.c)
    if ftfc:
        do, o15, o60 = F.ctx["dopen"], block_open(F, 15), block_open(F, 60)
        L &= (F.c > do) & (F.c > o15) & (F.c > o60)
        Sx &= (F.c < do) & (F.c < o15) & (F.c < o60)
    return Plan(build(F, L, Sx, stop_arr=(pl, ph), rr=0, target=(h2, l2), tag=combo))


_STRAT_TXT = ("봉 분류: 직전 봉 대비 1=인사이드, 2u/2d=한쪽만 돌파, 3=양쪽 돌파. 진입=현재 봉 종가가 직전 봉(트리거 봉) 고가 위(매도는 저가 아래), "
              "목표=두 봉 전 봉의 고가/저가(이미 지났으면 신호 없음), 손절=트리거 봉의 반대편 끝(LuxAlgo 방식). "
              "해석: 5분봉, 패턴 봉은 모두 당일, '트리거 돌파'를 종가 확인으로 옮김")


@strat("c_strat_212_rev", "TheStrat 2-1-2 반전", "가격 행동", "Rob Smith 'TheStrat' (thestrat-suite GitHub, LuxAlgo)", 5,
       "2d-1-2u: 저가만 낮춘 봉(2d) → 인사이드 봉 → 인사이드 봉 고가를 넘는 봉(2u)에서 매수, 2u-1-2d는 매도. " + _STRAT_TXT)
def c_strat_212_rev(F):
    return _thestrat(F, "212rev")


@strat("c_strat_212_cont", "TheStrat 2-1-2 지속", "가격 행동", "Rob Smith 'TheStrat' (thestrat-suite GitHub)", 5,
       "2u-1-2u: 고가만 높인 봉 → 인사이드 봉 → 인사이드 봉 고가를 넘는 봉에서 매수, 2d-1-2d는 매도. " + _STRAT_TXT)
def c_strat_212_cont(F):
    return _thestrat(F, "212cont")


@strat("c_strat_312", "TheStrat 3-1-2", "가격 행동", "Rob Smith 'TheStrat' (thestrat-suite GitHub)", 5,
       "아웃사이드 봉(3) → 인사이드 봉(1) → 인사이드 봉을 위로 넘으면 매수, 아래로 넘으면 매도. " + _STRAT_TXT)
def c_strat_312(F):
    return _thestrat(F, "312")


@strat("c_strat_22_rev", "TheStrat 2-2 반전", "가격 행동", "Rob Smith 'TheStrat' (thestrat-suite GitHub)", 5,
       "2d-2u: 저가만 낮춘 봉 다음 봉이 그 봉의 고가를 넘으면 매수, 2u-2d는 매도. " + _STRAT_TXT)
def c_strat_22_rev(F):
    return _thestrat(F, "22rev")


@strat("c_strat_212_rev_ftfc", "TheStrat 2-1-2 반전 + 시간대 연속성", "가격 행동", "Rob Smith 'TheStrat' (전체 시간대 연속성 필터)", 5,
       "c_strat_212_rev와 같되, 종가가 당일 시가·현재 60분 구간 시가·현재 15분 구간 시가보다 모두 위일 때만 매수(모두 아래일 때만 매도). "
       "해석: '감시하는 모든 시간대'를 일·60분·15분으로 둠(구간은 09:30부터 셈). " + _STRAT_TXT)
def c_strat_212_rev_ftfc(F):
    return _thestrat(F, "212rev", ftfc=True)


# ============================================================ M21 Silver Bullet v2 (범위 스윕 + 변위 봉 + FVG)
@strat("c_silver_bullet_sweep", "Silver Bullet: 10~11시 범위 스윕 + 변위 봉 + FVG", "기준 가격",
       "hindsight-finance/Silver-Bullet-AM-Session(GitHub, 유튜브 설명을 옮긴 재현)", 1,
       "10:00~11:00에 기준 범위의 한쪽을 1분봉이 넘은(스윕) 뒤, 범위 안으로 되돌아오는 변위 봉(몸통>1.5×ATR(20), 몸통이 봉 범위의 70% 이상)과 "
       "FVG(3봉 갭≥0.3ATR)가 생기면 스윕 반대 방향으로 진입. 손절=스윕 끝, 목표=범위 반대편, 보상:위험 2.5 미만이면 버림, 하루 1회, 11:00까지 없으면 쉼. "
       "해석: 출처의 '09:00 1시간 봉 고저'는 프리장 분봉이 없어 09:30~10:00 고저로 대체. 해석: 진입=FVG가 생긴 뒤 가격이 갭 가까운 쪽 끝에 닿는 봉의 종가. "
       "3R에서 본전 손절 이동은 엔진에 없어 반영 안 함")
def c_silver_bullet_sweep(F):
    return _silver_bullet(F)


def _silver_bullet(F, k_body=1.5, body_frac=0.7, k_gap=0.3, min_rr=2.5):
    rh, rl = opening_range(F, 30)
    a20 = shf(sma_tr(F, 20))
    bd, rg = body(F), rng(F)
    sigs = []
    for s0, s1 in day_slices(F):
        w = [i for i in range(s0, s1) if 30 <= F.tod[i] < 90]
        if len(w) < 5 or np.isnan(rh[w[0]]):
            continue
        cand = []
        for side, edge, far in ((-1, rh[w[0]], rl[w[0]]), (1, rl[w[0]], rh[w[0]])):
            ext, sw, zone = np.nan, -1, None
            for i in w:
                px = F.h[i] if side == -1 else F.l[i]
                if side * (edge - px) > 0:  # 범위 밖으로 나감
                    if sw < 0:
                        sw = i
                    ext = px if np.isnan(ext) else (max(ext, px) if side == -1 else min(ext, px))
                if sw < 0 or np.isnan(a20[i]):
                    continue
                if zone is not None:
                    near, top = zone
                    if side * (F.c[i] - top) > 0:  # 갭을 종가로 뚫고 지나감 -> 무효
                        zone = None
                    elif side * ((F.h[i] if side == -1 else F.l[i]) - near) <= 0:
                        stop = ext - side * 0.01
                        risk, rew = side * (F.c[i] - stop), side * (far - F.c[i])
                        if risk > 0 and rew >= min_rr * risk:
                            cand.append(Sig(i=i, side=side, stop=float(stop), target=float(far), tag="sb2"))
                            break
                        zone = None
                    continue
                d = i - 1
                if d - 1 < w[0] or sw > d:
                    continue
                disp = side * bd[d] > k_body * a20[d] and side * bd[d] >= body_frac * rg[d] and side * (F.c[d] - edge) > 0
                gap = (F.l[d - 1] - F.h[i]) if side == -1 else (F.l[i] - F.h[d - 1])
                if disp and gap >= k_gap * a20[d]:
                    zone = (F.h[i], F.l[d - 1]) if side == -1 else (F.l[i], F.h[d - 1])
        if cand:
            sigs.append(min(cand, key=lambda s: s.i))
    return Plan(sigs)


# ============================================================ M22 마이크로 풀백
@strat("c_micro_pullback_hod", "신고가 뒤 마이크로 풀백 (1~3봉 눌림 후 첫 고가 돌파)", "가격 행동",
       "Warrior Trading 계열(TradingView 'Micro Pullback Entry System' 등 제3자 설명)", 1,
       "급등 뒤 1~3개의 눌림 봉 다음, 직전 봉 고가를 넘는 첫 양봉에서 매수. 손절=눌림 저가. "
       "해석: 급등=당일 신고가를 만든 1분봉, 눌림=종가가 연속으로 낮아지되 저가가 VWAP 위인 봉 1~3개, 진입=종가가 직전 봉 고가+1센트 이상인 양봉, "
       "손절=눌림 저가-1센트, 익절=2R. 매도는 신저가 기준 대칭(SOXS 매수에 해당). 원 기법의 소형주 조건(유통주식·뉴스·갭)은 ETF라 적용하지 않음")
def c_micro_pullback_hod(F):
    vw, _ = VW(F)
    newh, newl = F.h >= HOD(F), F.l <= LOD(F)
    dnc, upc = F.c < shf(F.c), F.c > shf(F.c)
    abv, blw = F.l > vw, F.h < vw
    n = len(F)
    L, Sx = np.zeros(n, bool), np.zeros(n, bool)
    sl, ss = np.full(n, np.nan), np.full(n, np.nan)
    for k in (3, 2, 1):
        okl, oks = shb(newh, k + 1), shb(newl, k + 1)
        for m in range(1, k + 1):
            okl &= shb(dnc & abv, m)
            oks &= shb(upc & blw, m)
        okl &= (F.c >= shf(F.h) + 0.01) & (F.c > F.o) & (bso(F) >= k + 1)
        oks &= (F.c <= shf(F.l) - 0.01) & (F.c < F.o) & (bso(F) >= k + 1)
        L |= okl
        Sx |= oks
        sl = np.where(okl, rmin(shf(F.l), k) - 0.01, sl)
        ss = np.where(oks, rmax(shf(F.h), k) + 0.01, ss)
    return Plan(build(F, L, Sx, stop_arr=(sl, ss), rr=2.0, tag="mpb"))


# ============================================================ M23 Aziz 플레이북
@strat("c_aziz_920_2m", "2분봉 9/20 EMA 트레이드 (20EMA 눌림 → 9EMA)", "이동평균",
       "Andrew Aziz·Bear Bull Traders 'Strategy 9/20 Trade' 자료(검색 요약)", 2,
       "2분봉. 개장 뒤 강하게 움직인 종목이 20EMA 근처로 눌리면 진입, 20EMA를 뚜렷이 이탈하면 손절, 첫 목표=9EMA. "
       "해석: 매수 조건=9EMA>20EMA·종가>당일 시가에서 저가가 20EMA에 처음 닿고 종가가 20EMA 이상, 목표=신호 시점 9EMA에서 전량 청산, "
       "'뚜렷한 이탈'=2분봉 종가가 20EMA보다 0.25ATR 넘게 아래. 매도 대칭. 종목 선별(stocks in play)은 ETF라 적용하지 않음")
def c_aziz_920_2m(F):
    e9, e20, a, do = E(F, 9), E(F, 20), A(F), F.ctx["dopen"]
    L = (e9 > e20) & (F.c > do) & (F.l <= e20) & (F.c >= e20) & (shf(F.l) > shf(e20)) & (e9 > F.c) & (bso(F) >= 5)
    Sx = (e9 < e20) & (F.c < do) & (F.h >= e20) & (F.c <= e20) & (shf(F.h) < shf(e20)) & (e9 < F.c) & (bso(F) >= 5)
    return Plan(build(F, L, Sx, stop=NOSTOP, rr=0, target=(e9, e9), tag="a920"),
                exit_long=F.c < e20 - 0.25 * a, exit_short=F.c > e20 + 0.25 * a)


@strat("c_abcd_flag_1m", "ABCD·불 플래그 (신고가 상승 → VWAP 위 깃발 → 깃발 고점 돌파)", "가격 행동",
       "Andrew Aziz 'ABCD'(제3자 요약 forex.in.rs)", 1,
       "A=거래량 실린 강한 상승, B/C=VWAP 위에서 거래량이 줄어드는 좁은 깃발, D=깃발 고점 돌파 시 매수. "
       "해석: A=종가가 연속 상승하며 당일 신고가를 만든 1분봉 구간(높이≥1.5×ATR14), 깃발=3~10봉이 VWAP과 A구간 50% 되돌림 위에 머물고 각 봉 거래량이 A구간 평균보다 적음, "
       "D=종가가 깃발 고점(=A 고점 포함) 위, 손절=깃발 저가, 목표=깃발 저가+A 높이. 매도 대칭")
def c_abcd_flag_1m(F):
    return _abcd(F)


def _abcd(F, k_leg=1.5, vol=True):
    vw, _ = VW(F)
    a, hod, lod = A(F), HOD(F), LOD(F)
    sigs = []
    for side in (1, -1):
        hi, lo = (F.h, F.l) if side == 1 else (-F.l, -F.h)  # 매도는 부호를 뒤집어 같은 논리로 본다
        v_, c_ = side * vw, side * F.c
        for s0, s1 in day_slices(F):
            leg = None
            for i in range(s0 + 1, s1):
                if leg is not None:
                    piv, height, half, lv, fl, n = leg
                    if c_[i] > piv:
                        if n >= 3:
                            sigs.append(Sig(i=i, side=side, stop=float(side * fl), target=float(side * (fl + height)), tag="abcd"))
                        leg = None
                        if n >= 3:
                            continue
                    elif lo[i] > max(v_[i], half) and (F.v[i] < lv or not vol) and n < 10:
                        leg = (max(piv, hi[i]), height, half, lv, min(fl, lo[i]), n + 1)
                        continue
                    else:
                        leg = None
                newext = (F.h[i] >= hod[i]) if side == 1 else (F.l[i] <= lod[i])
                if newext and c_[i] > c_[i - 1] and not np.isnan(a[i]):
                    s = i
                    while s - 1 > s0 and c_[s - 1] > c_[s - 2]:
                        s -= 1
                    base = lo[s:i + 1].min()
                    height = hi[i] - base
                    if height >= k_leg * a[i]:
                        leg = (hi[i], height, hi[i] - 0.5 * height, F.v[s:i + 1].mean(), np.inf, 0)
    sigs.sort(key=lambda s: s.i)
    return Plan(sigs)


# ============================================================ M24 SMB 스캘프
@strat("c_fashionably_late_strict", "Fashionably Late (기울기·시간 조건 포함)", "VWAP",
       "SMB Capital 'Fashionably Late Scalp' 치트시트", 1,
       "우상향하는 9EMA가 평평하거나 우하향하는 VWAP을 상향 교차하는 즉시 매수(매도는 반대), 10:00~13:30만. "
       "해석(목록 작성자 기억, 미검증): 측정 이동=교차가-당일 저가, 목표=교차가+측정 이동, 손절=교차가-측정 이동의 1/3. "
       "해석: 우상향=9EMA가 3봉 전보다 높음, 평평·우하향=VWAP이 5봉 전보다 높지 않음. '교차 뒤 9EMA가 15분 넘게 평평하면 건너뜀'은 반영 안 함")
def c_fashionably_late_strict(F):
    vw, _ = VW(F)
    e9 = E(F, 9)
    dL, dS = F.c - LOD(F), HOD(F) - F.c
    L = xup(e9, vw) & (e9 > shf(e9, 3)) & (vw <= shf(vw, 5)) & (dL > 0) & (bso(F) >= 10)
    Sx = xdn(e9, vw) & (e9 < shf(e9, 3)) & (vw >= shf(vw, 5)) & (dS > 0) & (bso(F) >= 10)
    return Plan(build(F, L, Sx, stop_arr=(F.c - dL / 3, F.c + dS / 3), rr=0, target=(F.c + dL, F.c - dS), tag="fls"),
                start_tod=30, cutoff_tod=240)


@strat("c_smb_open_drive_rvol", "오프닝 드라이브: 상대거래량 2배 + 당일 고가 돌파", "거래량",
       "SMB 계열 스캘프 시트(Scribd 업로드본), RVOL 정의는 GitHub RVOL 대시보드", 1,
       "상대거래량(RVOL)>2인 날, 거래량이 실린 당일 고가 돌파에 매수, 손절=직전 높아진 저점 아래. "
       "해석: RVOL=당일 그 시각까지 누적 거래량÷직전 세션들(최대 14, 최소 5)의 같은 시각 누적 평균, '거래량 실린'=봉 거래량≥20봉 평균의 1.5배, "
       "개장 5~60분, 손절=최근 5봉 저가, 익절=2R(출처에 목표 없음). 매도는 당일 저가 이탈로 대칭")
def c_smb_open_drive_rvol(F):
    cv = dcumsum(F, F.v)
    ref = F.ind("c_cvref", lambda: prior_tod_mean(F, cv, 14, 5))
    with np.errstate(divide="ignore", invalid="ignore"):
        hot = (cv / ref > 2.0) & (F.v >= 1.5 * VMA(F, 20)) & (F.tod >= 5) & (F.tod < 60)
    L = hot & (F.c > shf(HOD(F)))
    Sx = hot & (F.c < shf(LOD(F)))
    return Plan(build(F, L, Sx, stop="swing5", rr=2.0, tag="odrv"), cooldown=5)


# ============================================================ M25 노이즈 영역 장중 모멘텀
def _noise_area(F, final):
    ub, lb = noise_bands(F, 14, 5)
    vw, _ = VW(F)
    mark = ((F.tod + 1) % 30 == 0) & (F.tod >= 29) & (F.tod <= 359) & ~np.isnan(ub) & ~np.isnan(lb)
    if not final:
        return Plan(build(F, mark & (F.c > ub), mark & (F.c < lb), stop=NOSTOP, rr=0, tag="noise"), reverse=True)
    hi, lo = np.fmax(ub, vw), np.fmin(lb, vw)
    return Plan(build(F, mark & (F.c > hi), mark & (F.c < lo), stop=NOSTOP, rr=0, tag="noisevw"),
                exit_long=mark & (F.c < hi), exit_short=mark & (F.c > lo), reverse=True)


_NOISE_TXT = ("sigma=직전 14세션의 '그 시각 종가÷그날 시가-1'의 절댓값 평균, 상단=max(당일 시가, 전일 종가)×(1+sigma), 하단=min(당일 시가, 전일 종가)×(1-sigma). "
              "10:00부터 15:30까지 30분마다만 판단, 16:00 강제 청산, 손절 없음. "
              "해석: 표본 초반처럼 직전 세션이 14개 미만이면 있는 만큼(최소 5개)으로 평균, 5개 미만인 날은 신호 없음. 출처의 변동성 목표 비중 조절은 반영 안 함")


@strat("c_noise_area_base", "노이즈 영역 돌파 모멘텀 (기본: 반대 밴드에서 반전)", "노이즈 밴드",
       "Zarattini·Aziz·Barbon 'Beat the Market'(SPY), giovannibrusco 재현(GitHub)", 1,
       "판단 시각에 가격이 상단 위면 매수, 하단 아래면 매도, 보유 중 반대 밴드를 넘으면 반전. " + _NOISE_TXT)
def c_noise_area_base(F):
    return _noise_area(F, False)


@strat("c_noise_area_vwap", "노이즈 영역 돌파 모멘텀 (최종: VWAP 추적 청산)", "노이즈 밴드",
       "Zarattini·Aziz·Barbon 'Beat the Market'(SPY), giovannibrusco 재현(GitHub)", 1,
       "판단 시각에 가격이 상단 위면 매수, 하단 아래면 매도. 매수는 가격이 max(VWAP, 상단) 아래로 내려오면 청산(매도는 min(VWAP, 하단) 위). "
       "진입도 그 청산선 바깥일 때만 함(같은 봉에서 청산·재진입이 겹치지 않게). " + _NOISE_TXT)
def c_noise_area_vwap(F):
    return _noise_area(F, True)


# ============================================================ M26 NAS100 '깨지지 않는 전략'
@strat("c_nas_noise_breakout", "노이즈 밴드 + 8봉 돌파 + 효율비 + ATR 추적 손절", "노이즈 밴드",
       "Algovibes 유튜브 'the strategy I couldn't break'(NAS100), Darthh/NasdaqBacktests 재현(GitHub)", 5,
       "5분봉 완성 봉. 매수=종가>EMA16, EMA16이 3봉 전보다 높음, 종가>직전 8봉 최고가, 효율비 ER20>0.40, 종가>노이즈 상단(14세션, M25와 같은 방식) 모두 충족(매도 대칭). "
       "신호 봉 종료 시각 09:40~15:00. 초기 손절=2×ATR14(단순평균), 추적 손절=진입 후 최고가-3.5×ATR14(5분봉 종가마다 갱신, 조이기만 함), 15:55 청산, 익절 없음. "
       "한 번 진입하면 5분봉 종가가 밴드 안으로 돌아오거나 날이 바뀌어야 다시 진입. 해석: 직전 세션 14개 미만이면 최소 5개로 평균")
def c_nas_noise_breakout(F):
    ub, lb = noise_bands(F, 14, 5)
    e16, a = E(F, 16), sma_tr(F, 14)
    with np.errstate(divide="ignore", invalid="ignore"):
        er = np.abs(F.c - shf(F.c, 20)) / pd.Series(np.abs(F.c - shf(F.c))).rolling(20).sum().to_numpy()
    okt = (F.tod >= 5) & (F.tod <= 320) & (er > 0.40) & ~np.isnan(a)
    cl = okt & (F.c > e16) & (e16 > shf(e16, 3)) & (F.c > shf(rmax(F.h, 8))) & (F.c > ub)
    cs = okt & (F.c < e16) & (e16 < shf(e16, 3)) & (F.c < shf(rmin(F.l, 8))) & (F.c < lb)
    n = len(F)
    trl, trs = np.zeros(n), np.full(n, 1e12)
    sigs = []
    for s0, s1 in day_slices(F):
        pos, pend, armed, stop, best, a0 = 0, 0, True, np.nan, np.nan, np.nan
        for i in range(s0, s1):
            if pend:
                pos, pend = pend, 0
                best = F.o[i]
                stop = best - pos * 2 * a0
            if pos:
                if (F.l[i] <= stop if pos == 1 else F.h[i] >= stop) or F.tod[i] >= 380:
                    pos = 0
                else:
                    best = max(best, F.h[i]) if pos == 1 else min(best, F.l[i])
                    stop = max(stop, best - 3.5 * a[i]) if pos == 1 else min(stop, best + 3.5 * a[i])
                    (trl if pos == 1 else trs)[i] = stop
            if pos == 0:
                if lb[i] <= F.c[i] <= ub[i]:
                    armed = True
                side = 1 if cl[i] else (-1 if cs[i] else 0)
                if armed and side and i + 1 < s1:
                    sigs.append(Sig(i=i, side=side, stop_pct=float(2 * a[i] / F.c[i]), tag="nasn"))
                    pend, armed, a0 = side, False, a[i]
    return Plan(sigs, trail_long=trl, trail_short=trs, flat_tod=384)


# ============================================================ M28 freqtrade 커뮤니티 스캘프 (매수 전용)
_FT_SRC = "freqtrade/freqtrade-strategies(GitHub, 암호화폐용)"
_FT_TXT = " 매수 전용(출처 그대로). 조건이 참인 동안 포지션이 없으면 진입하는 freqtrade 방식"


@strat("c_ft_scalp_1m", "freqtrade Scalp: 저가 EMA5 아래 + ADX>30 + 빠른 스토캐스틱 교차", "오실레이터", _FT_SRC + " 'Scalp'", 1,
       "1분봉. 시가<저가의 EMA5, ADX(14)>30, 빠른 스토캐스틱(5,3) %K·%D 모두 30 미만에서 %K가 %D를 상향 교차하면 매수. "
       "청산=시가≥고가의 EMA5 또는 %K/%D가 70 상향 돌파, 익절 1%, 손절 4%." + _FT_TXT)
def c_ft_scalp_1m(F):
    el = F.ind("c_emal5", lambda: N(ema(F.L, 5)))
    eh = F.ind("c_emah5", lambda: N(ema(F.H, 5)))
    k, d = STO(F, 5, 1, 3)
    ex = (F.o >= eh) | xup(k, 70) | xup(d, 70)
    L = (F.o < el) & (ADX(F)[0] > 30) & (k < 30) & (d < 30) & xup(k, d) & ~ex
    return Plan(build(F, L, None, stop="pct4", rr=0, target_pct=1.0, tag="ftscalp"), exit_long=ex)


@strat("c_ft_cluc_5m", "freqtrade ClucMay72018: 볼밴 하단보다 1.5% 아래 급락 매수", "오실레이터", _FT_SRC + " 'ClucMay72018'", 5,
       "5분봉. 종가<EMA50, 종가<볼린저 하단(20,2)×0.985, 거래량<직전 30봉 평균의 20배면 매수. 청산=종가>중심선, 익절 1%, 손절 5%." + _FT_TXT)
def c_ft_cluc_5m(F):
    m, _, l = BB(F)
    L = (F.c < E(F, 50)) & (F.c < 0.985 * l) & (F.v < 20 * shf(rmean(F.v, 30)))
    return Plan(build(F, L, None, stop="pct5", rr=0, target_pct=1.0, tag="ftcluc"), exit_long=F.c > m)


@strat("c_ft_macd_cci_5m", "freqtrade MACDStrategy: MACD>시그널 + CCI≤-50", "오실레이터", _FT_SRC + " 'MACDStrategy'", 5,
       "5분봉. MACD(12,26,9)>시그널이고 CCI≤-50이면 매수, MACD<시그널이고 CCI≥100이면 청산, 아니면 장 마감 청산. 손절·익절은 목록에 없어 두지 않음. "
       "해석: CCI 기간=14(TA-Lib 기본값)." + _FT_TXT)
def c_ft_macd_cci_5m(F):
    m, sg, _ = MACD(F)
    cc = F.ind("c_cci14", lambda: N(cci(F.df, 14)))
    return Plan(build(F, (m > sg) & (cc <= -50), None, stop=NOSTOP, rr=0, tag="ftmacd"), exit_long=(m < sg) & (cc >= 100))


@strat("c_ft_quickie_5m", "freqtrade Quickie: ADX>30 + TEMA9 반등 + SMA200 아래", "오실레이터", _FT_SRC + " 'Quickie'", 5,
       "5분봉. ADX(14)>30, TEMA(9)가 볼린저 중심선(20) 아래에서 상승 중, SMA200>종가면 매수. 청산=ADX>70이고 TEMA가 중심선 위에서 하락, 아니면 장 마감 청산. "
       "손절·익절은 목록에 없어 두지 않음. 해석: 중심선=대표가격(고+저+종)/3의 20SMA." + _FT_TXT)
def c_ft_quickie_5m(F):
    def tema():
        e1 = ema(F.C, 9)
        e2 = ema(e1, 9)
        return N(3 * e1 - 3 * e2 + ema(e2, 9))

    t = F.ind("c_tema9", tema)
    mid = F.ind("c_tpmid20", lambda: N(sma((F.H + F.L + F.C) / 3, 20)))
    ad = ADX(F)[0]
    L = (ad > 30) & (t < mid) & (t > shf(t)) & (S(F, 200) > F.c)
    return Plan(build(F, L, None, stop=NOSTOP, rr=0, tag="ftquick"), exit_long=(ad > 70) & (t > mid) & (t < shf(t)))


@strat("c_ft_simple_5m", "freqtrade Simple: MACD>0·볼밴 상단 상승·RSI(7)>70 추격 매수", "오실레이터", _FT_SRC + " 'Simple'", 5,
       "5분봉. MACD>0이고 시그널 위, 볼린저 상단(12,2)이 상승 중, RSI(7)>70이면 매수, RSI(7)>80이면 청산, 아니면 장 마감 청산. 손절·익절은 목록에 없어 두지 않음." + _FT_TXT)
def c_ft_simple_5m(F):
    m, sg, _ = MACD(F)
    _, u, _ = BB(F, 12, 2.0)
    r7 = R(F, 7)
    L = (m > 0) & (m > sg) & (u > shf(u)) & (r7 > 70) & ~(r7 > 80)
    return Plan(build(F, L, None, stop=NOSTOP, rr=0, tag="ftsimple"), exit_long=r7 > 80)


@strat("c_ft_adxmom_5m", "freqtrade ADXMomentum: ADX>25 + 모멘텀>0 + +DI 우위", "추세 지표", _FT_SRC + " 'ADXMomentum'", 5,
       "ADX(14)>25, MOM(14)>0, +DI(25)>25이고 +DI>-DI면 매수, 반대 조건(MOM<0, -DI>25, -DI>+DI)이면 청산. 손절·익절은 목록에 없어 두지 않음. "
       "해석: 5분봉 적용(출처는 1시간봉용)." + _FT_TXT)
def c_ft_adxmom_5m(F):
    ad = ADX(F, 14)[0]
    _, p, m_ = ADX(F, 25)
    mom = F.c - shf(F.c, 14)
    L = (ad > 25) & (mom > 0) & (p > 25) & (p > m_)
    return Plan(build(F, L, None, stop=NOSTOP, rr=0, tag="ftadx"), exit_long=(ad > 25) & (mom < 0) & (m_ > 25) & (m_ > p))


# ============================================================ M29 useThinkScript EMA10 스캘프
@strat("c_ema10_scalp_halfatr", "EMA10 방향 스캘프 (위험 1ATR, 목표 0.5ATR)", "이동평균",
       "useThinkScript 'NQ 1 Minute Scalping'", 1,
       "1분봉. 10EMA 위에서는 매수만, 아래에서는 매도만. 손절=1×ATR(14), 익절=0.5×ATR(14). "
       "해석: 신호 봉=역방향 봉(음봉) 바로 다음에 10EMA 방향으로 마감한 봉(양봉), 출처의 '신호 봉 1틱 밖 진입'은 다음 시가 진입으로 대체. 추적 손절은 반영 안 함. "
       "해석: 청산 후 10분은 재진입하지 않음(출처에 없는 제한. 없으면 하루 80회 넘게 거래해 비용만 쌓이고, 집계 프로그램의 이항검정이 거래 1,030건 이상에서 넘침)")
def c_ema10_scalp_halfatr(F):
    e10, a = E(F, 10), A(F)
    up, dn = F.c > F.o, F.c < F.o
    sigs = []
    for side, cond in ((1, (F.c > e10) & up & shb(dn)), (-1, (F.c < e10) & dn & shb(up))):
        for i in np.flatnonzero(cond & ~np.isnan(a) & (bso(F) >= 1)):
            sigs.append(Sig(i=int(i), side=side, stop_pct=float(a[i] / F.c[i]), target_pct=float(0.5 * a[i] / F.c[i]), tag="e10"))
    return Plan(sigs, cooldown=10)


# ============================================================ M30 SOXL 노이즈 밴드 + VWAP (20분 간격)
@strat("c_soxl_noise_vwap_20m", "SOXL 노이즈 밴드(전일 기준 0.5배) + VWAP 확인, 20분마다 판단", "레버리지 ETF 전용",
       "Maxlovinger/soxl-momentum-strategy(GitHub, SOXL 전용)", 1,
       "sigma=전일 같은 시각의 '종가÷시가-1' 절댓값(lookback 1), 상단=max(당일 시가, 전일 종가)×(1+0.5×sigma), 하단=min(...)×(1-0.5×sigma). "
       "20분마다만 판단: 가격이 상단 위이고 종가≥VWAP이면 매수, 하단 아래이고 종가≤VWAP이면 매도. 반대 신호에 반전, 아니면 장 마감까지 보유, 손절 없음. "
       "해석: 판단 시각=09:50부터 20분 간격")
def c_soxl_noise_vwap_20m(F):
    ub, lb = noise_bands(F, 1, 1, 0.5)
    vw, _ = VW(F)
    mark = ((F.tod + 1) % 20 == 0) & ~np.isnan(ub) & ~np.isnan(lb)
    return Plan(build(F, mark & (F.c > ub) & (F.c >= vw), mark & (F.c < lb) & (F.c <= vw), stop=NOSTOP, rr=0, tag="soxln"),
                reverse=True, cutoff_tod=385)


# ============================================================ M32 기초지수 신호 → 3배 ETF
@strat("c_idx_trend_switch", "지수 추세로 SOXL/SOXS 전환 (EMA 추세 + RSI)", "다른 종목 참조",
       "sudhakaralandur/QQQ_SQQQ_BOT(GitHub, 모의매매 봇)", 5,
       "5분봉. 시장 지수의 빠른 EMA>느린 EMA이고 SOXL의 RSI>60·가격>느린 EMA면 SOXL 매수. 지수가 약세이고 SOXS의 RSI<40·SOXS 가격>SOXS 느린 EMA면 SOXS 매수(=매도 신호). "
       "손절 1%, 익절 2%, 15:50 청산, 청산 후 5분 쉼. 해석: SPY 대신 QQQ를 시장 지수로, QQQ/SQQQ 자리에 SOXL/SOXS, EMA 9/21·RSI 14(README에 길이 없음). "
       "QQQ 자료가 없으면 거래 없음, SOXS 자료가 없으면 매수 쪽만. 손익은 SOXL 가격으로 계산. 최소 5분 보유·일 손실 한도는 반영 안 함")
def c_idx_trend_switch(F):
    q = OTHER.get("QQQ")
    if not q:
        return Plan()
    Q = q[F.n]
    bull, bear = E(Q, 9) > E(Q, 21), E(Q, 9) < E(Q, 21)
    L = bull & (R(F, 14) > 60) & (F.c > E(F, 21))
    Sx = None
    x = OTHER.get("SOXS")
    if x:
        X = x[F.n]
        Sx = bear & (R(X, 14) < 40) & (X.c > E(X, 21))
    return Plan(build(F, L, Sx, stop="pct1", rr=0, target_pct=2.0, tag="idxsw"), flat_tod=379, cooldown=5)


@strat("c_soxl_pml_qqq_soxx", "프리장 저가 지지 + QQQ·SOXX 양봉 확인 매수", "다른 종목 참조",
       "Medium 'Mastering SOXL' 초보자 가이드", 5,
       "프리장 저가를 지켜보다가 QQQ와 SOXX의 5분봉이 양봉일 때 SOXL 매수. "
       "해석: 당일 저가가 프리장 저가의 0.3% 이내(또는 아래)까지 내려온 뒤, 저가가 직전 봉보다 높고 종가가 프리장 저가 위인 SOXL 양봉이며 같은 5분봉이 QQQ·SOXX 모두 양봉인 첫 봉에 매수. "
       "손절=당일 저가-1센트, 익절=2R(출처에 청산 규칙 없음). QQQ 또는 SOXX 자료가 없으면 거래 없음. 매수 전용")
def c_soxl_pml_qqq_soxx(F):
    q, x = OTHER.get("QQQ"), OTHER.get("SOXX")
    if not q or not x:
        return Plan()
    Q, X = q[F.n], x[F.n]
    pml, lod = F.ctx["pml"], LOD(F)
    L = (lod <= pml * 1.003) & (F.l > shf(F.l)) & ~F.is_first & (F.c > pml) & (F.c > F.o) & (Q.c > Q.o) & (X.c > X.o)
    return Plan(build(F, first_per_day(F, L), None, stop_arr=(lod - 0.01, lod), rr=2.0, tag="pmlqx"))


# ============================================================ M33 불/베어 양쪽 역지정가
@strat("c_pair_flip_buystop", "불/베어 양쪽 0.5달러 역지정가 + 0.1달러 추적 손절", "레버리지 ETF 전용",
       "Elite Trader 'Pair daytrading ETFs'", 1,
       "개장 초반 움직임 뒤 SOXL과 SOXS 양쪽에 현재가보다 0.5달러쯤 위에 매수 역지정가를 두고 먼저 체결되는 쪽을 탐, 0.1달러 추적 손절. "
       "해석: 10:00 종가를 기준가로 SOXL이 +0.5달러면 매수, -0.5달러면 매도(=SOXS 매수, SOXS 쪽 역지정가를 SOXL의 같은 폭 하락으로 대체), "
       "추적 손절=진입 후 최고가-0.1달러(1분봉 종가마다 갱신), 손절되면 그 가격을 새 기준가로 다시 양쪽 대기. "
       "0.1달러 손절은 1분봉 안의 순서를 알 수 없어 결과는 근사치. 가격대가 달라지면 달러 폭의 의미도 달라짐")
def c_pair_flip_buystop(F, step=0.50, trail=0.10):
    n = len(F)
    trl, trs = np.zeros(n), np.full(n, 1e12)
    sigs = []
    for s0, s1 in day_slices(F):
        pos, pend, ref, stop, best = 0, 0, np.nan, np.nan, np.nan
        for i in range(s0, s1):
            if pend:
                pos, pend = pend, 0
                best = F.o[i]
                stop = best - pos * trail
            if pos:
                if F.l[i] <= stop if pos == 1 else F.h[i] >= stop:
                    pos, ref = 0, stop
                else:
                    best = max(best, F.h[i]) if pos == 1 else min(best, F.l[i])
                    stop = max(stop, best - trail) if pos == 1 else min(stop, best + trail)
                    (trl if pos == 1 else trs)[i] = stop
            if pos == 0 and F.tod[i] >= 29 and i + 1 < s1:
                if np.isnan(ref):
                    ref = F.c[i]
                    continue
                side = 1 if F.c[i] >= ref + step else (-1 if F.c[i] <= ref - step else 0)
                if side:
                    sigs.append(Sig(i=i, side=side, stop_pct=float(trail / F.c[i]), tag="pairflip"))
                    pend = side
    return Plan(sigs, trail_long=trl, trail_short=trs)


# ============================================================ M34 Hermes VWAP+RSI 역추세 (SOXL, 매수 전용)
@strat("c_hermes_vwap_rsi", "SOXL VWAP 아래 + RSI(24)<23 역추세 매수", "레버리지 ETF 전용",
       "koopatroopa787/hermes-trading 'Hermes' 봇(GitHub, 유전 탐색으로 고른 값·모의계좌)", 1,
       "1분봉, 매수 전용. 가격<VWAP×(1-0.0001), RSI(24)<23, 거래량>평균×0.5289, 개장 후 26봉 이후면 매수. "
       "청산=가격>VWAP×1.01 또는 RSI(24)>82 또는 진입가 대비 -3.82%, 15:50 전량 청산. 해석: 평균 거래량=직전 20봉(README에 길이 없음), '준비 봉 26개'=당일 개장 후 26봉")
def c_hermes_vwap_rsi(F):
    vw, _ = VW(F)
    r24 = R(F, 24)
    ex = (F.c > vw * 1.01) | (r24 > 82)
    L = (F.c < vw * (1 - 0.0001)) & (r24 < 23) & (F.v > 0.5289 * VMA(F, 20)) & (bso(F) >= 26)
    return Plan(build(F, L, None, stop="pct3.82", rr=0, tag="hermes"), exit_long=ex, flat_tod=379)


# ============================================================ M35 WQ Brain 10분 ORB 모멘텀 (SOXL)
@strat("c_wq_orb10", "SOXL 10분 ORB 모멘텀 + 거래량·RSI 필터", "레버리지 ETF 전용",
       "koopatroopa787/hermes-trading 'WQ Brain' 봇(GitHub, 모의계좌)", 1,
       "1분봉. 종가>첫 10분 고가×1.002, 그 봉 거래량>평균×1.5, RSI(14)>55면 매수(종가<첫 10분 저가×0.998, RSI<45는 매도). "
       "손절 2.5%, 익절 4.0%, 최대 20봉 보유, 목표의 절반(+2%)에 닿은 뒤 고점에서 1.5% 밀리면 청산. 해석: 평균 거래량=직전 20봉")
def c_wq_orb10(F):
    orh, orl = opening_range(F, 10)
    r, vol = R(F, 14), F.v > 1.5 * VMA(F, 20)
    cl, cs = (F.c > orh * 1.002) & vol & (r > 55), (F.c < orl * 0.998) & vol & (r < 45)
    n = len(F)
    exl, exs = np.zeros(n, bool), np.zeros(n, bool)
    sigs = []
    for s0, s1 in day_slices(F):
        pos, pend, e, peak, held = 0, 0, np.nan, np.nan, 0
        for i in range(s0, s1):
            if pend:
                pos, pend, e, peak, held = pend, 0, F.o[i], F.o[i], 0
            if pos:
                held += 1
                lo_hit = F.l[i] <= e * (1 - 0.025) if pos == 1 else F.l[i] <= e * (1 - 0.04)
                hi_hit = F.h[i] >= e * (1 + 0.04) if pos == 1 else F.h[i] >= e * (1 + 0.025)
                if lo_hit or hi_hit or held >= 20:
                    pos = 0
                else:
                    peak = max(peak, F.h[i]) if pos == 1 else min(peak, F.l[i])
                    if pos * (peak / e - 1) >= 0.02 and pos * (F.c[i] / peak - 1) <= -0.015:
                        (exl if pos == 1 else exs)[i] = True
                        pos = 0
            if pos == 0 and i + 1 < s1:
                side = 1 if cl[i] else (-1 if cs[i] else 0)
                if side:
                    sigs.append(Sig(i=i, side=side, stop_pct=0.025, target_pct=0.04, max_hold=20, tag="wqorb"))
                    pend = side
    return Plan(sigs, exit_long=exl, exit_short=exs)


# ============================================================ M38 장 막판 리밸런싱 방향
@strat("c_rebal_flow_1530", "15:30 당일 등락 ±3% 방향 추종 (리밸런싱 가설)", "시간·갭",
       "레버리지 ETF 리밸런싱 문헌(Fed FEDS 2013-48, Barbon 외) — 3배 ETF 15:30 규칙의 검증은 출처에 없음(가설)", 1,
       "해석(목록 작성자의 SOXL용 가설): 15:30에 SOXL의 전일 종가 대비 수익률이 +3% 이상이면 매수, -3% 이하면 매도해 15:59에 청산. 손절 없음")
def c_rebal_flow_1530(F):
    ret = F.c / F.ctx["pdc"] - 1
    at = F.tod == 359
    return Plan(build(F, at & (ret >= 0.03), at & (ret <= -0.03), stop=NOSTOP, rr=0, tag="rebal"), cutoff_tod=389, flat_tod=388)


# ============================================================ M40 SOXL VWAP 꺾임
@strat("c_soxl_vwap_rollover", "개장 뒤 VWAP 아래로 꺾이면 매도 (목표=전일 종가)", "VWAP",
       "TradingView SOXL 아이디어 글(재량 계획)", 5,
       "개장 뒤 VWAP 아래로 꺾이면 손절·목표를 정해 매도. "
       "해석: 09:35 이후, 그날 VWAP 위에 있다가 5분봉 종가가 처음 VWAP 아래에서 마감하면 매도, 손절=그 봉 고가와 프리장 고가 중 가까운 쪽, 목표=전일 종가(종가보다 아래일 때만). "
       "VWAP 위로 올라서는 반대 경우는 대칭 매수(손절=그 봉 저가/프리장 저가 중 가까운 쪽, 목표=전일 종가)")
def c_soxl_vwap_rollover(F):
    vw, _ = VW(F)
    pdc, pmh, pml = F.ctx["pdc"], F.ctx["pmh"], F.ctx["pml"]
    d = F.c - vw
    was_up = shb(dcum(F, (d > 0).astype(float)) > 0) & ~F.is_first
    was_dn = shb(dcum(F, (d < 0).astype(float)) > 0) & ~F.is_first
    ok = F.tod >= 5
    Sx = first_per_day(F, ok & was_up & (d < 0) & (shf(d) >= 0) & (pdc < F.c))
    L = first_per_day(F, ok & was_dn & (d > 0) & (shf(d) <= 0) & (pdc > F.c))
    ss = np.where(pmh > F.c, np.fmin(F.h, pmh), F.h)
    sl = np.where(pml < F.c, np.fmax(F.l, pml), F.l)
    return Plan(build(F, L, Sx, stop_arr=(sl, ss), rr=0, target=(pdc, pdc), tag="vwroll"))


# ============================================================ 일 단위 통계 도구 (표본 안의 직전 세션만 사용)
def prior_day_mean(vals, look, minp):
    """날짜별 값 배열 -> 각 날짜에 대해 직전 look일 평균(당일 제외, 유효한 값이 minp개 미만이면 NaN)."""
    v = np.asarray(vals, float)
    out = np.full(len(v), np.nan)
    for d in range(len(v)):
        w = v[max(0, d - look):d]
        w = w[~np.isnan(w)]
        if len(w) >= minp:
            out[d] = w.mean()
    return out


# ============================================================ M01 상대강도 + 지수 추세선 돌파 (r/RealDayTrading)
@strat("c_rdt_rs_trendline", "상대강도 유지 + QQQ 하락 추세선 돌파 시 매수", "다른 종목 참조",
       "r/RealDayTrading 'A Simple Strategy'(HSeldon2020, redlib 미러 검색 요약)", 5,
       "5분봉. 시장(SPY)이 하락 추세선을 위로 돌파하는 순간, 상대강도를 유지해 온 종목을 매수하고 더 강해 보이지 않으면 청산(손절 규칙 없음). "
       "해석: SPY 대신 QQQ. 상대강도 RS=SOXL의 최근 12개 5분봉 수익률-베타×QQQ의 같은 구간 수익률(개장 1시간 안에는 당일 시가부터), 베타=표본 안 이전 날들의 5분봉 수익률로 추정(이전 2일 이상 필요), "
       "최근 3봉 연속 RS>0. 추세선=QQQ의 가장 최근 확정 스윙 고점 2개(좌우 3봉, 당일, 둘째가 더 낮음)를 잇는 선, 10:00 이후 QQQ 5분봉 종가가 그 선을 처음 넘을 때 진입(선마다 1회). "
       "청산=RS<0이 2봉 연속 또는 장 마감. 매도는 상대약세+QQQ 상승 추세선 하향 이탈로 대칭. QQQ 자료가 없으면 거래 없음. 원 기법은 개별 종목용")
def c_rdt_rs_trendline(F):
    q = OTHER.get("QQQ")
    if not q:
        return Plan()
    Q = q[F.n]
    n = len(F)
    rs_, rq_ = F.c / shf(F.c) - 1, Q.c / shf(Q.c) - 1
    ok = ~F.is_first & ~np.isnan(rs_) & ~np.isnan(rq_)
    nd = int(F.day.max()) + 1
    beta_d = np.full(nd, np.nan)
    for d in range(2, nd):
        m = ok & (F.day < d)
        x, y = rq_[m], rs_[m]
        vx = ((x - x.mean()) ** 2).sum()
        if len(x) >= 100 and vx > 0:
            beta_d[d] = ((x - x.mean()) * (y - y.mean())).sum() / vx
    beta = beta_d[F.day]
    far = bso(F) >= 12
    r12s = F.c / np.where(far, shf(F.c, 12), F.ctx["dopen"]) - 1
    r12q = Q.c / np.where(far, shf(Q.c, 12), Q.ctx["dopen"]) - 1
    rs = r12s - beta * r12q
    strong = (rs > 0) & shb(rs > 0) & shb(rs > 0, 2)
    weak = (rs < 0) & shb(rs < 0) & shb(rs < 0, 2)
    lo, hi = swing_conf(Q, 3)
    sigs = []
    for s0, s1 in day_slices(F):
        for side, conf, px, cond in ((1, hi, Q.h, strong), (-1, lo, Q.l, weak)):
            pts, line = [], None  # line = (i2, p2, 기울기)
            for i in range(s0, s1):
                if conf[i] and i - 3 >= s0:
                    pts.append(i - 3)
                    line = None
                    if len(pts) >= 2:
                        p1, p2 = pts[-2], pts[-1]
                        if side * (px[p1] - px[p2]) > 0:
                            line = (p2, px[p2], (px[p2] - px[p1]) / (p2 - p1))
                    continue
                if line is None:
                    continue
                lv = line[1] + line[2] * (i - line[0])
                if side * (Q.c[i] - lv) > 0:
                    if F.tod[i] >= 30 and cond[i]:
                        sigs.append(Sig(i=i, side=side, tag="rdtrs"))
                    if F.tod[i] >= 30:
                        line = None
    sigs.sort(key=lambda s: s.i)
    return Plan(sigs, exit_long=(rs < 0) & shb(rs < 0), exit_short=(rs > 0) & shb(rs > 0))


# ============================================================ M02·M03 VWAP/8EMA 반등 뒤 고점 기준 AVWAP 돌파
def _ha_daily_dir(F):
    """날짜별 +1/-1/0: 직전 두 세션의 일봉 하이킨아시가 모두 양봉이면 +1, 모두 음봉이면 -1.
    표본 안 정규장 일봉(09:30부터 자료가 있는 날만)으로 계산하고, 그런 날이 앞에 3일 이상 있어야 값을 낸다."""
    o, h, l, c = daily_from_frame(F)
    hc = (o + h + l + c) / 4
    out = np.zeros(len(o))
    ho, hist = np.nan, []  # hist = 지금까지 온전한 세션들의 하이킨아시 색(+1/-1/0)
    for d in range(len(o)):
        if len(hist) >= 3 and hist[-1] == hist[-2] and hist[-1] != 0:
            out[d] = hist[-1]
        if np.isnan(hc[d]):
            continue
        ho = (o[d] + c[d]) / 2 if np.isnan(ho) else ho
        hist.append(float(np.sign(hc[d] - ho)))
        ho = (ho + hc[d]) / 2
    return out


def _rdt_avwap(F, ha_filter):
    vw, _ = VW(F)
    e8, pdc = E(F, 8), F.ctx["pdc"]
    pv = (F.h + F.l + F.c) / 3 * F.v
    had = _ha_daily_dir(F) if ha_filter else None
    sigs = []
    for s0, s1 in day_slices(F):
        for side in (1, -1):
            if ha_filter and had[F.day[s0]] != side:
                continue
            ext, spv, sv, pb, prev_av = np.nan, 0.0, 0.0, False, np.nan
            for i in range(s0, s1):
                x = F.h[i] if side == 1 else F.l[i]
                if np.isnan(ext) or side * (x - ext) > 0:  # 새 당일 고가(저가) -> 기준점을 옮긴다
                    ext, spv, sv, pb, prev_av = x, 0.0, 0.0, False, np.nan
                spv += pv[i]
                sv += F.v[i]
                av = spv / sv if sv > 0 else F.c[i]
                if side == 1:
                    touch = (F.l[i] <= vw[i] < F.c[i]) or (F.l[i] <= e8[i] < F.c[i])
                else:
                    touch = (F.h[i] >= vw[i] > F.c[i]) or (F.h[i] >= e8[i] > F.c[i])
                pb = pb or touch
                if (pb and not np.isnan(prev_av) and side * (F.c[i] - av) > 0 and side * (F.c[i - 1] - prev_av) <= 0
                        and side * (F.c[i] - vw[i]) > 0 and side * (F.c[i] - pdc[i]) > 0):
                    sigs.append(Sig(i=i, side=side, tag="rdtav"))
                    pb = False
                prev_av = av
    sigs.sort(key=lambda s: s.i)
    return Plan(sigs, exit_long=F.c < vw, exit_short=F.c > vw)


_RDT_TXT = ("해석: 매수는 종가>세션 VWAP·종가>전일 종가일 때만. 저가가 VWAP 또는 8EMA(5분봉)에 닿고 그 위에서 마감한 눌림 봉이 나온 뒤, "
            "당일 고가 봉에서 시작한 AVWAP(고점 기준 VWAP) 위로 5분봉 종가가 처음 올라서면 매수. 청산=종가가 세션 VWAP 아래 또는 장 마감(별도 손절 없음). "
            "매도는 당일 저가 기준 AVWAP 하향 이탈로 대칭. 출처의 일봉 지지·저항 확인, 'L+/H-' 조건, 피봇 손절은 요약에 설명이 없어 반영 안 함")


@strat("c_rdt_avwap_hod", "VWAP·8EMA 반등 뒤 고점 기준 AVWAP 돌파", "VWAP",
       "r/RealDayTrading 'Introduction to basic RS/RW intraday setup'(검색 요약)", 5,
       "장중 지지(특히 VWAP)나 8EMA에서 반등한 종목을 당일 고가/저가 기준 AVWAP 돌파에 진입. " + _RDT_TXT)
def c_rdt_avwap_hod(F):
    return _rdt_avwap(F, False)


@strat("c_rdt_avwap_hod_ha", "AVWAP 돌파 + 일봉 하이킨아시 2일 연속 필터", "VWAP",
       "r/RealDayTrading 'Strategy overview'의 필터 묶음(검색 요약)", 5,
       "c_rdt_avwap_hod에 필터 추가: 일봉 하이킨아시가 직전 2일 연속 양봉일 때만 매수, 2일 연속 음봉일 때만 매도(VWAP 위에서는 매도 금지·아래에서는 매수 금지 규칙은 이미 포함). "
       "해석: 일봉 하이킨아시는 표본 안 정규장 일봉으로 계산(온전한 세션이 앞에 3일 이상 있어야 신호). " + _RDT_TXT)
def c_rdt_avwap_hod_ha(F):
    return _rdt_avwap(F, True)


# ============================================================ M41 Crabel 스트레치
def _crabel(F, nr):
    o, h, l, c = daily_from_frame(F)
    stretch = prior_day_mean(np.minimum(np.abs(o - h), np.abs(o - l)), 10, 10)[F.day]
    do = F.ctx["dopen"]
    hit_up, hit_dn = F.c >= do + stretch, F.c <= do - stretch
    ok = np.ones(len(F), bool)
    if nr:
        r = h - l
        flag = np.zeros(len(o), bool)
        for d in range(4, len(o)):
            flag[d] = r[d - 1] < r[d - 4:d - 1].min() or (h[d - 1] <= h[d - 2] and l[d - 1] >= l[d - 2])
        ok = flag[F.day]
    first = first_per_day(F, ok & (hit_up | hit_dn))
    return Plan(build(F, first & hit_up, first & hit_dn, stop_arr=(do, do), rr=0, tag="stretch"))


_CRABEL_TXT = ("스트레치=직전 10일의 min(|시가-고가|, |시가-저가|) 단순평균. 당일 시가+스트레치에 매수 역지정가, 시가-스트레치에 매도 역지정가, 먼저 닿는 쪽 하루 1회. "
               "해석: 손절=당일 시가, 장 마감 청산(출처 요약에 청산 규칙 없음). 해석: 역지정가 대신 1분봉 종가가 그 가격을 넘으면 다음 시가 진입. "
               "일봉은 표본 안 정규장 봉으로 계산하므로 표본 11일째부터 신호")


@strat("c_crabel_stretch", "Crabel 스트레치 시가 돌파", "시가 범위 돌파", "Toby Crabel 'stretch' (MyPivots 사전·포럼)", 1, _CRABEL_TXT)
def c_crabel_stretch(F):
    return _crabel(F, False)


@strat("c_crabel_stretch_nr", "Crabel 스트레치 + NR4/NR7/인사이드 데이 필터", "시가 범위 돌파", "Toby Crabel 'stretch' + 좁은 범위 필터", 1,
       "전일이 NR4(범위가 앞선 3일보다 좁음, NR7은 여기에 포함)이거나 인사이드 데이일 때만 스트레치 돌파 진입. " + _CRABEL_TXT)
def c_crabel_stretch_nr(F):
    return _crabel(F, True)


# ============================================================ M42 Mark Fisher ACD
@strat("c_acd_a_c", "ACD: 시가 범위 A 돌파 확정 + C 반전", "시가 범위 돌파", "Mark Fisher ACD (NexusFi·LuxAlgo 설명)", 1,
       "시가 범위 밖 A값만큼 떨어진 A_up/A_down을 가격이 일정 시간 지키면 그 방향 진입, A가 실패하고 반대편으로 C값만큼 뚫으면 반전. "
       "해석: 시가 범위=09:30~09:45, A=직전 10일 평균 일중 범위의 10%, A 확정=1분봉 종가 7개 연속 A선 밖, 손절=시가 범위 중간, "
       "C=반대편 범위 끝에서 평균 범위의 15% 밖(그날 A가 먼저 난 반대쪽만), 장 마감 청산. 해석: 평균 범위는 표본 안 직전 세션(최대 10, 최소 5)으로 계산")
def c_acd_a_c(F):
    _, h, l, _ = daily_from_frame(F)
    adr = prior_day_mean(h - l, 10, 5)[F.day]
    orh, orl = opening_range(F, 15)
    sigs = []
    for s0, s1 in day_slices(F):
        a_side, run_u, run_d = 0, 0, 0
        for i in range(s0, s1):
            if np.isnan(orh[i]) or np.isnan(adr[i]):
                continue
            mid = (orh[i] + orl[i]) / 2
            if a_side == 0:
                run_u = run_u + 1 if F.c[i] > orh[i] + 0.10 * adr[i] else 0
                run_d = run_d + 1 if F.c[i] < orl[i] - 0.10 * adr[i] else 0
                if run_u >= 7 or run_d >= 7:
                    a_side = 1 if run_u >= 7 else -1
                    sigs.append(Sig(i=i, side=a_side, stop=float(mid), tag="acdA"))
            elif a_side == 1 and F.c[i] < orl[i] - 0.15 * adr[i]:
                sigs.append(Sig(i=i, side=-1, stop=float(mid), tag="acdC"))
                break
            elif a_side == -1 and F.c[i] > orh[i] + 0.15 * adr[i]:
                sigs.append(Sig(i=i, side=1, stop=float(mid), tag="acdC"))
                break
    return Plan(sigs, reverse=True)


# ============================================================ M43 15분 시가 범위 스캘프
@strat("c_or15_scalp_1min", "15분 시가 범위 돌파 초단타 (±0.2%, 1분 시간 손절)", "시가 범위 돌파",
       "Elite Trader '15 minute open range scalp'(ES 선물, 2007~08년)", 1,
       "첫 15분 고가 2틱 위 매수·저가 2틱 아래 매도 역지정가, 1포인트 이익이면 바로 청산, 1포인트 손실 또는 1분이 지나도 열려 있으면 청산. "
       "해석: ES 1포인트≈지수의 0.07% → 3배 ETF는 가격의 약 0.2%를 익절·손절 폭으로, 2틱=2센트. 해석: 역지정가 대신 1분봉 종가가 그 가격을 넘으면 다음 시가에 진입해 "
       "그 1분봉 종가에 시간 청산. 방향별 하루 1회. 1분봉으로는 체결 순서를 알 수 없어 결과는 근사치")
def c_or15_scalp_1min(F):
    orh, orl = opening_range(F, 15)
    L, Sx = first_per_day(F, F.c >= orh + 0.02), first_per_day(F, F.c <= orl - 0.02)
    return Plan(build(F, L, Sx, stop="pct0.2", rr=0, target_pct=0.2, max_hold=1, tag="or15s"))


# ============================================================ M44 Trade2Win 5분 범위 중간값 + 실패 돌파
@strat("c_t2w_failed_break_pivot", "5분 범위 상단 돌파 실패 뒤 중간값 아래 매수", "시가 범위 돌파",
       "Trade2Win '100% Mech Stock Day Trade System'(2008년경)", 1,
       "첫 5분 범위의 중간값을 기준선으로 두고, 상단 돌파가 실패하면 기준선보다 (돌파 폭의 약 2배) 아래에 매수 지정가, 14:00 이후 최근 15분 최고가에 닿으면 청산. "
       "해석: 실패 돌파=1분봉 고가가 5분 범위 상단을 x만큼 넘은 뒤 종가가 다시 상단 아래, 매수가=중간값-2x, 14:00 이후 직전 15봉 최고가에 고가가 닿으면 청산, 손절 없음(출처에 없음). "
       "해석: 지정가 체결 대신 저가가 매수가에 닿은 봉의 다음 시가에 진입(체결가가 달라 근사치). 매수 전용, 하루 1회. 출처의 '직전 9일 범위로 정하는 정확한 폭'은 알 수 없음")
def c_t2w_failed_break_pivot(F):
    orh, orl = opening_range(F, 5)
    sigs = []
    for s0, s1 in day_slices(F):
        st, x, lim = 0, 0.0, np.nan
        for i in range(s0, s1):
            if np.isnan(orh[i]):
                continue
            if st < 2:
                if F.h[i] > orh[i]:
                    st, x = 1, max(x, F.h[i] - orh[i])
                if st == 1 and F.c[i] < orh[i]:
                    st, lim = 2, (orh[i] + orl[i]) / 2 - 2 * x
                continue
            if F.l[i] <= lim:
                sigs.append(Sig(i=i, side=1, tag="t2w"))
                break
    ex = (F.tod >= 270) & (F.h >= shf(rmax(F.h, 15)))
    return Plan(sigs, exit_long=ex)


# ============================================================ M45 갭 메우기 (Forex Factory 규칙)
@strat("c_gap_fade_ff", "작은 갭 메우기 (큰 갭은 건너뜀)", "시간·갭", "Forex Factory 'Fade The Gap'(ES 선물)", 1,
       "개장 때 갭 반대 방향으로 진입. 작은 갭은 완전히 메워지면 청산·손절=갭 크기만큼 반대, 큰 갭은 갭의 50%에서 청산·손절도 50%. 아주 작은 갭과 너무 큰 갭은 건너뜀. "
       "해석: 3배 ETF라 기준을 3배로 — 갭 0.06% 미만·2.25% 초과는 건너뜀, 1.5% 미만이면 '작은 갭'. 해석: 엔진상 09:30 진입이 안 돼 첫 1분봉이 끝난 09:31 시가에 진입, "
       "목표·손절은 당일 시가 기준 가격으로 고정")
def c_gap_fade_ff(F):
    gap, do, pdc = F.ctx["gap"], F.ctx["dopen"], F.ctx["pdc"]
    g, sz, sg = np.abs(gap), np.abs(do - pdc), np.sign(gap)
    small = g < 0.015
    ok = (F.tod == 0) & (g >= 0.0006) & (g <= 0.0225)
    tg = np.where(small, pdc, do - sg * 0.5 * sz)
    st = np.where(small, do + sg * sz, do + sg * 0.5 * sz)
    return Plan(build(F, ok & (gap < 0), ok & (gap > 0), stop_arr=(st, st), rr=0, target=(tg, tg), tag="gapff"))


# ============================================================ M46 Forex Factory 5분 시스템
@strat("c_ff_5min_sma50_zone", "50SMA 기울기 + 10/21EMA 구간 눌림", "이동평균", "Forex Factory '5Min Intraday System'(외환)", 5,
       "5분봉. 50SMA 각도가 20도보다 크고 가격이 21EMA와 10EMA 사이 구간으로 되돌아오면 추세 방향 진입, 손절 6핍·익절 8~10핍, 하루 3회까지. "
       "해석: '각도>20도'=50SMA가 최근 5봉 동안 봉당 0.1×ATR(14) 넘게 상승, 구간 진입=저가가 10EMA 이하로 처음 내려오고 종가는 21EMA 이상, 손절 0.6×ATR, 익절 0.9×ATR. 매도 대칭")
def c_ff_5min_sma50_zone(F):
    s50, a, e10, e21 = S(F, 50), A(F), E(F, 10), E(F, 21)
    slope = (s50 - shf(s50, 5)) / 5
    L = (slope > 0.1 * a) & (e10 > e21) & (F.l <= e10) & (F.c >= e21) & (shf(F.l) > shf(e10))
    Sx = (slope < -0.1 * a) & (e10 < e21) & (F.h >= e10) & (F.c <= e21) & (shf(F.h) < shf(e10))
    keep = first_n_per_day(F, L | Sx, 3)
    return Plan(build(F, L & keep, Sx & keep, stop="atr0.6", rr=0, target=(F.c + 0.9 * a, F.c - 0.9 * a), tag="ff5"))


# ============================================================ M47 Initial Balance 계열
@strat("c_ib_break_pullback", "IB(첫 1시간) 돌파 뒤 경계 되돌림 진입", "시가 범위 돌파", "TradingView 'Initial Balance Breakout Strategy'", 5,
       "5분봉. IB=09:30~10:30. IB 고가가 먼저 깨진 날은 매수만, 저가가 먼저 깨진 날은 매도만, 되돌림에서 진입. 익절=IB 경계 밖 IB 폭의 0.5배, 손절=경계 안쪽 IB 폭의 60%, "
       "진입 15:00까지, 15:30 시간 청산, 하루 1회. 해석: 되돌림 진입가=깨진 IB 경계(저가가 경계 이하로 내려오고 종가는 경계 위인 봉의 다음 시가). "
       "해석: IB 폭 필터(지수 기준 가격의 0.3~1.5%)를 3배 ETF라 0.9~4.5%로 환산")
def c_ib_break_pullback(F):
    ibh, ibl = opening_range(F, 60)
    sigs = []
    for s0, s1 in day_slices(F):
        dirn = 0
        for i in range(s0, s1):
            if np.isnan(ibh[i]):
                continue
            w = ibh[i] - ibl[i]
            if not (0.009 <= w / ((ibh[i] + ibl[i]) / 2) <= 0.045):
                break
            up, dn = F.h[i] > ibh[i], F.l[i] < ibl[i]
            if dirn == 0:
                if up and dn:
                    break
                dirn = 1 if up else (-1 if dn else 0)
                continue
            if (dirn == 1 and dn) or (dirn == -1 and up):
                break
            edge = ibh[i] if dirn == 1 else ibl[i]
            if (F.l[i] <= edge <= F.c[i]) if dirn == 1 else (F.h[i] >= edge >= F.c[i]):
                sigs.append(Sig(i=i, side=dirn, stop=float(edge - dirn * 0.6 * w), target=float(edge + dirn * 0.5 * w), tag="ibpb"))
                break
    return Plan(sigs, cutoff_tod=329, flat_tod=359)


@strat("c_ib_low_reclaim_vwap", "IB 저가 이탈 뒤 탈환 → VWAP 목표 매수", "시가 범위 돌파",
       "Charlie-Davis1110/NQ-initial-balance-VWAP-mean-reversion-research(GitHub)", 5,
       "IB(09:30~10:30) 저가를 깨고 내려갔다가 다시 올라서면 매수, 목표=VWAP, 손절=20 NQ포인트. 매수 전용(출처에서 대칭 매도는 모든 손절 폭에서 손실). "
       "해석: 5분봉 종가 기준 탈환(직전 종가<IB 저가, 이번 종가>IB 저가), 목표=신호 시점 VWAP(종가보다 위일 때만), 손절=20 NQ포인트≈0.1%를 3배 ETF라 0.3%로 환산. 본전 손절 이동은 반영 안 함")
def c_ib_low_reclaim_vwap(F):
    _, ibl = opening_range(F, 60)
    vw, _ = VW(F)
    L = (shf(F.c) < ibl) & (F.c > ibl) & (vw > F.c) & (F.tod >= 65)
    return Plan(build(F, L, None, stop="pct0.3", rr=0, target=(vw, vw), tag="ibrc"))


@strat("c_ib_ext_fade_p617", "IB 확장 뒤 경계 복귀 역추세 (목표=IB 중간)", "시가 범위 돌파", "Prat617/strategic #1 (GitHub, 승률 주장은 미검증)", 5,
       "5분봉. IB(09:30~10:30) 밖으로 IB 폭의 0.5~1.0배까지 나갔던 가격이 다시 IB 경계 안으로 종가 마감하고 거래량≥20봉 평균의 1.2배면 역방향 진입. "
       "목표=IB 중간, 손절=IB 폭의 0.5배, 15:45 청산, 방향별 하루 1회. IB 폭이 평균의 0.70배 미만인 좁은 날은 건너뜀. "
       "해석: 평균 IB 폭은 직전 20세션 대신 표본 안 직전 세션(최대 20, 최소 5)으로 계산. 해석: 1.0배 넘게 나간 날은 그 방향 신호 없음")
def c_ib_ext_fade_p617(F):
    ibh, ibl = opening_range(F, 60)
    w = ibh - ibl
    wd = pd.Series(w).groupby(F.day).max().reindex(range(int(F.day.max()) + 1)).to_numpy()
    with np.errstate(divide="ignore", invalid="ignore"):
        ok = (w / prior_day_mean(wd, 20, 5)[F.day] >= 0.70) & (F.v >= 1.2 * VMA(F, 20))
        eu, ed = (HOD(F) - ibh) / w, (ibl - LOD(F)) / w
    Sx = first_per_day(F, ok & (eu >= 0.5) & (eu <= 1.0) & (shf(F.c) >= ibh) & (F.c < ibh))
    L = first_per_day(F, ok & (ed >= 0.5) & (ed <= 1.0) & (shf(F.c) <= ibl) & (F.c > ibl))
    mid = (ibh + ibl) / 2
    return Plan(build(F, L, Sx, stop_arr=(F.c - 0.5 * w, F.c + 0.5 * w), rr=0, target=(mid, mid), tag="ibfade"), flat_tod=374)


# ============================================================ M48 이중 VWAP 갭 반전
@strat("c_dual_vwap_gap_rev", "갭 상승일 세션 VWAP·2일 VWAP 동시 이탈 매도", "VWAP", "Kenny Glick 방식(Elite Trader에 전해진 설명)", 1,
       "1분 VWAP과 전일 기준 다일 VWAP을 함께 깨는 갭 되돌림 매매(수치 없음). "
       "해석: 갭 상승일에 1분봉 종가가 처음으로 세션 VWAP과 2일 VWAP 모두 아래에서 마감하면 매도, 손절=당일 고가+1센트, 목표=전일 종가. 갭 하락일은 대칭 매수. "
       "해석: 2일 VWAP은 '전일 프리장 시가'가 아니라 전일 정규장 시가부터 계산(프리장 분봉이 없음)")
def c_dual_vwap_gap_rev(F):
    vw, _ = VW(F)
    gap, pdc = F.ctx["gap"], F.ctx["pdc"]
    pv = (F.h + F.l + F.c) / 3 * F.v
    nd = int(F.day.max()) + 1
    tpv = np.r_[np.nan, pd.Series(pv).groupby(F.day).sum().reindex(range(nd)).to_numpy()[:-1]][F.day]
    tv = np.r_[np.nan, pd.Series(F.v).groupby(F.day).sum().reindex(range(nd)).to_numpy()[:-1]][F.day]
    prev_full = np.r_[False, full_day(F)[:-1]][F.day]  # 전일 분봉이 09:30부터 있어야 2일 VWAP이 성립
    with np.errstate(divide="ignore", invalid="ignore"):
        av2 = np.where(prev_full, (tpv + dcumsum(F, pv)) / (tv + dcumsum(F, F.v)), np.nan)
    Sx = first_per_day(F, (gap > 0) & (F.c < vw) & (F.c < av2) & (pdc < F.c) & (bso(F) >= 1))
    L = first_per_day(F, (gap < 0) & (F.c > vw) & (F.c > av2) & (pdc > F.c) & (bso(F) >= 1))
    return Plan(build(F, L, Sx, stop_arr=(LOD(F) - 0.01, HOD(F) + 0.01), rr=0, target=(pdc, pdc), tag="dvw"))


# ============================================================ M51 오버나이트 고저 첫 접촉 역추세
@strat("c_overnight_fade_first_touch", "개장 1시간 안 프리장 고가/저가 첫 접촉 역추세 (1:1)", "기준 가격",
       "spagnola-analytics/intraday-strategies(GitHub, MES 1분봉)", 1,
       "09:30~10:30에 오버나이트 고가에 처음 닿으면 매도, 저가에 처음 닿으면 매수(레벨당 첫 접촉만), 보상:위험 1:1. "
       "해석: 오버나이트 고저=프리장(04:00~09:29) 고저, 시가가 레벨 안쪽에서 시작한 날만. 해석: 손절 폭이 README에 없어 0.5%로 둠(익절도 0.5%). 접촉한 봉의 다음 시가 진입")
def c_overnight_fade_first_touch(F):
    pmh, pml, do = F.ctx["pmh"], F.ctx["pml"], F.ctx["dopen"]
    win = F.tod < 60
    Sx = first_per_day(F, win & (F.h >= pmh) & (do < pmh))
    L = first_per_day(F, win & (F.l <= pml) & (do > pml))
    return Plan(build(F, L, Sx, stop="pct0.5", rr=0, target_pct=0.5, tag="onf"), cutoff_tod=60)


# ============================================================ M52 Raschke Anti
@strat("c_raschke_anti", "Raschke 'Anti' (3-10 오실레이터 첫 눌림)", "오실레이터", "Linda Raschke 'Anti'(MQL5 글 요약)", 5,
       "5분봉. 시그널선이 0선을 넘어 추세 전환이 확인된 뒤, 3-10 오실레이터의 첫 눌림에서 진입, 빠른 선이 시그널선을 되넘으면 청산. "
       "해석: 오실레이터=3SMA-10SMA, 시그널=그것의 16SMA(통상 정의, 요약에는 구성 없음). 첫 눌림=전환 뒤 빠른 선이 1봉 이상 내려갔다가 다시 올라가는 첫 봉(시그널선이 0 위일 때). "
       "손절=최근 5봉 저가(출처에 없음). 매도 대칭")
def c_raschke_anti(F):
    fast = S(F, 3) - S(F, 10)
    slow = F.ind("c_310sig", lambda: rmean(fast, 16))
    n = len(F)
    L, Sx = np.zeros(n, bool), np.zeros(n, bool)
    armed, dipped = 0, False
    for i in range(2, n):
        if np.isnan(slow[i - 1]):
            continue
        if slow[i] > 0 >= slow[i - 1]:
            armed, dipped = 1, False
        elif slow[i] < 0 <= slow[i - 1]:
            armed, dipped = -1, False
        elif armed:
            d = armed * (fast[i] - fast[i - 1])
            if d < 0:
                dipped = True
            elif d > 0 and dipped:
                (L if armed == 1 else Sx)[i] = True
                armed = 0
    return Plan(build(F, L, Sx, stop="swing5", rr=0, tag="anti"), exit_long=xdn(fast, slow), exit_short=xup(fast, slow))


# ============================================================ M53 카마릴라 (레벨 손절·목표, 20EMA 필터)
def _cam(F):
    c, r = F.ctx["pdc"], F.ctx["pdh"] - F.ctx["pdl"]
    return c + 0.275 * r, c - 0.275 * r, c + 0.55 * r, c - 0.55 * r


@strat("c_camarilla_h3l3_fade", "카마릴라 H3/L3 꼬리 거부 역추세 (손절=H4/L4 밖)", "기준 가격", "Camarilla 피봇(Barchart·NexusFi·TradingView)", 5,
       "5분봉. 고가가 H3에 닿고 종가는 H3 아래(꼬리 거부)면 매도, 저가가 L3에 닿고 종가가 위면 매수. 손절=H4/L4 바로 밖, 14:00 이후 진입 없음, 그날 이미 3번 닿은 레벨은 건너뜀. "
       "H3=전일 종가+0.275×전일 범위, H4=+0.55×범위(L은 대칭). 해석: 목표=반대편 L3/H3(출처는 '범위 안쪽 다음 레벨들'), 손절=H4/L4 밖 0.1×ATR")
def c_camarilla_h3l3_fade(F):
    h3, l3, h4, l4 = _cam(F)
    a = A(F)
    th, tl = (F.h >= h3) & ~(shf(F.h) >= h3), (F.l <= l3) & ~(shf(F.l) <= l3)
    ok = F.tod + F.n <= 270
    Sx = ok & th & (F.c < h3) & (dcumsum(F, th) <= 3)
    L = ok & tl & (F.c > l3) & (dcumsum(F, tl) <= 3)
    return Plan(build(F, L, Sx, stop_arr=(l4 - 0.1 * a, h4 + 0.1 * a), rr=0, target=(h3, l3), tag="cam3f"), cutoff_tod=270)


@strat("c_camarilla_h4l4_break", "카마릴라 H4/L4 종가 돌파 + 20EMA (손절=H3/L3)", "기준 가격", "Camarilla 피봇(TradingView 'Camarilla + 20 EMA')", 5,
       "5분봉. 종가가 H4를 상향 돌파하고 20EMA 위면 매수, L4를 하향 이탈하고 20EMA 아래면 매도. 손절=H3/L3, 14:00 이후 진입 없음, 방향별 하루 1회. "
       "해석: 목표 H5/L5는 공식이 출처에 없어 두지 않고 장 마감 청산")
def c_camarilla_h4l4_break(F):
    h3, l3, h4, l4 = _cam(F)
    e20 = E(F, 20)
    ok = F.tod + F.n <= 270
    L = first_per_day(F, ok & xup(F.c, h4) & (F.c > e20))
    Sx = first_per_day(F, ok & xdn(F.c, l4) & (F.c < e20))
    return Plan(build(F, L, Sx, stop_arr=(h3, l3), rr=0, tag="cam4b"), cutoff_tod=270)
