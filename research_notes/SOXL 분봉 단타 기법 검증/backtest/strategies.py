"""유튜브·커뮤니티에서 수집한 분봉 단타 기법을 규칙으로 옮긴 것.

각 함수는 n분봉 프레임 F를 받아 Plan(신호 목록 + 청산 규칙)을 돌려준다.
신호는 '봉이 끝난 시점'에 확정되고, 엔진이 다음 1분봉 시가에 진입시킨다.
출처가 재량적 판단을 요구하는 기법은 가장 가까운 기계적 해석으로 옮겼다(desc에 표시).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from bt import (
    Frame, Plan, Sig, adx, atr, bbands, cci, chandelier, donchian, ema, heikin_ashi, hma, ichimoku,
    keltner, macd, psar, qqe, range_filter, rsi, session_vwap, sma, squeeze_momentum, ssl_channel,
    stoch, stoch_rsi, supertrend, ut_bot, wavetrend, willr,
)

REG: list[dict] = []
# 다른 종목(QQQ, SOXX, NVDA, SOXS)의 프레임. OTHER["QQQ"][n] 은 SOXL의 n분봉 프레임과 봉이 1:1로 맞춰져 있다.
# 자료가 없으면 비어 있으므로, 이를 쓰는 기법은 없을 때 빈 Plan()을 돌려줘야 한다.
OTHER: dict = {}


def strat(sid, name, family, src, tf=1, desc=""):
    def deco(fn):
        REG.append(dict(id=sid, name=name, family=family, src=src, tf=tf, fn=fn, desc=desc))
        return fn

    return deco


# ------------------------------------------------------------ helpers
def shf(a, k=1):
    a = np.asarray(a, float)
    out = np.full(len(a), np.nan)
    if k < len(a):
        out[k:] = a[:-k]
    return out


def shb(a, k=1):
    a = np.asarray(a, bool)
    out = np.zeros(len(a), bool)
    if k < len(a):
        out[k:] = a[:-k]
    return out


def xup(a, b):
    a = np.asarray(a, float)
    b = np.asarray(b, float) if not np.isscalar(b) else np.full(len(a), float(b))
    return (a > b) & (shf(a) <= shf(b))


def xdn(a, b):
    a = np.asarray(a, float)
    b = np.asarray(b, float) if not np.isscalar(b) else np.full(len(a), float(b))
    return (a < b) & (shf(a) >= shf(b))


def rmax(a, n):
    return pd.Series(np.asarray(a, float)).rolling(n).max().to_numpy()


def rmin(a, n):
    return pd.Series(np.asarray(a, float)).rolling(n).min().to_numpy()


def rmean(a, n):
    return pd.Series(np.asarray(a, float)).rolling(n).mean().to_numpy()


def N(s):
    return np.asarray(s, float)


def E(F, n):
    return F.ind(("ema", n), lambda: N(ema(F.C, n)))


def S(F, n):
    return F.ind(("sma", n), lambda: N(sma(F.C, n)))


def A(F, n=14):
    return F.ind(("atr", n), lambda: N(atr(F.df, n)))


def R(F, n=14):
    return F.ind(("rsi", n), lambda: N(rsi(F.C, n)))


def VW(F):
    v, sd = F.ind("vwap", lambda: session_vwap(F))
    return N(v), N(sd)


def VMA(F, n=20):
    """직전 n봉 평균 거래량 (현재 봉 제외)."""
    return F.ind(("vma", n), lambda: shf(rmean(F.v, n)))


def MACD(F, a=12, b=26, c=9):
    return F.ind(("macd", a, b, c), lambda: tuple(N(x) for x in macd(F.C, a, b, c)))


def BB(F, n=20, k=2.0):
    return F.ind(("bb", n, k), lambda: tuple(N(x) for x in bbands(F.C, n, k)))


def ST(F, n=10, m=3.0):
    return F.ind(("st", n, m), lambda: tuple(N(x) for x in supertrend(F.df, n, m)))


def STO(F, k=14, sm=3, d=3):
    return F.ind(("sto", k, sm, d), lambda: tuple(N(x) for x in stoch(F.df, k, sm, d)))


def SRSI(F):
    return F.ind("srsi", lambda: tuple(N(x) for x in stoch_rsi(F.C)))


def ADX(F, n=14):
    return F.ind(("adx", n), lambda: tuple(N(x) for x in adx(F.df, n)))


def bso(F):
    return F.ind("bso", lambda: (F.tod // F.n).astype(int))


def dcum(F, arr, how="max"):
    s = pd.Series(np.asarray(arr, float)).groupby(F.day)
    return (s.cummax() if how == "max" else s.cummin()).to_numpy()


def HOD(F):
    return F.ind("hod", lambda: dcum(F, F.h, "max"))


def LOD(F):
    return F.ind("lod", lambda: dcum(F, F.l, "min"))


def first_per_day(F, cond):
    c = np.asarray(cond, bool)
    cs = pd.Series(c.astype(int)).groupby(F.day).cumsum().to_numpy()
    return c & (cs == 1)


def first_n_per_day(F, cond, n):
    c = np.asarray(cond, bool)
    cs = pd.Series(c.astype(int)).groupby(F.day).cumsum().to_numpy()
    return c & (cs <= n)


def opening_range(F, minutes):
    """(orh, orl): 개장 후 minutes분 구간의 고가/저가. 구간이 끝난 뒤의 봉에서만 값이 있다."""

    def calc():
        inside = F.tod < minutes
        h = pd.Series(np.where(inside, F.h, np.nan)).groupby(F.day).transform("max").to_numpy()
        l = pd.Series(np.where(inside, F.l, np.nan)).groupby(F.day).transform("min").to_numpy()
        done = (F.tod + F.n) > minutes  # 이 봉이 끝날 때 구간이 이미 지났는가
        ok = (F.tod >= minutes) & done
        return np.where(ok, h, np.nan), np.where(ok, l, np.nan)

    return F.ind(("or", minutes), calc)


def body(F):
    return F.c - F.o


def rng(F):
    return np.maximum(F.h - F.l, 1e-9)


def build(F, long=None, short=None, stop="swing5", rr=2.0, target_pct=None, target=None, max_hold=0,
          buf_atr=0.0, tag="", stop_arr=None):
    """bool 배열을 Sig 목록으로 바꾼다.

    stop: 'swingN'(최근 N봉 저/고가), 'atrK'(종가 -/+ K*ATR), 'pctP'(진입가 대비 P%), 'bar'(신호 봉 저/고가),
          또는 stop_arr=(롱 손절 배열, 숏 손절 배열)
    target: (롱 목표 배열, 숏 목표 배열) 또는 rr / target_pct
    """
    out = []
    a = A(F)
    for side, cond in ((1, long), (-1, short)):
        if cond is None:
            continue
        idx = np.flatnonzero(np.asarray(cond, bool))
        if not len(idx):
            continue
        sv = None
        sp = np.nan
        if stop_arr is not None:
            sv = np.asarray(stop_arr[0] if side == 1 else stop_arr[1], float)
        elif stop.startswith("swing"):
            n = int(stop[5:])
            # 그날 봉만으로 계산한다. 날짜를 넘겨 계산하면 개장 직후의 손절가가 전날 봉(밤사이 갭 건너편)에 걸린다.
            ser = pd.Series(np.asarray(F.l if side == 1 else F.h, float)).groupby(np.asarray(F.day))
            roll = ser.rolling(n, min_periods=1)
            sv = (roll.min() if side == 1 else roll.max()).reset_index(level=0, drop=True).sort_index().to_numpy()
        elif stop.startswith("atr"):
            sv = F.c - side * float(stop[3:]) * a
        elif stop == "bar":
            sv = F.l if side == 1 else F.h
        elif stop.startswith("pct"):
            sp = float(stop[3:]) / 100.0
        tv = None
        if target is not None:
            tv = np.asarray(target[0] if side == 1 else target[1], float)
        for i in idx:
            s = Sig(i=int(i), side=side, max_hold=max_hold, tag=tag)
            if sv is not None:
                st = sv[i]
                if buf_atr and not np.isnan(a[i]):
                    st = st - side * buf_atr * a[i]
                if np.isnan(st):
                    continue
                s.stop = float(st)
            elif not np.isnan(sp):
                s.stop_pct = sp
            if tv is not None and not np.isnan(tv[i]):
                s.target = float(tv[i])
            elif target_pct is not None:
                s.target_pct = target_pct / 100.0
            elif rr:
                s.rr = rr
            out.append(s)
    return out


# ============================================================ 1. 시가 범위 돌파 (ORB)
def _orb(F, minutes, stop="mid", rr=2.0, last_tod=120, once=True):
    orh, orl = opening_range(F, minutes)
    mid = (orh + orl) / 2
    L = (F.c > orh) & (shf(F.c) <= orh) | ((F.c > orh) & (F.tod == minutes))
    Sx = (F.c < orl) & (shf(F.c) >= orl) | ((F.c < orl) & (F.tod == minutes))
    L &= F.tod <= last_tod
    Sx &= F.tod <= last_tod
    if once:
        L, Sx = first_per_day(F, L), first_per_day(F, Sx)
    st = (mid, mid) if stop == "mid" else (orl, orh)
    return Plan(build(F, L, Sx, stop_arr=st, rr=rr, tag=f"orb{minutes}"), cutoff_tod=last_tod)


@strat("orb1", "1분 시가 범위 돌파", "시가 범위 돌파", "Bear Bull Traders(Aziz), r/Daytrading", 1,
       "첫 1분봉 고가/저가를 종가로 돌파하면 진입, 손절=범위 중간, 익절=2R, 11:30까지")
def orb1(F):
    return _orb(F, 1)


@strat("orb5", "5분 시가 범위 돌파", "시가 범위 돌파", "Bear Bull Traders(Aziz), Umar Ashraf, r/Daytrading", 1,
       "첫 5분 고가/저가를 1분봉 종가로 돌파하면 진입, 손절=범위 중간, 익절=2R, 11:30까지")
def orb5(F):
    return _orb(F, 5)


@strat("orb15", "15분 시가 범위 돌파", "시가 범위 돌파", "Bear Bull Traders(Aziz), Toby Crabel 계열", 1,
       "첫 15분 고가/저가 돌파, 손절=범위 중간, 익절=2R, 11:30까지")
def orb15(F):
    return _orb(F, 15)


@strat("orb30", "30분 시가 범위 돌파", "시가 범위 돌파", "포럼 공통(First 30-min breakout)", 1,
       "첫 30분 고가/저가 돌파, 손절=범위 중간, 익절=2R, 12:30까지")
def orb30(F):
    return _orb(F, 30, last_tod=180)


@strat("orb5_opp_1r", "5분 ORB (반대편 손절, 1R)", "시가 범위 돌파", "r/Daytrading 변형", 1,
       "첫 5분 범위 돌파, 손절=범위 반대편, 익절=1R")
def orb5_opp(F):
    return _orb(F, 5, stop="opp", rr=1.0)


@strat("orb5_zarattini", "5분 ORB (첫 봉 방향, 종가 청산)", "시가 범위 돌파", "Zarattini·Barbon·Aziz 논문", 1,
       "첫 5분봉이 양봉이면 그 고가 돌파 시 매수만, 음봉이면 저가 이탈 시 매도만. 손절=일봉 ATR14의 10%, 장 마감 청산")
def orb5_z(F):
    orh, orl = opening_range(F, 5)
    first_o = pd.Series(np.where(F.tod == 0, F.o, np.nan)).groupby(F.day).transform("max").to_numpy()
    last_in = pd.Series(np.where(F.tod == 4, F.c, np.nan)).groupby(F.day).transform("max").to_numpy()
    bull, bear = last_in > first_o, last_in < first_o
    L = first_per_day(F, (F.h > orh) & bull & (F.tod >= 5))
    Sx = first_per_day(F, (F.l < orl) & bear & (F.tod >= 5))
    d = 0.10 * F.ctx["datr"]
    d = np.where(np.isnan(d), 0.01 * F.c, d)
    return Plan(build(F, L, Sx, stop_arr=(F.c - d, F.c + d), rr=0, tag="orbz"))


@strat("orb5_retest", "5분 ORB 돌파 후 되돌림(리테스트)", "시가 범위 돌파", "r/Daytrading 'break and retest'", 1,
       "5분 범위를 돌파한 뒤 범위 상단으로 되돌아와 지지(저가가 상단 0.15% 이내, 종가는 상단 위 양봉)되면 매수. 손절=되돌림 저가, 2R")
def orb5_retest(F):
    orh, orl = opening_range(F, 5)
    broke_up = dcum(F, np.where(F.c > orh, 1.0, 0.0)) > 0
    broke_dn = dcum(F, np.where(F.c < orl, 1.0, 0.0)) > 0
    L = shb(broke_up) & (F.l <= orh * 1.0015) & (F.c > orh) & (F.c > F.o)
    Sx = shb(broke_dn) & (F.h >= orl * 0.9985) & (F.c < orl) & (F.c < F.o)
    L, Sx = first_n_per_day(F, L & (F.tod <= 150), 2), first_n_per_day(F, Sx & (F.tod <= 150), 2)
    return Plan(build(F, L, Sx, stop="swing3", rr=2.0, buf_atr=0.1, tag="retest"), cutoff_tod=150)


@strat("ib60", "첫 1시간 범위(Initial Balance) 돌파", "시가 범위 돌파", "futures.io·마켓 프로파일", 1,
       "첫 60분 고가/저가 돌파 시 진입, 손절=범위 중간, 익절=범위 폭만큼")
def ib60(F):
    orh, orl = opening_range(F, 60)
    mid, w = (orh + orl) / 2, orh - orl
    L = first_per_day(F, (F.c > orh) & (F.tod >= 60))
    Sx = first_per_day(F, (F.c < orl) & (F.tod >= 60))
    return Plan(build(F, L, Sx, stop_arr=(mid, mid), target=(orh + w, orl - w), tag="ib"))


@strat("first15_dir", "첫 15분봉 방향 추종", "시가 범위 돌파", "Thomas Wade·Hougaard 계열, 국내 '첫 15분봉'", 1,
       "09:45에 첫 15분봉이 양봉이면 매수, 음봉이면 매도. 손절=첫 15분 저가/고가, 익절=1.5R, 최대 90분")
def first15(F):
    orh, orl = opening_range(F, 15)
    o0 = pd.Series(np.where(F.tod == 0, F.o, np.nan)).groupby(F.day).transform("max").to_numpy()
    at = F.tod == 14
    hh = dcum(F, F.h)
    ll = dcum(F, F.l, "min")
    L, Sx = at & (F.c > o0), at & (F.c < o0)
    return Plan(build(F, L, Sx, stop_arr=(ll, hh), rr=1.5, max_hold=90, tag="f15"))


# ============================================================ 2. VWAP
@strat("vwap_cross", "VWAP 돌파 추종", "VWAP", "r/Daytrading, 국내 'VWAP 위에서만 매수'", 1,
       "종가가 VWAP을 상향 돌파(직전 5봉은 아래)하면 매수, 반대는 매도. 손절=최근 5봉 저/고가, 2R")
def vwap_cross(F):
    vw, _ = VW(F)
    below5 = rmax(shf(F.c - vw), 5) < 0
    above5 = rmin(shf(F.c - vw), 5) > 0
    L = (F.c > vw) & below5 & (bso(F) >= 5)
    Sx = (F.c < vw) & above5 & (bso(F) >= 5)
    return Plan(build(F, L, Sx, stop="swing5", rr=2.0, buf_atr=0.1, tag="vwx"))


@strat("vwap_reclaim_vol", "VWAP 재탈환 + 거래량", "VWAP", "r/Daytrading 'VWAP reclaim'", 1,
       "VWAP 아래에 10봉 이상 있다가 거래량이 평균의 1.5배 이상인 양봉으로 VWAP 위 마감 시 매수(반대 대칭)")
def vwap_reclaim(F):
    vw, _ = VW(F)
    below = rmax(shf(F.c - vw), 10) < 0
    above = rmin(shf(F.c - vw), 10) > 0
    vol = F.v > 1.5 * VMA(F)
    L = (F.c > vw) & below & vol & (F.c > F.o) & (bso(F) >= 10)
    Sx = (F.c < vw) & above & vol & (F.c < F.o) & (bso(F) >= 10)
    return Plan(build(F, L, Sx, stop="swing5", rr=2.0, buf_atr=0.1, tag="vwr"))


@strat("vwap_pullback", "추세 중 VWAP 눌림목", "VWAP", "Brian Shannon, Bear Bull Traders, SMB 'VWAP bounce'", 1,
       "직전 15봉 종가가 모두 VWAP 위이고 9EMA>20EMA일 때 저가가 VWAP 0.1% 이내로 닿고 양봉 마감하면 매수(반대 대칭). 손절=신호 봉 저가-0.2ATR, 2R")
def vwap_pullback(F):
    vw, _ = VW(F)
    e9, e20 = E(F, 9), E(F, 20)
    up = (rmin(shf(F.c - vw), 15) > 0) & (e9 > e20)
    dn = (rmax(shf(F.c - vw), 15) < 0) & (e9 < e20)
    L = up & (F.l <= vw * 1.001) & (F.c > vw) & (F.c > F.o) & (bso(F) >= 15)
    Sx = dn & (F.h >= vw * 0.999) & (F.c < vw) & (F.c < F.o) & (bso(F) >= 15)
    return Plan(build(F, L, Sx, stop="bar", rr=2.0, buf_atr=0.2, tag="vwpb"), cooldown=5)


@strat("vwap_2sd_fade", "VWAP ±2σ 밴드 되돌림", "VWAP", "r/Daytrading 'VWAP band fade'", 1,
       "종가가 VWAP-2σ 아래로 나갔다가 다시 밴드 안으로 들어오면 매수, 목표=VWAP, 손절=최근 5봉 저가-0.2ATR (반대 대칭)")
def vwap_2sd(F):
    vw, sd = VW(F)
    lo, hi = vw - 2 * sd, vw + 2 * sd
    ok = (bso(F) >= 20) & (sd > 0)
    L = ok & (F.c > lo) & (shf(F.c) < shf(lo))
    Sx = ok & (F.c < hi) & (shf(F.c) > shf(hi))
    return Plan(build(F, L, Sx, stop="swing5", rr=0, target=(vw, vw), buf_atr=0.2, tag="vw2"), cooldown=5)


@strat("vwap_ema9_cross", "9EMA·VWAP 교차 (Fashionably Late)", "VWAP", "SMB Capital 'Fashionably Late Scalp'", 1,
       "9EMA가 VWAP을 상향 교차하면 매수. 목표=교차가 + (교차가-당일 저가), 손절=그 거리의 1/3 (반대 대칭)")
def vwap_ema9(F):
    vw, _ = VW(F)
    e9 = E(F, 9)
    lod, hod = LOD(F), HOD(F)
    L = xup(e9, vw) & (bso(F) >= 10)
    Sx = xdn(e9, vw) & (bso(F) >= 10)
    dL, dS = F.c - lod, hod - F.c
    return Plan(build(F, L, Sx, stop_arr=(F.c - dL / 3, F.c + dS / 3), rr=3.0, tag="fl"), cooldown=5)


@strat("vwap_reject", "VWAP 저항 확인 매도/지지 확인 매수", "VWAP", "Bear Bull Traders 'VWAP false breakout'", 1,
       "VWAP 아래 추세에서 고가가 VWAP을 넘었다가 종가가 다시 아래로 마감(윗꼬리)하면 매도, 반대는 매수. 손절=신호 봉 고/저가, 2R")
def vwap_reject(F):
    vw, _ = VW(F)
    dn = rmax(shf(F.c - vw), 10) < 0
    up = rmin(shf(F.c - vw), 10) > 0
    Sx = dn & (F.h > vw) & (F.c < vw) & (bso(F) >= 10)
    L = up & (F.l < vw) & (F.c > vw) & (bso(F) >= 10)
    return Plan(build(F, L, Sx, stop="bar", rr=2.0, buf_atr=0.1, tag="vwrej"), cooldown=5)


# ============================================================ 3. 이동평균
def _ma_cross(F, fa, sl, kind="ema", filt=None):
    a = E(F, fa) if kind == "ema" else S(F, fa)
    b = E(F, sl) if kind == "ema" else S(F, sl)
    L, Sx = xup(a, b), xdn(a, b)
    if filt == "vwap":
        vw, _ = VW(F)
        L &= F.c > vw
        Sx &= F.c < vw
    return Plan(build(F, L, Sx, stop="swing10", rr=0, buf_atr=0.2, tag=f"x{fa}/{sl}"),
                exit_long=xdn(a, b), exit_short=xup(a, b), reverse=True)


@strat("ema5_13", "EMA 5/13 교차", "이동평균", "유튜브 스캘핑 공통", 1, "골든크로스 매수·데드크로스 매도(상시 보유·반전), 손절=최근 10봉 저/고가")
def ema5_13(F):
    return _ma_cross(F, 5, 13)


@strat("ema9_20", "EMA 9/20 교차", "이동평균", "Warrior Trading·Bear Bull Traders 계열", 1, "9EMA가 20EMA를 교차하면 진입·반대 교차에 반전")
def ema9_20(F):
    return _ma_cross(F, 9, 20)


@strat("ema8_21", "EMA 8/21 교차", "이동평균", "r/Daytrading, TradingView", 1, "8EMA/21EMA 교차 진입·반대 교차에 반전")
def ema8_21(F):
    return _ma_cross(F, 8, 21)


@strat("ema20_50", "EMA 20/50 교차", "이동평균", "유튜브 공통", 1, "20EMA/50EMA 교차 진입·반대 교차에 반전")
def ema20_50(F):
    return _ma_cross(F, 20, 50)


@strat("ema9_20_vwap", "EMA 9/20 교차 + VWAP 필터", "이동평균", "r/Daytrading 'EMA cross with VWAP'", 1,
       "9/20 EMA 교차 중 VWAP 위에서만 매수, 아래에서만 매도")
def ema9_20_vwap(F):
    return _ma_cross(F, 9, 20, filt="vwap")


@strat("sma5_20_kr", "5/20 이평 골든·데드크로스", "이동평균", "국내 유튜브·블로그 공통", 1,
       "5분선이 20분선을 상향 돌파하면 매수, 하향 돌파하면 청산·매도(반전)")
def sma5_20(F):
    return _ma_cross(F, 5, 20, kind="sma")


@strat("sma5_20_3m", "3분봉 5/20 이평 교차", "이동평균", "국내 유튜브 '3분봉 매매'", 3,
       "3분봉에서 5이평/20이평 교차 진입·반대 교차에 반전")
def sma5_20_3m(F):
    return _ma_cross(F, 5, 20, kind="sma")


@strat("ema9_20_5m", "5분봉 EMA 9/20 교차", "이동평균", "Bear Bull Traders, Ross Cameron(5분봉)", 5,
       "5분봉에서 9EMA/20EMA 교차 진입·반대 교차에 반전")
def ema9_20_5m(F):
    return _ma_cross(F, 9, 20)


@strat("ma20_support_kr", "정배열 20이평 눌림목", "이동평균", "국내 유튜브 '20이평 지지 매매·눌림목'", 1,
       "5>20>60 이평 정배열에서 저가가 20이평에 닿고 종가가 그 위 양봉이면 매수(역배열은 대칭 매도). 청산=종가가 20이평 이탈, 손절=60이평")
def ma20_support(F):
    s5, s20, s60 = S(F, 5), S(F, 20), S(F, 60)
    up, dn = (s5 > s20) & (s20 > s60), (s5 < s20) & (s20 < s60)
    L = up & (F.l <= s20) & (F.c > s20) & (F.c > F.o)
    Sx = dn & (F.h >= s20) & (F.c < s20) & (F.c < F.o)
    return Plan(build(F, L, Sx, stop_arr=(s60, s60), rr=2.0, tag="ma20"),
                exit_long=F.c < s20, exit_short=F.c > s20, cooldown=3)


@strat("ema9_pullback", "9EMA 눌림 후 첫 신고가 봉", "이동평균", "Ross Cameron 'micro pullback', Aziz 'MA trend'", 1,
       "9EMA>20EMA·종가>VWAP에서 1~3봉 눌림(고가 하락) 뒤 직전 봉 고가를 넘는 양봉이 나오면 매수. 손절=눌림 저가, 2R (반대 대칭)")
def ema9_pullback(F):
    vw, _ = VW(F)
    e9, e20 = E(F, 9), E(F, 20)
    up = (e9 > e20) & (F.c > vw)
    dn = (e9 < e20) & (F.c < vw)
    pb_dn = shf(F.h) < shf(F.h, 2)  # 직전 봉이 고가를 낮춤 = 눌림
    pb_up = shf(F.l) > shf(F.l, 2)
    L = up & pb_dn & (F.h > shf(F.h)) & (F.c > F.o) & (shf(F.l) <= shf(e9) * 1.002) & (bso(F) >= 3)
    Sx = dn & pb_up & (F.l < shf(F.l)) & (F.c < F.o) & (shf(F.h) >= shf(e9) * 0.998) & (bso(F) >= 3)
    return Plan(build(F, L, Sx, stop="swing3", rr=2.0, buf_atr=0.1, tag="mpb"), cooldown=3)


@strat("holy_grail", "Holy Grail (ADX>30 + 20EMA 눌림)", "이동평균", "Linda Raschke 'Street Smarts'", 5,
       "5분봉 ADX(14)>30인 추세에서 20EMA에 닿은 봉의 고가를 다음 봉이 넘으면 매수. 손절=최근 5봉 저가, 목표=직전 고점(2R로 대체)")
def holy_grail(F):
    ad, pdi, mdi = ADX(F)
    e20 = E(F, 20)
    touchL = (shf(F.l) <= shf(e20)) & (shf(F.c) >= shf(e20) * 0.998)
    touchS = (shf(F.h) >= shf(e20)) & (shf(F.c) <= shf(e20) * 1.002)
    L = (shf(ad) > 30) & (shf(pdi) > shf(mdi)) & touchL & (F.c > shf(F.h))
    Sx = (shf(ad) > 30) & (shf(mdi) > shf(pdi)) & touchS & (F.c < shf(F.l))
    return Plan(build(F, L, Sx, stop="swing5", rr=2.0, tag="hg"))


@strat("ema_ribbon_stoch", "EMA 50/100/150 + 스토캐스틱", "이동평균", "The Secret Mindset '1분 스캘핑'", 1,
       "EMA50>100>150 정렬, 가격이 EMA50~EMA150 사이로 눌린 뒤 Stoch(5,3,3)이 20 아래에서 상향 교차하면 매수. 손절=EMA150, 1.5R (반대 대칭)")
def ema_ribbon_stoch(F):
    e50, e100, e150 = E(F, 50), E(F, 100), E(F, 150)
    k, d = STO(F, 5, 3, 3)
    L = (e50 > e100) & (e100 > e150) & (F.l <= e50) & (F.c > e150) & xup(k, d) & (shf(k) < 20)
    Sx = (e50 < e100) & (e100 < e150) & (F.h >= e50) & (F.c < e150) & xdn(k, d) & (shf(k) > 80)
    return Plan(build(F, L, Sx, stop_arr=(e150, e150), rr=1.5, buf_atr=0.2, tag="rib"))


# ============================================================ 4. 오실레이터·밴드
@strat("rsi14_rev", "RSI(14) 30/70 반전", "오실레이터", "국내외 유튜브 공통", 1,
       "RSI가 30 아래에서 30 위로 올라오면 매수, 70 위에서 70 아래로 내려오면 매도. 손절=1.5ATR, 1.5R")
def rsi14_rev(F):
    r = R(F, 14)
    return Plan(build(F, xup(r, 30), xdn(r, 70), stop="atr1.5", rr=1.5, tag="rsi"))


@strat("rsi2_connors", "RSI(2) 눌림목 (Connors)", "오실레이터", "Larry Connors RSI-2", 5,
       "5분봉 종가>200SMA이고 RSI(2)<10이면 매수, 종가가 5SMA 위로 올라오면 청산 (반대 대칭). 손절=2ATR")
def rsi2(F):
    r2, s200, s5 = R(F, 2), S(F, 200), S(F, 5)
    L, Sx = (F.c > s200) & (r2 < 10), (F.c < s200) & (r2 > 90)
    return Plan(build(F, L, Sx, stop="atr2", rr=0, tag="rsi2"), exit_long=F.c > s5, exit_short=F.c < s5)


@strat("rsi2_1m", "1분봉 RSI(2) 눌림목", "오실레이터", "Larry Connors RSI-2 (1분봉 적용)", 1,
       "종가>200EMA이고 RSI(2)<5이면 매수, 종가가 5SMA 위면 청산 (반대 대칭). 손절=2ATR")
def rsi2_1m(F):
    r2, e200, s5 = R(F, 2), E(F, 200), S(F, 5)
    L, Sx = (F.c > e200) & (r2 < 5), (F.c < e200) & (r2 > 95)
    return Plan(build(F, L, Sx, stop="atr2", rr=0, tag="rsi2"), exit_long=F.c > s5, exit_short=F.c < s5, cooldown=3)


@strat("bb_rsi_rev", "볼린저밴드 이탈 + RSI 반전", "오실레이터", "Trading Rush, 국내 '볼밴 하단 매수'", 1,
       "종가가 BB(20,2) 하단 아래이고 RSI(14)<30이면 매수, 목표=중심선(20SMA), 손절=1.5ATR (상단·RSI>70은 매도)")
def bb_rsi(F):
    m, u, l = BB(F)
    r = R(F)
    L, Sx = (F.c < l) & (r < 30), (F.c > u) & (r > 70)
    return Plan(build(F, L, Sx, stop="atr1.5", rr=0, target=(m, m), tag="bbr"),
                exit_long=F.c >= m, exit_short=F.c <= m, cooldown=3)


@strat("bb_reentry", "볼린저밴드 재진입", "오실레이터", "국내 유튜브 '볼린저밴드 단타'", 1,
       "종가가 하단 밖에서 밴드 안으로 다시 들어오는 양봉이면 매수, 목표=중심선, 손절=최근 3봉 저가 (반대 대칭)")
def bb_reentry(F):
    m, u, l = BB(F)
    L = (shf(F.c) < shf(l)) & (F.c > l) & (F.c > F.o)
    Sx = (shf(F.c) > shf(u)) & (F.c < u) & (F.c < F.o)
    return Plan(build(F, L, Sx, stop="swing3", rr=0, target=(m, m), buf_atr=0.1, tag="bbre"),
                exit_long=F.c >= m, exit_short=F.c <= m, cooldown=3)


@strat("bb_squeeze_break", "볼린저밴드 수축 후 돌파", "오실레이터", "John Bollinger squeeze, 유튜브 공통", 1,
       "밴드 폭이 최근 120봉 최저 수준(하위 10%)으로 좁아진 뒤 종가가 상단을 돌파하면 매수(하단 이탈은 매도). 손절=중심선, 2R")
def bb_squeeze(F):
    m, u, l = BB(F)
    bw = (u - l) / m
    tight = shf(bw) <= pd.Series(shf(bw)).rolling(120).quantile(0.10).to_numpy()
    recent_tight = rmax(np.where(tight, 1.0, 0.0), 10) > 0
    L, Sx = recent_tight & xup(F.c, u), recent_tight & xdn(F.c, l)
    return Plan(build(F, L, Sx, stop_arr=(m, m), rr=2.0, tag="bbsq"), cooldown=5)


@strat("bb_walk", "볼린저밴드 상단 돌파 추종", "오실레이터", "국내 '밴드 타기', 해외 'band walk'", 1,
       "종가가 상단을 돌파하고 거래량이 평균의 1.5배 이상이면 매수, 종가가 중심선 아래로 내려오면 청산 (반대 대칭)")
def bb_walk(F):
    m, u, l = BB(F)
    vol = F.v > 1.5 * VMA(F)
    L, Sx = xup(F.c, u) & vol, xdn(F.c, l) & vol
    return Plan(build(F, L, Sx, stop_arr=(m, m), rr=0, tag="bbw"), exit_long=F.c < m, exit_short=F.c > m, cooldown=3)


def _stoch_plan(F, k, sm, d, filt=True):
    K, D = STO(F, k, sm, d)
    e200 = E(F, 200)
    L = xup(K, D) & (shf(K) < 20)
    Sx = xdn(K, D) & (shf(K) > 80)
    if filt:
        L &= F.c > e200
        Sx &= F.c < e200
    return Plan(build(F, L, Sx, stop="swing5", rr=1.5, buf_atr=0.1, tag="sto"), cooldown=3)


@strat("stoch_14_3_3", "스토캐스틱(14,3,3) 과매도 교차 + 200EMA", "오실레이터", "Trading Rush 계열", 1,
       "200EMA 위에서 %K가 20 아래에서 %D를 상향 교차하면 매수(아래에서는 80 위 하향 교차 매도). 손절=최근 5봉 저가, 1.5R")
def stoch1433(F):
    return _stoch_plan(F, 14, 3, 3)


@strat("stoch_5_3_3_kr", "스토캐스틱 슬로우(5,3,3) 교차", "오실레이터", "국내 유튜브 '스토캐스틱 단타'", 1,
       "%K가 20 아래에서 %D를 상향 교차하면 매수, 80 위 하향 교차는 매도 (추세 필터 없음). 손절=최근 5봉 저가, 1.5R")
def stoch533(F):
    return _stoch_plan(F, 5, 3, 3, filt=False)


@strat("stochrsi_ema200", "Stoch RSI + 200EMA", "오실레이터", "유튜브 스캘핑 공통", 1,
       "200EMA 위에서 StochRSI %K가 20 아래에서 %D를 상향 교차하면 매수(반대 대칭). 손절=1.5ATR, 1.5R")
def stochrsi(F):
    K, D = SRSI(F)
    e200 = E(F, 200)
    L = (F.c > e200) & xup(K, D) & (shf(K) < 20)
    Sx = (F.c < e200) & xdn(K, D) & (shf(K) > 80)
    return Plan(build(F, L, Sx, stop="atr1.5", rr=1.5, tag="srsi"), cooldown=3)


@strat("macd_200ema", "MACD 교차 + 200EMA", "오실레이터", "Trading Rush 'MACD 전략 100회 테스트'", 1,
       "가격>200EMA이고 MACD선이 0 아래에서 시그널을 상향 교차하면 매수(반대 대칭). 손절=최근 10봉 저가, 1.5R")
def macd200(F):
    m, sg, _ = MACD(F)
    e200 = E(F, 200)
    L = (F.c > e200) & xup(m, sg) & (m < 0)
    Sx = (F.c < e200) & xdn(m, sg) & (m > 0)
    return Plan(build(F, L, Sx, stop="swing10", rr=1.5, buf_atr=0.1, tag="macd"))


@strat("macd_200ema_5m", "5분봉 MACD 교차 + 200EMA", "오실레이터", "Trading Rush (5분봉)", 5,
       "5분봉에서 위와 같은 규칙")
def macd200_5m(F):
    return macd200(F)


@strat("macd_cross", "MACD 시그널 교차(필터 없음)", "오실레이터", "국내 유튜브 'MACD 골든크로스'", 1,
       "MACD선이 시그널선을 상향 교차하면 매수, 하향 교차하면 매도(반전)")
def macd_cross(F):
    m, sg, _ = MACD(F)
    return Plan(build(F, xup(m, sg), xdn(m, sg), stop="swing10", rr=0, buf_atr=0.2, tag="macdx"),
                exit_long=xdn(m, sg), exit_short=xup(m, sg), reverse=True)


@strat("macd_zero", "MACD 0선 돌파", "오실레이터", "유튜브 공통", 1, "MACD선이 0선을 상향 돌파하면 매수, 하향 돌파하면 매도(반전)")
def macd_zero(F):
    m, _, _ = MACD(F)
    return Plan(build(F, xup(m, 0), xdn(m, 0), stop="swing10", rr=0, buf_atr=0.2, tag="macd0"),
                exit_long=xdn(m, 0), exit_short=xup(m, 0), reverse=True)


@strat("stoch_rsi_macd", "스토캐스틱 + RSI + MACD", "오실레이터", "Trading Rush '3지표 전략'", 5,
       "Stoch(14,3,3)이 최근 과매도(<20)를 찍었고, RSI(14)>50이며, MACD가 시그널을 상향 교차하면 매수(반대 대칭). 손절=최근 스윙 저가, 1.5R")
def stoch_rsi_macd(F):
    K, D = STO(F, 14, 3, 3)
    r = R(F)
    m, sg, _ = MACD(F)
    was_os = rmin(K, 10) < 20
    was_ob = rmax(K, 10) > 80
    L = was_os & (r > 50) & xup(m, sg) & (K < 80)
    Sx = was_ob & (r < 50) & xdn(m, sg) & (K > 20)
    return Plan(build(F, L, Sx, stop="swing10", rr=1.5, buf_atr=0.1, tag="srm"))


@strat("cci_100", "CCI ±100 복귀", "오실레이터", "국내외 유튜브 공통", 1, "CCI(20)가 -100을 상향 돌파하면 매수, +100을 하향 돌파하면 매도. 손절=1.5ATR, 1.5R")
def cci100(F):
    c = F.ind("cci", lambda: N(cci(F.df, 20)))
    return Plan(build(F, xup(c, -100), xdn(c, 100), stop="atr1.5", rr=1.5, tag="cci"), cooldown=3)


@strat("willr_rev", "Williams %R 과매도 탈출", "오실레이터", "유튜브 공통", 1, "%R(14)가 -80을 상향 돌파하면 매수, -20을 하향 돌파하면 매도. 손절=1.5ATR, 1.5R")
def willr_rev(F):
    w = F.ind("willr", lambda: N(willr(F.df, 14)))
    return Plan(build(F, xup(w, -80), xdn(w, -20), stop="atr1.5", rr=1.5, tag="wr"), cooldown=3)


@strat("adx_di", "ADX>25 + DI 교차", "오실레이터", "유튜브 공통(DMI)", 5, "5분봉 ADX>25에서 +DI가 -DI를 상향 교차하면 매수(반대 대칭). 손절=2ATR, 2R")
def adx_di(F):
    ad, p, m = ADX(F)
    return Plan(build(F, xup(p, m) & (ad > 25), xdn(p, m) & (ad > 25), stop="atr2", rr=2.0, tag="dmi"))


@strat("envelope_kr", "엔벨로프 하단 매수", "오실레이터", "국내 유튜브 '엔벨로프 매매'", 1,
       "20이평 엔벨로프 하단(-k%) 터치 시 매수, 중심선에서 청산. k는 최근 20일 1분봉 종가 이격의 95퍼센타일로 정함(분봉용 고정값이 출처에 없어 대체)")
def envelope(F):
    s20 = S(F, 20)
    dev = F.c / s20 - 1
    k = pd.Series(np.abs(dev)).rolling(390 * 5, min_periods=390).quantile(0.95).shift(1).to_numpy()
    L, Sx = dev < -k, dev > k
    return Plan(build(F, L, Sx, stop="atr2", rr=0, target=(s20, s20), tag="env"),
                exit_long=F.c >= s20, exit_short=F.c <= s20, cooldown=5)


# ============================================================ 5. 추세 추종 지표 (TradingView 인기 스크립트)
def _flip(F, d, line=None, tag="flip", filt=None, tf_exit=True):
    d = np.asarray(d, float)
    L, Sx = (d > 0) & (shf(d) < 0), (d < 0) & (shf(d) > 0)
    if filt is not None:
        L &= F.c > filt
        Sx &= F.c < filt
    kw = dict(stop_arr=(line, line)) if line is not None else dict(stop="swing10", buf_atr=0.2)
    return Plan(build(F, L, Sx, rr=0, tag=tag, **kw), exit_long=d < 0, exit_short=d > 0, reverse=filt is None,
                trail_long=line, trail_short=line)


@strat("supertrend", "SuperTrend(10,3) 반전", "추세 지표", "TradingView 인기 지표", 1, "SuperTrend가 상승으로 바뀌면 매수, 하락으로 바뀌면 매도(반전). 손절=SuperTrend선")
def supertrend_s(F):
    line, d = ST(F)
    return _flip(F, d, line, "st")


@strat("supertrend_5m", "5분봉 SuperTrend(10,3)", "추세 지표", "TradingView 인기 지표", 5, "5분봉 SuperTrend 방향 전환에 진입(반전)")
def supertrend_5m(F):
    line, d = ST(F)
    return _flip(F, d, line, "st5")


@strat("supertrend_ema200", "SuperTrend + 200EMA", "추세 지표", "TradingLab 계열", 1, "200EMA 위에서 SuperTrend 상승 전환 시 매수(아래에서 하락 전환 시 매도). 청산=SuperTrend 반전")
def supertrend_ema(F):
    line, d = ST(F)
    return _flip(F, d, line, "ste", filt=E(F, 200))


@strat("triple_st", "트리플 SuperTrend + StochRSI + 200EMA", "추세 지표", "Trade Pro 'Triple SuperTrend' (흔히 TradeIQ로 잘못 알려짐)", 5,
       "5분봉. 가격>200EMA, SuperTrend (12,3)(11,2)(10,1) 중 2개 이상 상승, StochRSI %K가 20 아래에서 상향 교차 시 매수(반대 대칭). 손절=(11,2)선, 1.5R")
def triple_st(F):
    l1, d1 = ST(F, 12, 3.0)
    l2, d2 = ST(F, 11, 2.0)
    l3, d3 = ST(F, 10, 1.0)
    K, D = SRSI(F)
    e200 = E(F, 200)
    ups = (d1 > 0).astype(int) + (d2 > 0).astype(int) + (d3 > 0).astype(int)
    L = (F.c > e200) & (ups >= 2) & xup(K, D) & (shf(K) < 20)
    Sx = (F.c < e200) & (ups <= 1) & xdn(K, D) & (shf(K) > 80)
    return Plan(build(F, L, Sx, stop_arr=(np.where(d2 > 0, l2, F.c - 2 * A(F)), np.where(d2 < 0, l2, F.c + 2 * A(F))), rr=1.5, tag="3st"))


@strat("psar_flip", "Parabolic SAR 반전", "추세 지표", "유튜브 공통", 1, "PSAR(0.02,0.2)이 가격 아래로 바뀌면 매수, 위로 바뀌면 매도(반전)")
def psar_flip(F):
    line, d = F.ind("psar", lambda: tuple(N(x) for x in psar(F.df)))
    return _flip(F, d, line, "psar")


@strat("psar_ema_macd", "PSAR + 200EMA + MACD", "추세 지표", "Trading Rush 'PSAR 전략'", 5,
       "5분봉. 가격>200EMA, MACD>시그널에서 PSAR이 가격 아래로 전환되면 매수(반대 대칭). 손절=PSAR, 1R")
def psar_ema_macd(F):
    line, d = F.ind("psar", lambda: tuple(N(x) for x in psar(F.df)))
    m, sg, _ = MACD(F)
    e200 = E(F, 200)
    L = (d > 0) & (shf(d) < 0) & (F.c > e200) & (m > sg)
    Sx = (d < 0) & (shf(d) > 0) & (F.c < e200) & (m < sg)
    return Plan(build(F, L, Sx, stop_arr=(line, line), rr=1.0, tag="psm"))


@strat("ut_bot", "UT Bot Alerts (key 1, ATR 10)", "추세 지표", "TradingView 'UT Bot Alerts'", 1, "UT Bot 매수/매도 신호에 진입(반전). 손절=추적선")
def ut_bot_s(F):
    line, pos = F.ind("ut1", lambda: tuple(N(x) for x in ut_bot(F.df, 1.0, 10)))
    return _flip(F, pos, line, "ut")


@strat("ut_bot_2", "UT Bot Alerts (key 2, ATR 10)", "추세 지표", "TradingView 'UT Bot Alerts' 완만한 설정", 1, "UT Bot key=2 신호에 진입(반전)")
def ut_bot_2(F):
    line, pos = F.ind("ut2", lambda: tuple(N(x) for x in ut_bot(F.df, 2.0, 10)))
    return _flip(F, pos, line, "ut2")


@strat("ssl_ema200", "SSL 채널 + 200EMA", "추세 지표", "Trade Pro 'SSL 스캘핑'(단순화)", 1, "200EMA 위에서 SSL(10)이 상승 전환하면 매수(반대 대칭). 청산=SSL 반전, 손절=최근 10봉 저가")
def ssl_s(F):
    d = F.ind("ssl", lambda: N(ssl_channel(F.df, 10)))
    return _flip(F, d, None, "ssl", filt=E(F, 200))


@strat("squeeze_mom", "Squeeze Momentum (LazyBear)", "추세 지표", "TradingView 'Squeeze Momentum', John Carter TTM", 1,
       "스퀴즈(BB가 켈트너 안)가 풀리는 봉에서 모멘텀>0이면 매수, <0이면 매도. 청산=모멘텀 막대가 줄어들 때")
def squeeze(F):
    on, mom = F.ind("sqz", lambda: tuple(np.asarray(x) for x in squeeze_momentum(F.df)))
    on = np.asarray(on, bool)
    mom = np.asarray(mom, float)
    fire = shb(on) & ~on
    L, Sx = fire & (mom > 0), fire & (mom < 0)
    return Plan(build(F, L, Sx, stop="atr2", rr=0, tag="sqz"), exit_long=mom < shf(mom), exit_short=mom > shf(mom))


@strat("chandelier", "Chandelier Exit(22,3) 반전", "추세 지표", "TradingView 'Chandelier Exit'", 1, "Chandelier Exit 방향 전환에 진입(반전)")
def chand(F):
    ls, ss, d = F.ind("chand", lambda: tuple(N(x) for x in chandelier(F.df)))
    line = np.where(d > 0, ls, ss)
    return _flip(F, d, line, "ce")


@strat("hull_slope", "Hull MA(55) 기울기 전환", "추세 지표", "TradingView 'Hull Suite'", 1, "HMA(55)가 상승으로 돌면 매수, 하락으로 돌면 매도(반전)")
def hull(F):
    h = F.ind("hma55", lambda: N(hma(F.C, 55)))
    d = np.sign(h - shf(h, 2))
    return _flip(F, d, None, "hma")


@strat("wavetrend", "WaveTrend 과매도 교차", "추세 지표", "TradingView 'WaveTrend [LazyBear]'", 1,
       "WT1이 -53 아래에서 WT2를 상향 교차하면 매수, +53 위에서 하향 교차하면 매도. 손절=1.5ATR, 1.5R")
def wt(F):
    w1, w2 = F.ind("wt", lambda: tuple(N(x) for x in wavetrend(F.df)))
    return Plan(build(F, xup(w1, w2) & (w1 < -53), xdn(w1, w2) & (w1 > 53), stop="atr1.5", rr=1.5, tag="wt"), cooldown=3)


@strat("qqe", "QQE 교차", "추세 지표", "TradingView 'QQE'", 1, "평활 RSI가 QQE 추적선을 상향 교차하고 50 위면 매수(반대 대칭, 반전)")
def qqe_s(F):
    r, tl = F.ind("qqe", lambda: tuple(N(x) for x in qqe(F.C)))
    L, Sx = xup(r, tl) & (r > 50), xdn(r, tl) & (r < 50)
    return Plan(build(F, L, Sx, stop="swing10", rr=0, buf_atr=0.2, tag="qqe"), exit_long=xdn(r, tl), exit_short=xup(r, tl), reverse=True)


@strat("range_filter", "Range Filter(100,3) 방향 전환", "추세 지표", "TradingView 'Range Filter'", 1, "Range Filter가 상승으로 바뀌면 매수, 하락으로 바뀌면 매도(반전)")
def rf(F):
    f, d = F.ind("rf", lambda: tuple(N(x) for x in range_filter(F.C)))
    return _flip(F, d, None, "rf")


@strat("heikin_ema", "하이킨아시 + 21EMA", "추세 지표", "The Secret Mindset 계열", 1,
       "하이킨아시 봉이 아랫꼬리 없는 양봉으로 바뀌고 종가>21EMA면 매수, 하이킨아시가 음봉으로 바뀌면 청산(반대 대칭)")
def heikin(F):
    o, h, l, c = F.ind("ha", lambda: tuple(N(x) for x in heikin_ashi(F.df)))
    e21 = E(F, 21)
    green, red = c > o, c < o
    L = green & shb(red) & (np.abs(l - o) < 1e-9) & (F.c > e21)
    Sx = red & shb(green) & (np.abs(h - o) < 1e-9) & (F.c < e21)
    return Plan(build(F, L, Sx, stop="swing5", rr=0, buf_atr=0.2, tag="ha"), exit_long=red, exit_short=green)


@strat("ichimoku_tk", "일목균형표 전환선·기준선 교차", "추세 지표", "국내 유튜브 '일목균형표', Trading Rush", 5,
       "5분봉. 구름 위에서 전환선(9)이 기준선(26)을 상향 교차하면 매수(구름 아래 하향 교차는 매도). 손절=기준선, 2R")
def ichi_tk(F):
    t, k, a, b = F.ind("ichi", lambda: tuple(N(x) for x in ichimoku(F.df)))
    top, bot = np.fmax(a, b), np.fmin(a, b)
    return Plan(build(F, xup(t, k) & (F.c > top), xdn(t, k) & (F.c < bot), stop_arr=(k, k), rr=2.0, buf_atr=0.2, tag="tk"))


@strat("ichimoku_cloud", "일목균형표 구름 돌파", "추세 지표", "국내 유튜브 '구름대 돌파'", 5,
       "5분봉 종가가 구름 상단을 돌파하면 매수, 하단을 이탈하면 매도. 손절=구름 반대편, 2R")
def ichi_cloud(F):
    t, k, a, b = F.ind("ichi", lambda: tuple(N(x) for x in ichimoku(F.df)))
    top, bot = np.fmax(a, b), np.fmin(a, b)
    return Plan(build(F, xup(F.c, top), xdn(F.c, bot), stop_arr=(bot, top), rr=2.0, tag="cloud"))


@strat("donchian20", "돈치안(20) 돌파", "추세 지표", "터틀 계열, 유튜브 공통", 5, "5분봉 직전 20봉 최고가 돌파 시 매수(최저가 이탈 매도). 손절=2ATR, 청산=직전 10봉 최저가 이탈")
def donch(F):
    hi, lo = F.ind("don20", lambda: tuple(N(x) for x in donchian(F.df, 20)))
    hi10, lo10 = F.ind("don10", lambda: tuple(N(x) for x in donchian(F.df, 10)))
    return Plan(build(F, xup(F.c, hi), xdn(F.c, lo), stop="atr2", rr=0, tag="don"), exit_long=F.c < lo10, exit_short=F.c > hi10)


@strat("keltner_break", "켈트너 채널(20,1.5) 돌파", "추세 지표", "유튜브 공통", 1, "종가가 켈트너 상단을 돌파하면 매수, 중심선 이탈 시 청산(반대 대칭)")
def kelt(F):
    m, u, l = F.ind("kc", lambda: tuple(N(x) for x in keltner(F.df, 20, 1.5)))
    return Plan(build(F, xup(F.c, u), xdn(F.c, l), stop_arr=(m, m), rr=0, tag="kc"), exit_long=F.c < m, exit_short=F.c > m, cooldown=3)


# ============================================================ 6. 가격 행동·기준 가격
def _level_break(F, level_up, level_dn, tag, last_tod=375, once=True, vol_mult=0.0):
    L = (F.c > level_up) & (shf(F.c) <= level_up)
    Sx = (F.c < level_dn) & (shf(F.c) >= level_dn)
    if vol_mult:
        L &= F.v > vol_mult * VMA(F)
        Sx &= F.v > vol_mult * VMA(F)
    L &= bso(F) >= 1
    Sx &= bso(F) >= 1
    if once:
        L, Sx = first_per_day(F, L), first_per_day(F, Sx)
    return Plan(build(F, L, Sx, stop="swing5", rr=2.0, buf_atr=0.1, tag=tag), cutoff_tod=last_tod)


@strat("pmh_break", "프리장 고가/저가 돌파", "기준 가격", "Ross Cameron 'Gap and Go', 국내 '프리장 고점 돌파'", 1,
       "1분봉 종가가 프리장 고가를 처음 돌파하면 매수(프리장 저가 이탈은 매도). 손절=최근 5봉 저가, 2R")
def pmh(F):
    return _level_break(F, F.ctx["pmh"], F.ctx["pml"], "pm")


@strat("pdh_break", "전일 고가/저가 돌파", "기준 가격", "r/Daytrading, ICT 계열", 1, "종가가 전일 고가를 처음 돌파하면 매수(전일 저가 이탈은 매도). 손절=최근 5봉 저가, 2R")
def pdh(F):
    return _level_break(F, F.ctx["pdh"], F.ctx["pdl"], "pd")


@strat("red_to_green", "전일 종가 돌파 (Red to Green)", "기준 가격", "Bear Bull Traders, SMB", 1, "전일 종가 아래에서 위로 올라서면 매수, 위에서 아래로 내려가면 매도. 손절=최근 5봉, 2R")
def r2g(F):
    return _level_break(F, F.ctx["pdc"], F.ctx["pdc"], "r2g")


@strat("open_cross", "시가 돌파 (시가 위/아래 전환)", "기준 가격", "국내 '시가 매매', 해외 'open price'", 1, "당일 시가 아래에 있다가 종가가 시가 위로 올라서면 매수(반대는 매도), 하루 방향별 2회까지")
def open_cross(F):
    do = F.ctx["dopen"]
    L = first_n_per_day(F, (F.c > do) & (rmax(shf(F.c - do), 5) < 0) & (bso(F) >= 5), 2)
    Sx = first_n_per_day(F, (F.c < do) & (rmin(shf(F.c - do), 5) > 0) & (bso(F) >= 5), 2)
    return Plan(build(F, L, Sx, stop="swing5", rr=2.0, buf_atr=0.1, tag="open"))


@strat("hod_break", "당일 고가 돌파 (ABCD·HOD break)", "기준 가격", "Bear Bull Traders 'ABCD', Warrior 'HOD break'", 1,
       "10봉 이상 신고가가 없던 뒤 종가가 당일 고가를 돌파하면 매수(저가 이탈은 매도). 손절=최근 5봉 저가, 2R")
def hod_break(F):
    hod, lod = HOD(F), LOD(F)
    ph, pl = shf(hod), shf(lod)
    quietH = rmax(np.where(F.h >= hod, 1.0, 0.0), 10)
    quietL = rmax(np.where(F.l <= lod, 1.0, 0.0), 10)
    L = (F.c > ph) & (shf(quietH) == 0) & (bso(F) >= 15)
    Sx = (F.c < pl) & (shf(quietL) == 0) & (bso(F) >= 15)
    return Plan(build(F, L, Sx, stop="swing5", rr=2.0, buf_atr=0.1, tag="hod"), cooldown=5)


@strat("reddog", "기준 저가 이탈 후 회복 (RedDog·유동성 스윕)", "기준 가격", "Scott Redler 'RedDog', ICT 'liquidity sweep'", 1,
       "전일 저가 또는 프리장 저가를 장중 이탈했다가 3봉 안에 종가가 다시 그 위로 올라오면 매수(고가 쪽은 대칭 매도). 손절=이탈 저점, 2R")
def reddog(F):
    out = []
    for lv_lo, lv_hi in ((F.ctx["pdl"], F.ctx["pdh"]), (F.ctx["pml"], F.ctx["pmh"])):
        swept_lo = rmin(F.l, 3) < lv_lo
        swept_hi = rmax(F.h, 3) > lv_hi
        L = swept_lo & (F.c > lv_lo) & (shf(F.c) <= lv_lo) & (bso(F) >= 1)
        Sx = swept_hi & (F.c < lv_hi) & (shf(F.c) >= lv_hi) & (bso(F) >= 1)
        out += build(F, L, Sx, stop="swing5", rr=2.0, buf_atr=0.1, tag="sweep")
    return Plan(out, cooldown=5)


@strat("or_sweep", "시가 범위 스윕 후 반전", "기준 가격", "ICT 단순화(TJR 등) '9:30 opening range sweep'", 1,
       "첫 15분 고가를 넘었다가 3봉 안에 종가가 다시 범위 안으로 들어오면 매도(저가 쪽은 매수). 손절=스윕 고점, 2R")
def or_sweep(F):
    orh, orl = opening_range(F, 15)
    Sx = (rmax(F.h, 3) > orh) & (F.c < orh) & (shf(F.c) >= orh)
    L = (rmin(F.l, 3) < orl) & (F.c > orl) & (shf(F.c) <= orl)
    return Plan(build(F, L, Sx, stop="swing5", rr=2.0, buf_atr=0.1, tag="orsw"), cooldown=5, cutoff_tod=180)


@strat("fvg_silver", "Fair Value Gap 되돌림 (Silver Bullet 10~11시)", "기준 가격", "ICT 'Silver Bullet'", 1,
       "10:00~11:00에 3봉 갭(상승 FVG: 저가[i] > 고가[i-2])이 생긴 뒤 가격이 그 갭 안으로 되돌아오면 갭 방향으로 진입. 손절=갭을 만든 첫 봉 저가, 2R")
def fvg(F):
    n = len(F)
    bull = (F.l > shf(F.h, 2)) & (F.tod >= 30) & (F.tod < 90)
    bear = (F.h < shf(F.l, 2)) & (F.tod >= 30) & (F.tod < 90)
    sigs = []
    for side, mask in ((1, bull), (-1, bear)):
        for i in np.flatnonzero(mask):
            top, bot = (F.l[i], F.h[i - 2]) if side == 1 else (F.l[i - 2], F.h[i])
            stop = F.l[i - 2] if side == 1 else F.h[i - 2]
            for j in range(i + 1, min(i + 20, n)):
                if F.day[j] != F.day[i] or F.tod[j] >= 90:
                    break
                if side == 1 and F.l[j] <= top and F.c[j] >= bot:
                    sigs.append(Sig(i=j, side=1, stop=float(stop), rr=2.0, tag="fvg"))
                    break
                if side == -1 and F.h[j] >= bot and F.c[j] <= top:
                    sigs.append(Sig(i=j, side=-1, stop=float(stop), rr=2.0, tag="fvg"))
                    break
    return Plan(sigs, cooldown=3)


@strat("three_bar_play", "3봉 플레이", "가격 행동", "Jared Wesley(Live Traders) '3-bar play', r/Daytrading", 1,
       "평균의 2배 이상 큰 양봉(점화봉) 뒤 1~2개의 작은 봉이 점화봉 상단 절반에서 쉬고, 다음 봉이 쉬는 봉의 고가를 넘으면 매수(반대 대칭). 손절=쉬는 봉 저가, 2R")
def three_bar(F):
    a = A(F)
    big_up = (shf(body(F), 2) > 2 * shf(a, 2)) | (shf(body(F), 2) > 0) & (shf(rng(F), 2) > 2 * shf(a, 2))
    big_dn = (shf(body(F), 2) < -2 * shf(a, 2)) | (shf(body(F), 2) < 0) & (shf(rng(F), 2) > 2 * shf(a, 2))
    mid2 = (shf(F.h, 2) + shf(F.l, 2)) / 2
    rest_up = (shf(F.l) > mid2) & (shf(rng(F)) < 0.6 * shf(rng(F), 2))
    rest_dn = (shf(F.h) < mid2) & (shf(rng(F)) < 0.6 * shf(rng(F), 2))
    L = big_up & rest_up & (F.c > shf(F.h)) & (bso(F) >= 2)
    Sx = big_dn & rest_dn & (F.c < shf(F.l)) & (bso(F) >= 2)
    return Plan(build(F, L, Sx, stop_arr=(shf(F.l), shf(F.h)), rr=2.0, buf_atr=0.05, tag="3bp"))


@strat("bull_flag_5m", "5분봉 불 플래그", "가격 행동", "Ross Cameron 'Bull Flag', Bear Bull Traders", 5,
       "5분봉에서 2개 이상 연속 양봉 상승 뒤 1~3개 봉의 얕은 눌림(상승폭의 50% 이내) 후 직전 봉 고가를 넘는 첫 봉에서 매수(반대 대칭). 손절=눌림 저가, 2R")
def bull_flag(F):
    n = len(F)
    sigs = []
    up, dn = body(F) > 0, body(F) < 0
    for i in range(4, n):
        if F.day[i] != F.day[i - 4]:
            continue
        for side in (1, -1):
            trig = F.c[i] > F.h[i - 1] if side == 1 else F.c[i] < F.l[i - 1]
            if not trig:
                continue
            for k in (1, 2, 3):  # 눌림 봉 수
                a, b = i - k, i  # 눌림 구간 [a, b)
                if a - 2 < 0 or F.day[a - 2] != F.day[i]:
                    continue
                imp = up[a - 2:a].all() if side == 1 else dn[a - 2:a].all()
                if not imp:
                    continue
                if side == 1:
                    top, base = F.h[a - 2:a].max(), F.l[a - 2]
                    pb_low = F.l[a:b].min()
                    ok = (F.h[a:b].max() <= top * 1.0005) and (top - pb_low) <= 0.5 * (top - base) and (top - base) > 0
                    if ok:
                        sigs.append(Sig(i=i, side=1, stop=float(pb_low), rr=2.0, tag="flag"))
                        break
                else:
                    bot, base = F.l[a - 2:a].min(), F.h[a - 2]
                    pb_high = F.h[a:b].max()
                    ok = (F.l[a:b].min() >= bot * 0.9995) and (pb_high - bot) <= 0.5 * (base - bot) and (base - bot) > 0
                    if ok:
                        sigs.append(Sig(i=i, side=-1, stop=float(pb_high), rr=2.0, tag="flag"))
                        break
    return Plan(sigs)


@strat("inside_bar", "인사이드 바 돌파 + 20EMA", "가격 행동", "Rayner Teo, r/Daytrading", 5,
       "5분봉 인사이드 바(직전 봉 범위 안) 뒤 어미봉 고가를 종가로 돌파하고 종가>20EMA면 매수(반대 대칭). 손절=어미봉 반대편, 2R")
def inside_bar(F):
    ins = (shf(F.h) <= shf(F.h, 2)) & (shf(F.l) >= shf(F.l, 2))
    e20 = E(F, 20)
    L = ins & (F.c > shf(F.h, 2)) & (F.c > e20) & (bso(F) >= 2)
    Sx = ins & (F.c < shf(F.l, 2)) & (F.c < e20) & (bso(F) >= 2)
    return Plan(build(F, L, Sx, stop_arr=(shf(F.l, 2), shf(F.h, 2)), rr=2.0, tag="ib"))


@strat("engulf_ema", "장악형 캔들 + 20EMA 지지", "가격 행동", "Riley Coleman, The Trading Channel", 1,
       "9EMA>20EMA에서 저가가 20EMA 근처(0.15% 이내)까지 내려온 뒤 직전 음봉을 감싸는 양봉(상승 장악형)이면 매수(반대 대칭). 손절=장악봉 저가, 2R")
def engulf(F):
    e9, e20 = E(F, 9), E(F, 20)
    bull = (shf(body(F)) < 0) & (F.c > shf(F.o)) & (F.o <= shf(F.c)) & (body(F) > 0)
    bear = (shf(body(F)) > 0) & (F.c < shf(F.o)) & (F.o >= shf(F.c)) & (body(F) < 0)
    L = bull & (e9 > e20) & (np.fmin(F.l, shf(F.l)) <= e20 * 1.0015)
    Sx = bear & (e9 < e20) & (np.fmax(F.h, shf(F.h)) >= e20 * 0.9985)
    return Plan(build(F, L, Sx, stop="swing2", rr=2.0, buf_atr=0.1, tag="eng"))


@strat("double_bottom", "쌍바닥·쌍봉", "가격 행동", "국내 유튜브 '쌍바닥 매매', 해외 'double bottom'", 1,
       "최근 40봉 안에 5봉 이상 떨어진 두 저점이 0.15% 이내로 비슷하고 그 사이 고점(넥라인)을 종가가 돌파하면 매수(쌍봉은 대칭 매도). 손절=저점, 목표=패턴 높이")
def double_bottom(F):
    n = len(F)
    sigs = []
    w = 3
    piv_lo = np.zeros(n, bool)
    piv_hi = np.zeros(n, bool)
    for i in range(w, n - w):
        if F.l[i] == F.l[i - w:i + w + 1].min():
            piv_lo[i] = True
        if F.h[i] == F.h[i - w:i + w + 1].max():
            piv_hi[i] = True
    last_sig = -100
    for i in range(45, n):
        if i - last_sig < 10:
            continue
        lo_idx = [j for j in range(i - 40, i - w) if piv_lo[j] and F.day[j] == F.day[i]]
        if len(lo_idx) >= 2:
            b2, b1 = lo_idx[-1], lo_idx[-2]
            if b2 - b1 >= 5 and abs(F.l[b2] / F.l[b1] - 1) <= 0.0015:
                neck = F.h[b1:b2 + 1].max()
                if F.c[i] > neck and F.c[i - 1] <= neck and (neck - min(F.l[b1], F.l[b2])) > 0:
                    lo = min(F.l[b1], F.l[b2])
                    sigs.append(Sig(i=i, side=1, stop=float(lo), target=float(neck + (neck - lo)), tag="db"))
                    last_sig = i
                    continue
        hi_idx = [j for j in range(i - 40, i - w) if piv_hi[j] and F.day[j] == F.day[i]]
        if len(hi_idx) >= 2:
            t2, t1 = hi_idx[-1], hi_idx[-2]
            if t2 - t1 >= 5 and abs(F.h[t2] / F.h[t1] - 1) <= 0.0015:
                neck = F.l[t1:t2 + 1].min()
                if F.c[i] < neck and F.c[i - 1] >= neck and (max(F.h[t1], F.h[t2]) - neck) > 0:
                    hi = max(F.h[t1], F.h[t2])
                    sigs.append(Sig(i=i, side=-1, stop=float(hi), target=float(neck - (hi - neck)), tag="dt"))
                    last_sig = i
    return Plan(sigs)


@strat("vol_spike_follow", "거래량 급증 장대봉 추종", "거래량", "국내 유튜브 '거래량 터진 양봉 매수', 해외 'volume breakout'", 1,
       "거래량이 직전 20봉 평균의 3배 이상이고 몸통이 1.5ATR 이상이며 종가가 봉 상단 25% 안인 양봉이면 매수(음봉은 대칭 매도). 손절=그 봉의 저가, 2R")
def vol_spike(F):
    a = shf(A(F))
    v = F.v > 3 * VMA(F)
    pos = (F.c - F.l) / rng(F)
    L = v & (body(F) > 1.5 * a) & (pos >= 0.75)
    Sx = v & (body(F) < -1.5 * a) & (pos <= 0.25)
    return Plan(build(F, L, Sx, stop="bar", rr=2.0, tag="vsp"), cooldown=3)


@strat("vol_climax_rev", "거래량 클라이맥스 반전", "거래량", "r/Daytrading 'volume climax', 국내 '투매 거래량'", 1,
       "당일 신저가를 찍은 봉의 거래량이 평균의 4배 이상이고 아랫꼬리가 봉의 50% 이상이면 매수(신고가·윗꼬리는 매도). 손절=그 봉의 저가, 2R")
def vol_climax(F):
    v = F.v > 4 * VMA(F)
    lod, hod = LOD(F), HOD(F)
    lw = (np.minimum(F.o, F.c) - F.l) / rng(F)
    uw = (F.h - np.maximum(F.o, F.c)) / rng(F)
    L = v & (F.l <= lod) & (lw >= 0.5) & (bso(F) >= 5)
    Sx = v & (F.h >= hod) & (uw >= 0.5) & (bso(F) >= 5)
    return Plan(build(F, L, Sx, stop="bar", rr=2.0, buf_atr=0.1, tag="clx"), cooldown=3)


@strat("big_candle_pullback", "장대양봉 후 눌림목", "거래량", "국내 유튜브 '장대양봉 눌림목 매매'", 1,
       "몸통 2.5ATR 이상·거래량 2배 이상의 장대양봉 뒤 10봉 안에 그 봉 몸통의 38~62%까지 눌렸다가 양봉이 나오면 매수(장대음봉은 대칭). 손절=장대봉 저가, 목표=장대봉 고가")
def big_candle_pb(F):
    n = len(F)
    a = shf(A(F))
    vm = VMA(F)
    sigs = []
    for i in range(20, n - 1):
        b = F.c[i] - F.o[i]
        if b == 0 or np.isnan(a[i]) or np.isnan(vm[i]) or F.v[i] < 2 * vm[i] or abs(b) < 2.5 * a[i]:
            continue
        side = 1 if b > 0 else -1
        for j in range(i + 2, min(i + 11, n)):
            if F.day[j] != F.day[i]:
                break
            if side == 1:
                ret = (F.c[i] - F.l[i + 1:j + 1].min()) / b
                if ret > 0.75:
                    break
                if 0.38 <= ret <= 0.62 and F.c[j] > F.o[j]:
                    sigs.append(Sig(i=j, side=1, stop=float(F.l[i]), target=float(F.h[i]), tag="bcp"))
                    break
            else:
                ret = (F.h[i + 1:j + 1].max() - F.c[i]) / -b
                if ret > 0.75:
                    break
                if 0.38 <= ret <= 0.62 and F.c[j] < F.o[j]:
                    sigs.append(Sig(i=j, side=-1, stop=float(F.h[i]), target=float(F.l[i]), tag="bcp"))
                    break
    return Plan(sigs)


def _pivots(F):
    h, l, c = F.ctx["pdh"], F.ctx["pdl"], F.ctx["pdc"]
    p = (h + l + c) / 3
    return p, 2 * p - l, 2 * p - h, c + (h - l) * 1.1 / 4, c - (h - l) * 1.1 / 4, c + (h - l) * 1.1 / 2, c - (h - l) * 1.1 / 2


@strat("pivot_bounce", "피봇 포인트 지지·저항", "기준 가격", "포럼 공통(Floor pivots)", 1,
       "저가가 S1에 닿고 종가가 그 위면 매수(목표=P), 고가가 R1에 닿고 종가가 그 아래면 매도(목표=P). 손절=1.5ATR")
def pivot_bounce(F):
    p, r1, s1, *_ = _pivots(F)
    L = (F.l <= s1) & (F.c > s1) & (shf(F.l) > s1)
    Sx = (F.h >= r1) & (F.c < r1) & (shf(F.h) < r1)
    return Plan(build(F, L, Sx, stop="atr1.5", rr=0, target=(p, p), tag="piv"), cooldown=10)


@strat("camarilla", "카마릴라 H3/L3 역추세·H4/L4 돌파", "기준 가격", "포럼 공통(Camarilla)", 1,
       "L3 터치 후 위로 마감하면 매수·H3 터치 후 아래로 마감하면 매도(1.5R), H4 상향 돌파 매수·L4 하향 이탈 매도(2R)")
def camarilla(F):
    _, _, _, h3, l3, h4, l4 = _pivots(F)
    out = build(F, (F.l <= l3) & (F.c > l3) & (shf(F.l) > l3), (F.h >= h3) & (F.c < h3) & (shf(F.h) < h3), stop="atr1.5", rr=1.5, tag="cam3")
    out += build(F, xup(F.c, h4), xdn(F.c, l4), stop="swing5", rr=2.0, buf_atr=0.1, tag="cam4")
    return Plan(out, cooldown=10)


# ============================================================ 7. 시간대·갭 규칙
@strat("gap_fade", "갭 메우기(갭 반대 방향)", "시간·갭", "r/Daytrading 'gap fill', John Carter", 1,
       "갭이 ±1% 이상이면 09:35에 갭 반대 방향으로 진입, 목표=전일 종가, 손절=개장 후 5분 고/저가")
def gap_fade(F):
    gap = F.ctx["gap"]
    at = F.tod == 4
    hi5, lo5 = dcum(F, F.h), dcum(F, F.l, "min")
    pdc = F.ctx["pdc"]
    return Plan(build(F, at & (gap <= -0.01), at & (gap >= 0.01), stop_arr=(lo5, hi5), rr=0, target=(pdc, pdc), buf_atr=0.2, tag="gapf"))


@strat("gap_go", "갭 방향 추종 (Gap and Go)", "시간·갭", "Ross Cameron 'Gap and Go'", 1,
       "갭이 +1% 이상이고 첫 5분 고가를 종가로 돌파하면 매수(갭 -1% 이하·첫 5분 저가 이탈은 매도). 손절=최근 5봉, 2R, 10:30까지")
def gap_go(F):
    gap = F.ctx["gap"]
    orh, orl = opening_range(F, 5)
    L = first_per_day(F, (gap >= 0.01) & (F.c > orh) & (F.tod <= 60))
    Sx = first_per_day(F, (gap <= -0.01) & (F.c < orl) & (F.tod <= 60))
    return Plan(build(F, L, Sx, stop="swing5", rr=2.0, buf_atr=0.1, tag="gapgo"), cutoff_tod=60)


@strat("ten_am_rev", "10시 반전", "시간·갭", "포럼 속설 '10 o'clock reversal'", 1, "10:00에 개장 후 30분 움직임의 반대 방향으로 진입, 11:00 청산. 손절=개장 후 고/저가")
def ten_am(F):
    do = F.ctx["dopen"]
    at = F.tod == 29
    hi, lo = dcum(F, F.h), dcum(F, F.l, "min")
    return Plan(build(F, at & (F.c < do), at & (F.c > do), stop_arr=(lo, hi), rr=0, buf_atr=0.2, max_hold=60, tag="10am"))


@strat("first30_trend", "개장 30분 관망 후 추세 추종", "시간·갭", "국내 '개장 30분 관망', 해외 'wait 30 minutes'", 1,
       "10:00에 가격이 시가와 VWAP 위면 매수, 둘 다 아래면 매도. 손절=VWAP 반대편 0.5ATR, 종가가 VWAP을 넘어가면 청산, 최대 120분")
def first30(F):
    vw, _ = VW(F)
    do = F.ctx["dopen"]
    at = F.tod == 29
    a = A(F)
    return Plan(build(F, at & (F.c > do) & (F.c > vw), at & (F.c < do) & (F.c < vw), stop_arr=(vw - 0.5 * a, vw + 0.5 * a), rr=0, max_hold=120, tag="w30"),
                exit_long=F.c < vw, exit_short=F.c > vw)


@strat("intraday_mom", "첫 30분 방향 → 마지막 30분", "시간·갭", "Gao 외(2018) '장중 모멘텀'", 1,
       "전일 종가 대비 10:00 수익률의 부호 방향으로 15:30에 진입해 종가에 청산")
def intraday_mom(F):
    pdc = F.ctx["pdc"]
    c10 = pd.Series(np.where(F.tod == 29, F.c, np.nan)).groupby(F.day).transform("max").to_numpy()
    at = F.tod == 359
    return Plan(build(F, at & (c10 > pdc), at & (c10 < pdc), stop="pct3", rr=0, tag="imom"), cutoff_tod=389)


@strat("open_drive", "개장 드라이브 추종", "시간·갭", "SMB Capital 'Opening Drive'", 1,
       "첫 5분이 한 방향으로 강하게(5분 종가가 5분 범위의 상단 20% 안, 폭이 일봉 ATR의 15% 이상) 움직이면 09:35에 그 방향으로 진입. 손절=5분 범위 중간, 2R, 최대 60분")
def open_drive(F):
    at = F.tod == 4
    hi, lo = dcum(F, F.h), dcum(F, F.l, "min")
    pos = (F.c - lo) / np.maximum(hi - lo, 1e-9)
    big = (hi - lo) >= 0.15 * np.where(np.isnan(F.ctx["datr"]), 0.0, F.ctx["datr"])
    mid = (hi + lo) / 2
    return Plan(build(F, at & big & (pos >= 0.8), at & big & (pos <= 0.2), stop_arr=(mid, mid), rr=2.0, max_hold=60, tag="drive"))


# ============================================================ 8. 기준선(비교용)
@strat("base_long_open", "[비교] 09:31 매수 후 종가 청산", "비교 기준", "-", 1, "기법 없이 개장 직후 매수해 종가까지 보유")
def base_long(F):
    return Plan(build(F, F.tod == 0, None, stop="pct50", rr=0, tag="bh"))


@strat("base_long_10", "[비교] 10:00 매수 후 종가 청산", "비교 기준", "-", 1, "기법 없이 10:00에 매수해 종가까지 보유")
def base_long10(F):
    return Plan(build(F, F.tod == 29, None, stop="pct50", rr=0, tag="bh10"))
