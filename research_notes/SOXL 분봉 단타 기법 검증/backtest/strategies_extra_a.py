"""추가 기법 모음 A: english_youtube_setups.md / mechanical_indicator_systems.md 목록 중
strategies.py 에 없는 것을 규칙으로 옮긴 것. id는 모두 a_ 로 시작한다.

공통 해석(엔진 제약 때문에 모든 기법에 적용):
- '고가 돌파 즉시 매수(스톱 주문)'는 엔진이 봉 중간 체결을 지원하지 않으므로, 돌파가 일어난 봉이 끝난 뒤
  다음 1분봉 시가에 진입하는 것으로 옮겼다.
- 분할 청산(절반 익절 후 본절 이동 등)은 지원되지 않으므로 한 번에 전량 청산하는 목표로 옮겼다(각 desc에 표시).
- 종목 선별 조건(거래량 급증 종목, 유통 주식 수, 뉴스)은 ETF 한 종목에서는 확인할 수 없어 가격·거래량 규칙만 옮겼다.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from bt import true_range, rolling_linreg_last, rma, wma  # noqa: F401
from strategies import *  # noqa: F401,F403
from strategies import REG, OTHER  # noqa: F401

TICK2 = 0.02  # SMB 치트시트의 '$.02 아래' 손절 여유


# ------------------------------------------------------------ 공용 도구
def AGG(F, n):
    """F 를 n분봉으로 묶는다(n은 F.n의 배수).

    반환 dict: df(n분봉 OHLCV), last(각 F 봉이 끝난 시점에 '이미 끝난' 마지막 n분봉의 번호, 없으면 -1),
    done(이 F 봉에서 n분봉이 끝나는가). 아직 끝나지 않은 n분봉의 값은 쓰지 않는다(미래 참조 방지).
    """

    def calc():
        key = F.day.astype(np.int64) * 1000 + F.tod // n
        g = F.df.groupby(key, sort=True)
        df = pd.DataFrame({"open": g["open"].first(), "high": g["high"].max(), "low": g["low"].min(),
                           "close": g["close"].last(), "volume": g["volume"].sum()}).reset_index(drop=True)
        _, inv = np.unique(key, return_inverse=True)
        done = (F.tod + F.n) % n == 0
        last = np.where(done, inv, inv - 1)
        return dict(df=df, last=last, done=done)

    return F.ind(("agg", n), calc)


def HTF(F, n, arr):
    """n분봉 배열 arr 을 F 봉 기준으로 옮긴다(이미 끝난 마지막 n분봉의 값)."""
    last = AGG(F, n)["last"]
    a = np.asarray(arr, float)
    return np.where(last >= 0, a[np.clip(last, 0, len(a) - 1)], np.nan)


def PIV(F, k=2):
    """확정 피벗(좌우 k봉). 피벗 봉 j 는 j+k 봉이 끝나야 확정되므로 그 뒤에만 쓴다. 날이 바뀌면 초기화.

    반환 dict: ph1/ph2(최근·그 이전 피벗 고가), pl1/pl2(피벗 저가), ph1_i/pl1_i(최근 피벗 봉 번호, 없으면 -1)
    """

    def calc():
        n = len(F)
        w = 2 * k + 1
        ish = (shf(F.h, k) == rmax(F.h, w)) & (shf(F.day.astype(float), 2 * k) == F.day)
        isl = (shf(F.l, k) == rmin(F.l, w)) & (shf(F.day.astype(float), 2 * k) == F.day)
        out = {key: np.full(n, np.nan) for key in ("ph1", "ph2", "pl1", "pl2")}
        out["ph1_i"] = np.full(n, -1)
        out["pl1_i"] = np.full(n, -1)
        a1 = a2 = b1 = b2 = np.nan
        ai = bi = -1
        for i in range(n):
            if i == 0 or F.day[i] != F.day[i - 1]:
                a1 = a2 = b1 = b2 = np.nan
                ai = bi = -1
            if ish[i]:
                a2, a1, ai = a1, F.h[i - k], i - k
            if isl[i]:
                b2, b1, bi = b1, F.l[i - k], i - k
            out["ph1"][i], out["ph2"][i], out["pl1"][i], out["pl2"][i] = a1, a2, b1, b2
            out["ph1_i"][i], out["pl1_i"][i] = ai, bi
        return out

    return F.ind(("piv", k), calc)


def DAYS(F):
    """프레임 안의 날짜별 정규장 시가/고가/저가/종가 (날짜 번호 순)."""

    def calc():
        g = F.df.groupby(F.day)
        return dict(o=g["open"].first().to_numpy(float), h=g["high"].max().to_numpy(float),
                    l=g["low"].min().to_numpy(float), c=g["close"].last().to_numpy(float))

    return F.ind("days", calc)


def prior_day(F, col, back=1):
    """back 일 전 정규장의 값(프레임 안에 그날이 없으면 NaN)을 봉마다 붙인다."""
    v = DAYS(F)[col]
    d = F.day - back
    return np.where(d >= 0, v[np.clip(d, 0, len(v) - 1)], np.nan)


def tod_range(F, t0, t1):
    """당일 [t0, t1) 분 구간의 고가/저가. 구간이 끝난 뒤의 봉에서만 값이 있다."""

    def calc():
        inside = (F.tod >= t0) & (F.tod < t1)
        h = pd.Series(np.where(inside, F.h, np.nan)).groupby(F.day).transform("max").to_numpy()
        l = pd.Series(np.where(inside, F.l, np.nan)).groupby(F.day).transform("min").to_numpy()
        ok = F.tod >= t1
        return np.where(ok, h, np.nan), np.where(ok, l, np.nan)

    return F.ind(("todrng", t0, t1), calc)


def win(F, t0, t1):
    """신호 봉이 끝나는 시각이 [t0, t1) 분(09:30 기준) 안인가."""
    e = F.tod + F.n - 1
    return (e >= t0) & (e < t1)


def earliest_side(F, L, Sx):
    """하루에 한 번만: 매수·매도 조건 중 그날 먼저 나온 쪽만 남긴다."""
    L, Sx = first_per_day(F, L), first_per_day(F, Sx)
    any_before = pd.Series((L | Sx).astype(int)).groupby(F.day).cumsum().to_numpy()
    keep = any_before == 1
    return L & keep, Sx & keep


def no_stop(F, long=None, short=None, **kw):
    """손절·익절 가격 없이 신호만 만든다(청산은 Plan 의 exit/trail/장 마감)."""
    return build(F, long, short, stop="none", rr=0, **kw)


def _break_retest(F, hi, lo, confirm, stop_mode, rr, last_tod, tag, vw=None):
    """돌파 확인(confirm 이 참인 봉의 종가가 수준 밖) -> 이후 1분봉이 수준을 다시 건드리고 돌파 방향으로 마감하면 진입.

    돌파 뒤 종가가 수준 안으로 되돌아오면 돌파는 무효가 되고 다음 확인을 기다린다. 방향별 하루 1회.
    stop_mode: 'mid'(범위 중간) / 'far'(범위 반대편) / 'bar_vwap'(되돌림 봉 저가와 VWAP 중 낮은 쪽)
    """
    n = len(F)
    sigs = []
    up = dn = False
    doneL = doneS = False
    for i in range(n):
        if i == 0 or F.day[i] != F.day[i - 1]:
            up = dn = doneL = doneS = False
        H, Lw = hi[i], lo[i]
        if np.isnan(H) or np.isnan(Lw):
            continue
        c = F.c[i]
        if up and not doneL and F.tod[i] <= last_tod:
            if F.l[i] <= H and c > H:
                st = (H + Lw) / 2 if stop_mode == "mid" else (Lw if stop_mode == "far" else min(F.l[i], vw[i]))
                sigs.append(Sig(i=i, side=1, stop=float(st), rr=rr, tag=tag))
                doneL = True
            elif c < H:
                up = False
        if dn and not doneS and F.tod[i] <= last_tod:
            if F.h[i] >= Lw and c < Lw:
                st = (H + Lw) / 2 if stop_mode == "mid" else (H if stop_mode == "far" else max(F.h[i], vw[i]))
                sigs.append(Sig(i=i, side=-1, stop=float(st), rr=rr, tag=tag))
                doneS = True
            elif c > Lw:
                dn = False
        if confirm[i]:
            if c > H:
                up = True
            if c < Lw:
                dn = True
    return sigs


# ============================================================ 1. 시가 범위·첫 봉 규칙
def _a3(F, atr_stop):
    at = F.tod == 4
    hi, lo = dcum(F, F.h), dcum(F, F.l, "min")
    o0 = F.ctx["dopen"]
    doji = np.abs(F.c - o0) < 0.05 * (hi - lo)
    L, Sx = at & ~doji & (F.c > o0), at & ~doji & (F.c < o0)
    if atr_stop:
        d = 0.05 * F.ctx["datr"]
        return Plan(build(F, L & ~np.isnan(d), Sx & ~np.isnan(d), stop_arr=(F.c - d, F.c + d), rr=0, tag="a3atr"))
    return Plan(build(F, L, Sx, stop_arr=(lo, hi), rr=0, tag="a3"))


@strat("a_a3_orb5_dir", "첫 5분봉 방향 진입(첫 봉 손절, 종가 청산)", "시가 범위 돌파",
       "Zarattini·Aziz 'Can Day Trading Really Be Profitable?' (QQQ/TQQQ 5분 ORB)", 1,
       "첫 5분봉(09:30~09:34)이 양봉이면 09:35 시가에 매수, 음봉이면 매도. 도지(|종가-시가| < 첫 5분 범위의 5%, 해석: 임계값은 목록 작성자 제안)면 쉬어 감. "
       "손절=첫 5분봉 저가(매도는 고가), 익절 없음, 장 마감 청산")
def a_a3(F):
    return _a3(F, False)


@strat("a_a3_orb5_dir_atr", "첫 5분봉 방향 진입(일봉 ATR 5% 손절)", "시가 범위 돌파",
       "Zarattini·Aziz ORB 논문의 TQQQ 변형(제3자 요약)", 1,
       "a_a3_orb5_dir 과 같은 진입. 손절=진입가에서 14일 일봉 ATR의 5%, 익절 없음, 장 마감 청산. 일봉 ATR이 없으면 신호 없음")
def a_a3_atr(F):
    return _a3(F, True)


@strat("a_a1_orb5_vwap", "5분 ORB + VWAP 조건·VWAP 이탈 청산", "시가 범위 돌파",
       "Bear Bull Traders 5-Min ORB 자료(Aziz/Carlos Moreta)", 1,
       "첫 5분 범위 폭이 14일 일봉 ATR보다 크면 쉬어 감. 1분봉 종가가 범위 상단을 넘고 종가>VWAP이면 매수(하단·VWAP 아래는 매도), 11:30까지 방향별 1회. "
       "청산=1분봉 종가가 VWAP 반대편으로 넘어가면(해석: 출처는 'VWAP 상실'이라고만 함), "
       "목표=진입 방향에 있는 가장 가까운 전일 고가/저가/종가·프리장 고가/저가, 없으면 범위 반대편 손절 기준 2R. 보호 손절=범위 반대편(해석)")
def a_a1(F):
    return _orb_vwap(F, 5, False)


@strat("a_a2_orb1_body", "1분 ORB(첫 봉 몸통 기준) + VWAP 이탈 청산", "시가 범위 돌파",
       "Bear Bull Traders 1Min ORB 자료", 1,
       "09:30 1분봉의 몸통(시가·종가)을 범위로 삼아 이후 1분봉 종가가 몸통 위로 넘으면 매수(아래는 매도), 10:30까지 방향별 1회. "
       "청산=1분봉 종가가 VWAP 반대편으로 넘어가면, 목표=진입 방향의 가장 가까운 프리장 고가/저가(없으면 2R). 보호 손절=몸통 반대편(해석)")
def a_a2(F):
    return _orb_vwap(F, 1, True)


def _orb_vwap(F, minutes, body_only):
    vw, _ = VW(F)
    if body_only:
        first = F.tod == 0
        bt_ = pd.Series(np.where(first, np.maximum(F.o, F.c), np.nan)).groupby(F.day).transform("max").to_numpy()
        bb_ = pd.Series(np.where(first, np.minimum(F.o, F.c), np.nan)).groupby(F.day).transform("min").to_numpy()
        orh, orl = np.where(F.tod >= 1, bt_, np.nan), np.where(F.tod >= 1, bb_, np.nan)
        levels = ("pmh", "pml")
        last = 60
        okday = np.ones(len(F), bool)
    else:
        orh, orl = opening_range(F, minutes)
        levels = ("pdh", "pdl", "pdc", "pmh", "pml")
        last = 120
        datr = F.ctx["datr"]
        okday = np.isnan(datr) | ((orh - orl) <= datr)
    L = first_per_day(F, okday & (F.c > orh) & (F.c > vw) & (F.tod <= last))
    Sx = first_per_day(F, okday & (F.c < orl) & (F.c < vw) & (F.tod <= last))
    lv = np.vstack([F.ctx[k] for k in levels])
    up = np.where(lv > F.c * 1.001, lv, np.inf).min(axis=0)
    dn = np.where(lv < F.c * 0.999, lv, -np.inf).max(axis=0)
    tL = np.where(np.isfinite(up), up, F.c + 2 * (F.c - orl))
    tS = np.where(np.isfinite(dn), dn, F.c - 2 * (orh - F.c))
    return Plan(build(F, L, Sx, stop_arr=(orl, orh), rr=0, target=(tL, tS), tag=f"orbvw{minutes}"),
                exit_long=F.c < vw, exit_short=F.c > vw, cutoff_tod=last)


@strat("a_o5_orb15_5mclose", "15분 범위, 5분봉 종가 돌파(중간 손절, 2R)", "시가 범위 돌파",
       "NQ/MNQ 시가 범위 TradingView 스크립트(선물 채널 공통)", 5,
       "5분봉. 첫 세 개 5분봉의 고가/저가를 범위로 삼아 5분봉 종가가 처음 범위 밖에서 마감하면 그 방향으로 진입(방향별 하루 1회). 손절=범위 중간, 익절=2R")
def a_o5(F):
    orh, orl = opening_range(F, 15)
    mid = (orh + orl) / 2
    L, Sx = first_per_day(F, F.c > orh), first_per_day(F, F.c < orl)
    return Plan(build(F, L, Sx, stop_arr=(mid, mid), rr=2.0, tag="o5"))


@strat("a_o1_school_run", "School Run (두 번째 15분봉 돌파)", "시가 범위 돌파",
       "Tom Hougaard 'School Run' (원래 DAX 15분봉, 미국장 적용은 해석)", 1,
       "09:45~09:59의 15분봉(개장 후 두 번째 15분봉) 고가를 넘으면 매수, 저가를 깨면 매도(방향별 하루 1회, 돌파한 1분봉 다음 봉 시가 진입). "
       "손절=그 15분봉의 반대편(해석: 출처에 손절 없음), 익절=2R 또는 장 마감")
def a_o1(F):
    h, l = tod_range(F, 15, 30)
    L, Sx = first_per_day(F, F.h > h), first_per_day(F, F.l < l)
    return Plan(build(F, L, Sx, stop_arr=(l, h), rr=2.0, tag="school"))


@strat("a_o3_first_candle_retest", "첫 5분봉 돌파 후 되돌림 진입(First Candle Rule)", "시가 범위 돌파",
       "유튜브 'First Candle Rule'(Umar Ashraf로 알려졌으나 출처 미확인), Trader's Second Brain", 1,
       "첫 5분봉(09:30~09:34) 고가/저가 밖에서 5분봉 종가가 마감하면 돌파로 보고, 그 뒤 1분봉이 돌파한 수준을 다시 건드리고도 종가가 범위 밖이면 그 봉 종가에 진입. "
       "돌파 뒤 1분봉 종가가 범위 안으로 들어오면 무효. 손절=범위 중간, 익절=2R, 11:00까지, 방향별 하루 1회")
def a_o3(F):
    orh, orl = opening_range(F, 5)
    confirm = (F.tod % 5 == 4) & (F.tod >= 9)
    return Plan(_break_retest(F, orh, orl, confirm, "mid", 2.0, 90, "o3"), cutoff_tod=90)


@strat("a_o4_orb15_retest", "15분 범위 → 5분봉 종가 돌파 → 1분봉 되돌림 진입", "시가 범위 돌파",
       "TradeZella 'Break & Retest' 플레이북", 1,
       "첫 15분 고가/저가 밖에서 5분봉 종가가 마감한 뒤, 1분봉이 그 수준을 다시 건드리고 돌파 방향으로 마감하면 진입. 손절=범위 반대편, 익절=1.5R, 12:00까지, 방향별 하루 1회")
def a_o4(F):
    orh, orl = opening_range(F, 15)
    confirm = (F.tod % 5 == 4) & (F.tod >= 19)
    return Plan(_break_retest(F, orh, orl, confirm, "far", 1.5, 150, "o4"), cutoff_tod=150)


@strat("a_o6_pmh_retest", "프리장 고가/저가 돌파 후 되돌림 진입", "기준 가격",
       "TradingView 프리마켓 범위 스크립트, BabyPips 포럼", 1,
       "1분봉 종가가 프리장 고가 위에서 마감한 뒤, 이후 1분봉이 그 고가를 다시 건드리고도 위에서 마감하면 매수(프리장 저가는 대칭 매도). "
       "손절=되돌림 봉 저가와 VWAP 중 낮은 쪽(매도는 높은 쪽), 익절=2R, 12:00까지, 방향별 하루 1회")
def a_o6(F):
    vw, _ = VW(F)
    return Plan(_break_retest(F, F.ctx["pmh"], F.ctx["pml"], np.ones(len(F), bool), "bar_vwap", 2.0, 150, "o6", vw=vw),
                cutoff_tod=150)


@strat("a_i9_casper_fvg_2r", "첫 5분봉 범위 + 1분봉 FVG 돌파 (2R)", "시가 범위 돌파",
       "Casper SMC 'First Candle Rule', TradingView 'Three-Step 9:30 Range Scalping'", 1,
       "첫 5분(09:30~09:34) 고가/저가를 범위로 삼고 09:35~10:30에 1분봉 상승 FVG(3번째 봉 저가 > 1번째 봉 고가)의 3번째 봉이 범위 상단 위에서 마감하면 그 종가에 매수"
       "(하락 FVG·하단 아래 마감은 매도). 손절=2번째 봉의 저가(매도는 고가), 익절=2R, 방향별 하루 1회")
def a_i9_2(F):
    return _casper(F, 2.0)


@strat("a_i9_casper_fvg_3r", "첫 5분봉 범위 + 1분봉 FVG 돌파 (3R)", "시가 범위 돌파",
       "Casper SMC 영상 요약(고정 3:1)", 1,
       "a_i9_casper_fvg_2r 과 같은 진입·손절, 익절만 3R (스크립트는 2R, 영상 요약은 3:1이라 둘 다 둠)")
def a_i9_3(F):
    return _casper(F, 3.0)


def _casper(F, rr):
    orh, orl = opening_range(F, 5)
    w = (F.tod >= 7) & (F.tod <= 60)
    L = first_per_day(F, w & (F.l > shf(F.h, 2)) & (F.c > orh))
    Sx = first_per_day(F, w & (F.h < shf(F.l, 2)) & (F.c < orl))
    return Plan(build(F, L, Sx, stop_arr=(shf(F.l), shf(F.h)), rr=rr, tag="casper"), cutoff_tod=61)


@strat("a_p10_crabel_stretch", "Crabel 시가±스트레치 돌파", "시가 범위 돌파",
       "Toby Crabel ORB (stretch)", 1,
       "스트레치=직전 10거래일의 '시가에서 가까운 쪽 극값(고가 또는 저가)까지 거리' 평균(해석: 공식은 목록 작성자의 기억이며 출처 확인 안 됨). "
       "가격이 시가+스트레치에 닿으면 매수, 시가-스트레치에 닿으면 매도 중 먼저 나온 쪽 하나만(닿은 1분봉 다음 봉 시가 진입). 손절=반대편 수준, 익절 없음, 장 마감 청산. "
       "표본에 직전 10거래일이 없으면 신호 없음")
def a_p10(F):
    D = DAYS(F)
    near = np.minimum(D["h"] - D["o"], D["o"] - D["l"])
    st_d = pd.Series(near).rolling(10).mean().shift(1).to_numpy()
    st = st_d[F.day]
    up, dn = F.ctx["dopen"] + st, F.ctx["dopen"] - st
    L, Sx = earliest_side(F, F.h >= up, F.l <= dn)
    return Plan(build(F, L, Sx, stop_arr=(dn, up), rr=0, tag="stretch"))


# ============================================================ 2. VWAP 규칙
@strat("a_a4_vwap_trend", "VWAP 위 매수·아래 매도(상시 보유)", "VWAP",
       "Zarattini·Aziz 'VWAP: The Holy Grail for Day Trading Systems' (QQQ/TQQQ)", 1,
       "1분봉 종가가 세션 VWAP 위면 매수, 아래면 매도. 종가가 VWAP을 넘나들 때마다 반전, 장 마감 청산. 손절·익절 없음. "
       "해석: 봉 주기(1분)와 첫 봉부터 거래한다는 점은 목록 작성자 가정")
def a_a4(F):
    vw, _ = VW(F)
    first = bso(F) == 0
    L = (F.c > vw) & (first | (shf(F.c) <= shf(vw)))
    Sx = (F.c < vw) & (first | (shf(F.c) >= shf(vw)))
    return Plan(no_stop(F, L, Sx, tag="vwtrend"), exit_long=F.c < vw, exit_short=F.c > vw, reverse=True)


@strat("a_a5_noise_area", "노이즈 영역 돌파 장중 모멘텀", "VWAP",
       "Zarattini·Aziz·Barbon 'Beat the Market' (SPY)", 1,
       "노이즈 경계=기준가×(1±σ), σ=직전 14거래일의 같은 시각 '시가 대비 절대 변동률' 평균, 기준가는 상단은 max(시가, 전일 종가)·하단은 min(시가, 전일 종가)"
       "(해석: 갭 보정 방식은 논문 기억에 따름). 매시 정각·30분에만 판단: 종가가 max(상단, VWAP) 위면 매수, min(하단, VWAP) 아래면 매도(반전). "
       "청산=같은 판단 시각에 종가가 max(상단, VWAP) 아래(매도는 min(하단, VWAP) 위)로 돌아오면, 그 외 장 마감. 표본에 직전 14거래일이 없으면 신호 없음")
def a_a5(F):
    vw, _ = VW(F)
    do, pdc = F.ctx["dopen"], F.ctx["pdc"]
    mv = pd.DataFrame({"d": F.day, "t": F.tod, "m": np.abs(F.c / do - 1)}).pivot(index="d", columns="t", values="m")
    sg = mv.rolling(14).mean().shift(1)
    sig = sg.to_numpy()[sg.index.get_indexer(F.day), sg.columns.get_indexer(F.tod)]
    ub = np.fmax(do, pdc) * (1 + sig)
    lb = np.fmin(do, pdc) * (1 - sig)
    chk = (F.tod % 30 == 29) & ~np.isnan(sig)
    refL, refS = np.fmax(ub, vw), np.fmin(lb, vw)
    L, Sx = chk & (F.c > refL), chk & (F.c < refS)
    return Plan(no_stop(F, L, Sx, tag="noise"), exit_long=chk & (F.c < refL), exit_short=chk & (F.c > refS), reverse=True)


@strat("a_s5_fashionably_late", "Fashionably Late (9EMA·VWAP 교차, 원문 수치)", "VWAP",
       "SMB Capital 'Fashionably Late Scalp' 치트시트", 1,
       "10:00~13:30에 1분봉 9EMA가 VWAP을 상향 교차하면 그 봉 종가에 매수. V=교차 봉의 VWAP, D=V-당일 저가, 손절=V-D/3, 목표=V+D. "
       "교차 전 15봉 동안 9EMA 변화가 0.02% 미만이면 쉬어 감(해석: '9EMA가 15분 넘게 평평하면 피함'의 수치화). 하향 교차는 당일 고가 기준 대칭 매도. "
       "기존 vwap_ema9_cross 는 시간대 제한이 없고 거리를 종가 기준으로 잰 느슨한 판")
def a_s5(F):
    vw, _ = VW(F)
    e9 = E(F, 9)
    lod, hod = LOD(F), HOD(F)
    flat = np.abs(e9 / shf(e9, 15) - 1) < 0.0002
    w = win(F, 30, 240) & ~flat
    dL, dS = vw - lod, hod - vw
    L, Sx = xup(e9, vw) & w & (dL > 0), xdn(e9, vw) & w & (dS > 0)
    return Plan(build(F, L, Sx, stop_arr=(vw - dL / 3, vw + dS / 3), rr=0, target=(vw + dL, vw - dS), tag="flate"),
                cooldown=5, cutoff_tod=240)


# ============================================================ 3. 오실레이터 상태 기계
@strat("a_s9_base_hit", "Base Hit (MACD 재교차 스캘프)", "오실레이터",
       "SMB Capital 'Base Hit Scalp' MACD 치트시트", 1,
       "1분봉 MACD(12,26,9; 해석: 파라미터는 출처에 없음). ①MACD와 시그널 간격이 최근 60봉 최대 간격의 10% 미만인 '평평한' 구간이 3봉 이상(최근 15봉까지 봄) "
       "②그 구간 고가를 종가로 돌파하고 MACD·시그널이 함께 상승(평평한 구간이 끝난 뒤 5봉 안) ③되돌림으로 MACD가 시그널 아래로 내려감 "
       "④둘 다 0 위에서 MACD가 시그널을 다시 상향 교차하면 매수. 손절=되돌림 저가-$0.02, 청산=MACD가 시그널을 하향 교차. 돌파 후 30봉 안에 끝나지 않으면 무효. 매도는 대칭")
def a_s9(F):
    m, sg, _ = MACD(F)
    gap = np.abs(m - sg)
    flat = gap < 0.1 * rmax(gap, 60)
    n = len(F)
    sigs = []
    for side in (1, -1):
        run = 0
        since_flat = 99
        ch = cl = np.nan  # 평평한 구간의 고가/저가
        state, t0, ext = 0, 0, np.nan
        for i in range(1, n):
            if F.day[i] != F.day[i - 1]:
                run, since_flat, state = 0, 99, 0
            up_x = m[i] > sg[i] and m[i - 1] <= sg[i - 1]
            dn_x = m[i] < sg[i] and m[i - 1] >= sg[i - 1]
            if state == 0:
                if flat[i]:
                    run += 1
                    since_flat = 0
                    k = min(run, 15)
                    ch, cl = F.h[i - k + 1:i + 1].max(), F.l[i - k + 1:i + 1].min()
                    had = run >= 3
                else:
                    if run:
                        had = run >= 3
                    run = 0
                    since_flat += 1
                    if since_flat <= 5 and had:
                        rising = (m[i] > m[i - 1] and sg[i] > sg[i - 1]) if side == 1 else (m[i] < m[i - 1] and sg[i] < sg[i - 1])
                        brk = F.c[i] > ch if side == 1 else F.c[i] < cl
                        if rising and brk:
                            state, t0 = 1, i
            elif i - t0 > 30:
                state = 0
            elif state == 1:  # 돌파 후 되돌림 대기
                if (dn_x if side == 1 else up_x) or (m[i] < sg[i] if side == 1 else m[i] > sg[i]):
                    state, ext = 2, (F.l[i] if side == 1 else F.h[i])
            elif state == 2:
                ext = min(ext, F.l[i]) if side == 1 else max(ext, F.h[i])
                if up_x if side == 1 else dn_x:
                    if (m[i] > 0 and sg[i] > 0) if side == 1 else (m[i] < 0 and sg[i] < 0):
                        sigs.append(Sig(i=i, side=side, stop=float(ext - side * TICK2), tag="basehit"))
                    state = 0
    return Plan(sigs, exit_long=xdn(m, sg), exit_short=xup(m, sg))


# ============================================================ 4. 전일 기준 가격
@strat("a_p8_80_20", "80-20 (전일 극단 마감 뒤 전일 저가 회복)", "기준 가격",
       "Raschke·Connors 'Street Smarts' 80-20", 1,
       "전일이 일중 범위 상위 20%에서 시작해 하위 20%에서 마감했다면, 오늘 전일 저가를 깬 뒤 1분봉 종가가 다시 전일 저가 위로 올라오는 첫 봉에서 매수. "
       "손절=그때까지의 당일 저가, 익절 없음, 장 마감 청산(전일이 하위 20% 시작·상위 20% 마감이면 전일 고가에서 대칭 매도). "
       "해석: 원 규칙은 일봉 기준 스톱 주문. 전일 시가는 표본 안의 전일 정규장에서 구하므로 표본 첫날은 신호 없음")
def a_p8(F):
    po, ph, pl, pc = (prior_day(F, k) for k in ("o", "h", "l", "c"))
    r = np.where(ph > pl, ph - pl, np.nan)
    setL = ((po - pl) / r >= 0.8) & ((pc - pl) / r <= 0.2)
    setS = ((po - pl) / r <= 0.2) & ((pc - pl) / r >= 0.8)
    lod, hod = LOD(F), HOD(F)
    L = first_per_day(F, setL & (lod < pl) & (F.c > pl) & (shf(F.c) <= pl) & (bso(F) >= 1))
    Sx = first_per_day(F, setS & (hod > ph) & (F.c < ph) & (shf(F.c) >= ph) & (bso(F) >= 1))
    return Plan(build(F, L, Sx, stop_arr=(lod, hod), rr=0, tag="8020"))


# ============================================================ 5. 눌림·횡보 돌파 (Warrior, BBT, SMB)
import bt as _bt  # noqa: E402


def RUN(F, cond, key):
    """조건이 연속으로 참인 봉 수(당일 안에서만 셈)."""

    def calc():
        c = np.asarray(cond, bool)
        out = np.zeros(len(c), int)
        for i in np.flatnonzero(c):
            out[i] = (out[i - 1] if i > 0 and F.day[i] == F.day[i - 1] else 0) + 1
        return out

    return F.ind(("run", key), calc)


def run_ext(arr, run, how="min"):
    """연속 구간(자기 포함 run 봉) 안의 최솟값/최댓값."""
    a = np.asarray(arr, float)
    out = np.full(len(a), np.nan)
    for i in np.flatnonzero(run > 0):
        seg = a[i - run[i] + 1:i + 1]
        out[i] = seg.min() if how == "min" else seg.max()
    return out


def since_new_ext(F, side=1):
    """당일 신고가(side=1)·신저가(side=-1)를 만든 뒤 지난 봉 수. 개장 첫 봉은 치지 않는다(없으면 9999)."""

    def calc():
        b = bso(F)
        new = ((F.h > shf(HOD(F))) if side == 1 else (F.l < shf(LOD(F)))) & (b >= 1)
        out = np.full(len(F), 9999.0)
        cnt = 9999.0
        for i in range(len(F)):
            if b[i] == 0:
                cnt = 9999.0
            if new[i]:
                cnt = 0.0
            elif cnt < 9999:
                cnt += 1
            out[i] = cnt
        return out

    return F.ind(("snx", side), calc)


def CONS(F, nmin, nmax, frac=0.35):
    """횡보 창: 직전 N봉(현재 봉 제외)의 고저폭 <= frac x (창 시작 전까지의 당일 고저폭). 조건을 채우는 가장 긴 N.

    반환 (창 고가, 창 저가, N). 창이 없으면 N=0. SMB 목록 작성자의 '횡보' 수치 정의를 그대로 쓴 것이다.
    """

    def calc():
        n = len(F)
        b = bso(F)
        ch, cl, cn = np.full(n, np.nan), np.full(n, np.nan), np.zeros(n, int)
        hod, lod = HOD(F), LOD(F)
        for k in range(nmax, nmin - 1, -1):
            wh, wl = shf(rmax(F.h, k)), shf(rmin(F.l, k))
            drv = shf(hod, k + 1) - shf(lod, k + 1)
            ok = (b >= k + 1) & (wh - wl <= frac * drv) & (cn == 0)
            ch[ok], cl[ok], cn[ok] = wh[ok], wl[ok], k
        return ch, cl, cn

    return F.ind(("cons", nmin, nmax, frac), calc)


@strat("a_m2_bullflag_1m", "1분봉 불 플래그 (음봉 2~3개 뒤 첫 신고가 봉)", "가격 행동",
       "Ross Cameron(Warrior Trading) Bull Flag", 1,
       "최근 5봉 안에 당일 신고가가 나온 뒤 음봉이 2~3개 이어지고(그 저가가 모두 VWAP 위) 다음 봉이 직전 봉 고가를 넘으면 그 봉 종가 뒤 매수. "
       "손절=눌림 구간 최저가, 목표 2R 전량(원문은 절반 익절 후 본절). 매수 전용(출처가 매수 전용). "
       "해석: '충격파=5봉 안 신고가', 'VWAP 위' 조건은 목록 작성자의 수치화. 소형 급등주 선별은 확인 불가")
def a_m2(F):
    vw, _ = VW(F)
    red = RUN(F, F.c < F.o, "red")
    k = shf(red.astype(float))
    plow = shf(run_ext(F.l, red))
    above = shf(run_ext(F.l - vw, red)) > 0
    snh = since_new_ext(F, 1)
    imp = np.zeros(len(F), bool)
    for kk in (2, 3):
        imp |= (k == kk) & (shf(snh, kk + 1) <= 4) & (bso(F) >= kk + 2)
    L = imp & above & (F.h > shf(F.h))
    return Plan(build(F, L, None, stop_arr=(plow, plow), rr=2.0, tag="bflag1"), cooldown=3)


def _micro(F):
    """마이크로 풀백: 신고가 직후 1~3봉 쉬고(고가를 높이지 못한 봉) 직전 봉 고가를 넘는 첫 봉. (조건, 쉼 구간 저가)"""
    pause = RUN(F, (F.h <= shf(F.h)) & (bso(F) >= 1), "nohh")
    k = shf(pause.astype(float))
    plow = shf(run_ext(F.l, pause))
    snh = since_new_ext(F, 1)
    v3, v20 = rmean(F.v, 3), VMA(F, 20)
    strong = np.zeros(len(F), bool)
    for kk in (1, 2, 3):
        strong |= (k == kk) & (shf(snh, kk + 1) <= 1) & (shf(v3, kk + 1) > shf(v20, kk + 1)) & (bso(F) >= kk + 2)
    return strong & (F.h > shf(F.h)), plow


@strat("a_m3_micro_pullback", "마이크로 풀백 (1~3봉 쉼 뒤 첫 신고가 봉)", "가격 행동",
       "Ross Cameron(Warrior Trading) Micro Pullback", 1,
       "당일 신고가가 직전 2봉 안에 나왔고 그때의 3봉 평균 거래량이 20봉 평균보다 큰 상태에서, 고가를 높이지 못한 봉이 1~3개 이어진 뒤 "
       "직전 봉 고가를 넘는 첫 봉에서 매수. 손절=쉼 구간 저가, 목표 2R 전량. 매수 전용. "
       "해석: '강한 움직임'의 수치(신고가 2봉 이내·거래량)는 목록 작성자의 것")
def a_m3(F):
    L, plow = _micro(F)
    return Plan(build(F, L, None, stop_arr=(plow, plow), rr=2.0, tag="micro"), cooldown=3)


@strat("a_m5_vwap_break_pullback", "VWAP 돌파 후 마이크로 풀백", "VWAP",
       "Ross Cameron(Warrior Trading) VWAP 돌파", 1,
       "1분봉 종가가 VWAP을 아래에서 위로 넘은 뒤, 종가가 VWAP 위에 머문 채 고가를 높이지 못한 봉이 1~3개 나오고 그다음 직전 봉 고가를 넘는 첫 봉에서 매수. "
       "손절=쉼 구간 저가, 목표 2R. 매수 전용. 해석: 돌파 직후 쉬지 않고 3봉까지 더 오르는 것은 허용, 종가가 VWAP 아래로 내려가면 무효")
def a_m5(F):
    vw, _ = VW(F)
    sigs = []
    state, cont, pause, plow = 0, 0, 0, np.nan
    for i in range(1, len(F)):
        if F.day[i] != F.day[i - 1]:
            state = 0
            continue
        if state:
            if F.c[i] <= vw[i]:
                state = 0
            elif F.h[i] > F.h[i - 1]:
                if pause >= 1:
                    sigs.append(Sig(i=i, side=1, stop=float(plow), rr=2.0, tag="vwpb"))
                    state = 0
                else:
                    cont += 1
                    if cont > 3:
                        state = 0
            else:
                pause += 1
                plow = F.l[i] if pause == 1 else min(plow, F.l[i])
                if pause > 3:
                    state = 0
        if state == 0 and F.c[i] > vw[i] and F.c[i - 1] <= vw[i - 1]:
            state, cont, pause, plow = 1, 0, 0, np.nan
    return Plan(sigs, cooldown=3)


@strat("a_m6_macd_pullback", "MACD 필터 마이크로 풀백", "오실레이터",
       "Ross Cameron(Warrior Trading) MACD 사용법", 1,
       "a_m3_micro_pullback 과 같은 진입을 MACD(12,26,9)가 시그널 위이고 0 위일 때만 받는다. MACD가 시그널을 하향 교차하면 청산(그 전에 2R 목표·쉼 구간 저가 손절). "
       "그날 첫 신호 뒤 30분이 지나면 새 진입 없음. 매수 전용. 해석: 수치는 목록 작성자의 것")
def a_m6(F):
    trig, plow = _micro(F)
    m, sg, _ = MACD(F)
    L = trig & (m > sg) & (m > 0)
    first = pd.Series(np.where(L, F.tod, np.nan)).groupby(F.day).cummin().to_numpy()
    L = L & (F.tod <= first + 30)
    return Plan(build(F, L, None, stop_arr=(plow, plow), rr=2.0, tag="macdpb"), exit_long=xdn(m, sg), cooldown=3)


def _abcd(h, l, c, vw, day, k=2):
    """ABCD(매수 기준, 매도는 부호를 뒤집어 넣는다). 반환 [(봉, 손절, 목표)]"""
    n = len(c)
    out = []
    phs, pls = [], []
    start, used_b, dayhi = 0, -1, -np.inf
    for i in range(n):
        if i == 0 or day[i] != day[i - 1]:
            phs, pls, start, used_b, dayhi = [], [], i, -1, -np.inf
        dayhi = max(dayhi, h[i])
        j = i - k
        if j - k >= start:
            if h[j] >= h[j - k:i + 1].max():
                phs.append((j, h[j]))
            if l[j] <= l[j - k:i + 1].min():
                pls.append((j, l[j]))
        if not phs:
            continue
        bi, bp = phs[-1]
        if bi == used_b or bp < dayhi:
            continue
        ap = next((p for (q, p) in reversed(pls) if q < bi), None)
        if ap is None:
            continue
        seg = l[bi + 1:i + 1]
        ci = bi + 1 + int(np.argmin(seg))
        cp = l[ci]
        if cp > ap and cp > vw[ci] and 1 <= i - ci <= 3 and c[i] > h[i - 1] and c[i] < bp:
            out.append((i, cp - TICK2, bp))
            used_b = bi
    return out


@strat("a_a6_abcd", "ABCD 패턴 (C 눌림 확인 뒤 진입, 목표 B)", "가격 행동",
       "Bear Bull Traders(Andrew Aziz) ABCD", 1,
       "A=확정 스윙 저점(좌우 2봉), B=그 뒤의 당일 신고가(확정 스윙 고점), C=B 뒤의 눌림 저점으로 A보다 높고 VWAP 위. "
       "C 뒤 3봉 안에 종가가 직전 봉 고가를 넘는 첫 봉에서 매수. 손절=C-$0.02, 목표=B 전량(원문은 B에서 절반 익절 후 추적). 매도는 대칭. "
       "해석: 점 A·B·C의 정의와 확인 봉은 목록 작성자의 수치화. 기존 hod_break 는 D(당일 고가) 돌파만 본 것")
def a_a6(F):
    vw, _ = VW(F)
    sigs = [Sig(i=i, side=1, stop=float(st), target=float(tg), tag="abcd") for i, st, tg in _abcd(F.h, F.l, F.c, vw, F.day)]
    sigs += [Sig(i=i, side=-1, stop=float(-st), target=float(-tg), tag="abcd")
             for i, st, tg in _abcd(-F.l, -F.h, -F.c, -vw, F.day)]
    return Plan(sigs)


@strat("a_a7_ema9_20_2m", "2분봉 9/20 EMA 눌림 (20EMA 첫 터치)", "이동평균",
       "Bear Bull Traders 9/20 EMA 매매", 2,
       "2분봉. 직전 봉에서 종가>VWAP, 9EMA>20EMA, 두 선이 5봉 전보다 높고 (9EMA-20EMA)>=0.25xATR14 인 상태에서 11:00 전에 저가가 20EMA에 닿는 첫 봉 뒤 매수. "
       "목표=당일 고가(원문 2차 목표; 1차 목표인 9EMA 절반 익절은 생략), 청산=종가가 20EMA 아래로 0.5ATR 넘게 내려가거나 VWAP 아래로 마감(가격 손절 없음). 매도는 대칭. "
       "해석: 기울기·간격 수치와 청산 규칙은 목록 작성자의 것(출처에 손절 없음). 원문은 20EMA 지정가 매수인데 터치 봉이 끝난 뒤 다음 시가에 들어감")
def a_a7(F):
    vw, _ = VW(F)
    e9, e20, a = E(F, 9), E(F, 20), A(F)
    up = (e9 > e20) & (e9 > shf(e9, 5)) & (e20 > shf(e20, 5)) & (e9 - e20 >= 0.25 * a) & (F.c > vw)
    dn = (e9 < e20) & (e9 < shf(e9, 5)) & (e20 < shf(e20, 5)) & (e20 - e9 >= 0.25 * a) & (F.c < vw)
    w = win(F, 0, 90) & (bso(F) >= 6)
    L = first_per_day(F, shb(up) & (F.l <= e20) & w)
    Sx = first_per_day(F, shb(dn) & (F.h >= e20) & w)
    return Plan(no_stop(F, L, Sx, target=(HOD(F), LOD(F)), tag="ema920"),
                exit_long=(F.c < e20 - 0.5 * a) | (F.c < vw), exit_short=(F.c > e20 + 0.5 * a) | (F.c > vw), cutoff_tod=90)


@strat("a_a10_sma50_pullback", "1분봉 50SMA 눌림", "이동평균",
       "Bear Bull Traders TradeBook (50SMA 눌림)", 1,
       "종가가 10봉 연속 50SMA 위에 있다가 저가가 50SMA에 닿으면 준비. 그 뒤 5봉 안에 50SMA 위에서 양봉으로 마감한 봉이 나오고 바로 다음 봉이 그 고가를 넘으면 매수. "
       "손절=눌림 저가와 50SMA 중 낮은 쪽, 목표 3R. 매도는 대칭. 해석: '10봉 연속 위', '5봉 안'은 수치화")
def a_a10(F):
    ma = S(F, 50)
    sigs = []
    for side in (1, -1):
        h, l = (F.h, F.l) if side == 1 else (-F.l, -F.h)
        o, c, m = side * F.o, side * F.c, side * ma
        run = RUN(F, c > m, ("sma50side", side))
        state, t0, plow, g = 0, 0, np.nan, -1
        for i in range(1, len(F)):
            if F.day[i] != F.day[i - 1] or np.isnan(m[i]):
                state = 0
                continue
            if state == 0 and run[i - 1] >= 10 and l[i] <= m[i]:
                state, t0, plow, g = 1, i, l[i], -1
            if state == 1:
                plow = min(plow, l[i])
                if g == i - 1 and h[i] > h[i - 1]:
                    sigs.append(Sig(i=i, side=side, stop=float(side * min(plow, m[i])), rr=3.0, tag="sma50"))
                    state = 0
                elif i - t0 > 5:
                    state = 0
                elif c[i] > o[i] and c[i] > m[i]:
                    g = i
    return Plan(sigs, cooldown=5)


@strat("a_a11_vwap_engulf", "VWAP 바로 아래 장악형 (Bounce & Break)", "VWAP",
       "Bear Bull Traders 트레이더 Brendon 'VWAP Bounce & Break'", 1,
       "직전 봉 종가가 VWAP 아래 0.2% 이내이고 이번 봉이 상승 장악형(양봉 몸통이 직전 음봉 몸통을 감쌈)이면 종가에 매수. "
       "손절=최근 3봉 저가, 목표=당일 고가와 3R 중 가까운 쪽, 20분 지나면 청산. 매도는 VWAP 바로 위 하락 장악형으로 대칭. "
       "해석: 수치는 목록 작성자의 것. 추가 매수는 하지 않음")
def a_a11(F):
    vw, _ = VW(F)
    bo, bc = shf(F.o), shf(F.c)
    bull = (F.c > F.o) & (bc < bo) & (F.c >= bo) & (F.o <= bc)
    bear = (F.c < F.o) & (bc > bo) & (F.c <= bo) & (F.o >= bc)
    pv = shf(vw)
    nearL, nearS = (bc < pv) & (bc > pv * 0.998), (bc > pv) & (bc < pv * 1.002)
    stL, stS = rmin(F.l, 3), rmax(F.h, 3)
    tL = np.minimum(HOD(F), F.c + 3 * (F.c - stL))
    tS = np.maximum(LOD(F), F.c - 3 * (stS - F.c))
    ok = bso(F) >= 3
    return Plan(build(F, bull & nearL & ok, bear & nearS & ok, stop_arr=(stL, stS), rr=0, target=(tL, tS), max_hold=20,
                      tag="vwengulf"), cooldown=5)


@strat("a_s1_drive_pullback", "오프닝 드라이브 눌림 (첫 5분 강한 봉 뒤 첫 눌림)", "시가 범위 돌파",
       "SMB Capital Opening Drive", 1,
       "첫 5분봉의 몸통이 범위의 60% 이상이면 그 방향이 드라이브. 09:35~09:45에 고가를 높이지 못한 1분봉이 2~3개 이어지되 저가가 첫 5분 범위 중간과 VWAP 위를 지키고, "
       "다음 봉이 직전 봉 고가를 넘으면 매수. 손절=눌림 저가, 목표=눌림 저가+첫 5분 범위 폭. 하루 1회, 하락 드라이브는 대칭. "
       "해석: 수치 전부 목록 작성자의 것. 기존 open_drive 는 09:35 즉시 진입 판")
def a_s1(F):
    orh, orl = opening_range(F, 5)
    o0 = F.ctx["dopen"]
    c5 = pd.Series(np.where(F.tod == 4, F.c, np.nan)).groupby(F.day).transform("max").to_numpy()
    c5 = np.where(F.tod >= 5, c5, np.nan)
    ht, mid = orh - orl, (orh + orl) / 2
    vw, _ = VW(F)
    up, dn = (c5 - o0) >= 0.6 * ht, (o0 - c5) >= 0.6 * ht
    pbL = RUN(F, (F.h <= shf(F.h)) & (F.tod >= 5), "s1pbL")
    pbS = RUN(F, (F.l >= shf(F.l)) & (F.tod >= 5), "s1pbS")
    kL, kS = shf(pbL.astype(float)), shf(pbS.astype(float))
    lowL, hiS = shf(run_ext(F.l, pbL)), shf(run_ext(F.h, pbS, "max"))
    holdL = shf(run_ext(np.minimum(F.l - mid, F.l - vw), pbL)) > 0
    holdS = shf(run_ext(np.minimum(mid - F.h, vw - F.h), pbS)) > 0
    w = (F.tod >= 5) & (F.tod <= 14)
    L = first_per_day(F, up & w & (kL >= 2) & (kL <= 3) & holdL & (F.h > shf(F.h)))
    Sx = first_per_day(F, dn & w & (kS >= 2) & (kS <= 3) & holdS & (F.l < shf(F.l)))
    return Plan(build(F, L, Sx, stop_arr=(lowL, hiS), rr=0, target=(lowL + ht, hiS - ht), tag="drive"), cutoff_tod=15)


@strat("a_s2_gap_give_go", "Gap Give and Go (갭 뒤 짧은 횡보 돌파)", "시간·갭",
       "SMB Capital Gap Give and Go (출처 미확인 사본)", 1,
       "갭 상승 1% 이상인 날, 09:45 전에 3~7봉 횡보(고저폭이 그 전 당일 고저폭의 35% 이하)가 생기고 그 고가를 넘으면 매수. "
       "횡보 저가가 전일 종가나 프리장 저가 아래면 쉼. 손절=횡보 저가-$0.02, 목표 2R, 하루 2회까지. "
       "해석: 횡보 정의와 2R 목표는 목록 작성자의 것(출처에 목표 없음). 갭 하락일의 대칭 매도는 출처에 없는 확장")
def a_s2(F):
    ch, cl, cn = CONS(F, 3, 7)
    gap, pdc, pml, pmh = F.ctx["gap"], F.ctx["pdc"], F.ctx["pml"], F.ctx["pmh"]
    early = win(F, 0, 15) & (cn > 0)
    L = first_n_per_day(F, (gap >= 0.01) & early & (F.h > ch) & (cl >= pdc) & ~(cl < pml), 2)
    Sx = first_n_per_day(F, (gap <= -0.01) & early & (F.l < cl) & (ch <= pdc) & ~(ch > pmh), 2)
    return Plan(build(F, L, Sx, stop_arr=(cl - TICK2, ch + TICK2), rr=2.0, tag="ggg"), cooldown=2, cutoff_tod=15)


@strat("a_s3_hitchhiker", "Hitchhiker (개장 드라이브 뒤 상단 횡보 돌파)", "가격 행동",
       "SMB Capital Hitchhiker Scalp 치트시트", 1,
       "09:59 전에 시작된 5~20봉 횡보(고저폭이 그 전 당일 고저폭의 35% 이하)의 저가가 당일 범위의 상위 1/3에 있을 때, 횡보 고가를 넘는 첫 봉에서 매수. "
       "손절=횡보 저가-$0.02, 목표 2R 전량(원문은 분할 청산, 치트시트의 평균 손익비 1.9:1에 맞춤). 하루 1회(먼저 나온 방향), 매도는 하위 1/3 횡보 이탈로 대칭. "
       "해석: 횡보의 수치 정의는 목록 작성자의 것")
def a_s3(F):
    ch, cl, cn = CONS(F, 5, 20)
    hod1, lod1 = shf(HOD(F)), shf(LOD(F))
    r = hod1 - lod1
    ok = (cn > 0) & ((F.tod - cn) < 29)
    L, Sx = earliest_side(F, ok & (cl > lod1 + 2 / 3 * r) & (F.h > ch), ok & (ch < hod1 - 2 / 3 * r) & (F.l < cl))
    return Plan(build(F, L, Sx, stop_arr=(cl - TICK2, ch + TICK2), rr=2.0, tag="hitch"))


@strat("a_s4_spencer", "Spencer (20봉 이상 상단 횡보 돌파)", "가격 행동",
       "SMB Capital Spencer Scalp (사본)", 1,
       "20~40봉 횡보(고저폭이 그 전 당일 고저폭의 35% 이하)의 저가가 당일 범위 상위 1/3에 있을 때 횡보 고가를 넘으면 매수. "
       "손절=횡보 저가-$0.02, 목표=횡보 고가+횡보 폭의 2배(원문은 1·2·3배에서 3분할). 하루 2회까지, 매도는 대칭. "
       "해석: 손절·목표는 목록 작성자의 미확인 기억")
def a_s4(F):
    ch, cl, cn = CONS(F, 20, 40)
    hod1, lod1 = shf(HOD(F)), shf(LOD(F))
    r = hod1 - lod1
    L = first_n_per_day(F, (cn > 0) & (cl > lod1 + 2 / 3 * r) & (F.h > ch), 2)
    Sx = first_n_per_day(F, (cn > 0) & (ch < hod1 - 2 / 3 * r) & (F.l < cl), 2)
    w = ch - cl
    return Plan(build(F, L, Sx, stop_arr=(cl - TICK2, ch + TICK2), rr=0, target=(ch + 2 * w, cl - 2 * w), tag="spencer"), cooldown=10)


@strat("a_s6_rubberband", "RubberBand (시가에서 3ATR 벌어진 뒤 반등 봉)", "가격 행동",
       "SMB Capital RubberBand Scalp 치트시트", 1,
       "종가<VWAP이고 (시가-당일 저가)>=3x5분봉 ATR14 이며 직전 5봉 하락폭이 그 앞 5봉 하락폭보다 큰 상태에서(당일 저가가 최근 3봉 안), "
       "고가가 앞선 2봉의 고가를 모두 넘는 양봉이 나오면 매수. 손절=당일 저가-$0.02, 목표 2R 전량(원문은 1R·2R·VWAP 3분할). "
       "10:00~10:45, 11:00~14:00만, 하루 2회까지, 매도는 대칭. "
       "해석: ATR 기준이 출처에 없어 5분봉 ATR을 씀(일봉 ATR의 3배는 ETF에서 사실상 불가능). 가속의 정의는 목록 작성자의 것")
def a_s6(F):
    vw, _ = VW(F)
    a5 = HTF(F, 5, N(_bt.atr(AGG(F, 5)["df"], 14)))
    o0, lod, hod = F.ctx["dopen"], LOD(F), HOD(F)
    d1, d2 = shf(F.c, 5) - F.c, shf(F.c, 10) - shf(F.c, 5)
    accL, accS = shb((d1 > d2) & (d1 > 0)), shb((d1 < d2) & (d1 < 0))
    snapL = (F.c > F.o) & (F.h > shf(F.h)) & (F.h > shf(F.h, 2))
    snapS = (F.c < F.o) & (F.l < shf(F.l)) & (F.l < shf(F.l, 2))
    w = (win(F, 30, 76) | win(F, 90, 271)) & (bso(F) >= 11)
    L = (F.c < vw) & (o0 - lod >= 3 * a5) & accL & snapL & (lod == rmin(F.l, 3)) & w
    Sx = (F.c > vw) & (hod - o0 >= 3 * a5) & accS & snapS & (hod == rmax(F.h, 3)) & w
    L, Sx = first_n_per_day(F, L, 2), first_n_per_day(F, Sx, 2)
    return Plan(build(F, L, Sx, stop_arr=(lod - TICK2, hod + TICK2), rr=2.0, tag="rubber"), cooldown=5)


@strat("a_s7_backside", "Back$ide (VWAP 아래 고점·저점 상승 뒤 VWAP까지)", "VWAP",
       "SMB Capital Back$ide Scalp (사본)", 1,
       "10:00~13:30, 종가가 VWAP 아래·9EMA 위. 확정 스윙(좌우 2봉)으로 고점 상승(최근 스윙 고점>그 전 고점) 뒤 저점 상승(최근 스윙 저점>그 전 저점)이 확인되고 "
       "종가가 최근 스윙 고점을 넘으면 매수. 조건: (VWAP-종가)>=(종가-당일 저가). 손절=최근 스윙 저점-$0.02, 목표=신호 시점의 VWAP 전량. 하루 2회까지, 매도는 대칭. "
       "해석: 스윙 판정과 진입 봉은 목록 작성자의 수치화. 스윙 고점 돌파 '즉시'가 아니라 종가 확인 뒤 진입")
def a_s7(F):
    P = PIV(F, 2)
    vw, _ = VW(F)
    e9, lod, hod = E(F, 9), LOD(F), HOD(F)
    w = win(F, 30, 241)
    seqL = (P["ph1"] > P["ph2"]) & (P["pl1"] > P["pl2"]) & (P["pl1_i"] > P["ph1_i"])
    seqS = (P["pl1"] < P["pl2"]) & (P["ph1"] < P["ph2"]) & (P["ph1_i"] > P["pl1_i"])
    L = seqL & xup(F.c, P["ph1"]) & (F.c < vw) & (F.c > e9) & (vw - F.c >= F.c - lod) & w
    Sx = seqS & xdn(F.c, P["pl1"]) & (F.c > vw) & (F.c < e9) & (F.c - vw >= hod - F.c) & w
    L, Sx = first_n_per_day(F, L, 2), first_n_per_day(F, Sx, 2)
    return Plan(build(F, L, Sx, stop_arr=(P["pl1"] - TICK2, P["ph1"] + TICK2), rr=0, target=(vw, vw), tag="backside"), cooldown=5)


def _second_chance(F, side):
    h, l = (F.h, F.l) if side == 1 else (-F.l, -F.h)
    o, c = side * F.o, side * F.c
    ext = HOD(F) if side == 1 else -LOD(F)
    levels = [side * F.ctx["pmh" if side == 1 else "pml"], side * F.ctx["pdh" if side == 1 else "pdl"],
              np.where((shf(ext) == shf(ext, 16)) & (bso(F) >= 16), shf(ext), np.nan)]
    out = []
    for lv in levels:
        state, L0, pbh, t0, touched = 0, np.nan, np.nan, 0, False
        for i in range(1, len(F)):
            if F.day[i] != F.day[i - 1]:
                state = 0
            if state == 0:
                x = lv[i]
                if not np.isnan(x) and c[i] > x and c[i - 1] <= x:
                    state, L0, pbh, t0, touched = 1, x, h[i], i, False
                continue
            if c[i] < L0 or i - t0 > 30:
                state = 0
                continue
            if not touched:
                if l[i] <= L0 + 0.03:
                    touched = True
                else:
                    pbh = max(pbh, h[i])
            if touched and c[i] > o[i]:
                out.append(Sig(i=i, side=side, stop=float(side * (l[i] - TICK2)), target=float(side * pbh), tag="2ndch"))
                state = 0
    return out


@strat("a_s8_second_chance", "Second Chance (돌파한 저항을 되짚은 뒤 전환 봉)", "기준 가격",
       "SMB Capital Second Chance Scalp 치트시트", 1,
       "저항=프리장 고가, 전일 고가, 15봉 넘게 깨지지 않은 당일 고가. 1분봉 종가가 저항을 넘은 뒤, 이후 봉의 저가가 저항+$0.03 안으로 내려오되 종가가 저항 아래로 내려가지 않고, "
       "되짚은 뒤 처음 나오는 양봉 종가에 매수. 손절=그 봉 저가-$0.02, 목표=돌파 뒤 고점 전량(원문은 절반 익절 뒤 9EMA 종가 이탈까지 보유). 돌파 뒤 30봉 안에만, 매도는 대칭. "
       "해석: 수치는 목록 작성자의 것")
def a_s8(F):
    return Plan(_second_chance(F, 1) + _second_chance(F, -1), cooldown=3)


@strat("a_s10_vwap_flip", "VWAP Flip (강한 봉으로 VWAP을 넘음)", "VWAP",
       "SMB Capital Offsides: VWAP Flip (제3자 정리)", 1,
       "직전 종가가 VWAP 아래였는데 이번 봉이 몸통>=최근 20봉 평균 몸통의 1.5배이고 종가가 VWAP보다 0.1xATR14 이상 위에서 끝나면 종가에 매수. "
       "손절=최근 확정 스윙 저점(좌우 2봉), 목표 1R. 매도는 대칭. 해석: '강한 봉'의 수치는 목록 작성자의 것")
def a_s10(F):
    vw, _ = VW(F)
    a, P = A(F), PIV(F, 2)
    ab = np.abs(body(F))
    strong = (ab >= 1.5 * shf(rmean(ab, 20))) & (bso(F) >= 1)
    L = strong & (F.c >= vw + 0.1 * a) & (shf(F.c) < shf(vw))
    Sx = strong & (F.c <= vw - 0.1 * a) & (shf(F.c) > shf(vw))
    return Plan(build(F, L, Sx, stop_arr=(P["pl1"], P["ph1"]), rr=1.0, tag="vwflip"), cooldown=3)


# ============================================================ 6. 기계식 지표 조합 (공개 Pine 코드의 조건을 옮긴 것)
def HMAF(F, n):
    return F.ind(("a_hma", n), lambda: N(_bt.hma(F.C, n)))


def swing_stops(F):
    """'최근 스윙 저점/고점' 손절: 확정 피벗(좌우 2봉)이 종가의 바른 쪽에 있으면 그것, 아니면 최근 10봉 저/고가."""
    P = PIV(F, 2)
    return (np.where(P["pl1"] < F.c, P["pl1"], rmin(F.l, 10)), np.where(P["ph1"] > F.c, P["ph1"], rmax(F.h, 10)))


def STC(F, length=80, fast=27, slow=50, factor=0.5):
    """Schaff Trend Cycle (MACD를 두 번 스토캐스틱 처리하고 factor 로 평활)."""

    def calc():
        m = N(_bt.ema(F.C, fast)) - N(_bt.ema(F.C, slow))

        def one(x):
            lo, hi = rmin(x, length), rmax(x, length)
            out = np.full(len(x), np.nan)
            f = p = np.nan
            for i in range(len(x)):
                if np.isnan(lo[i]):
                    continue
                r = hi[i] - lo[i]
                if r > 0:
                    f = (x[i] - lo[i]) / r * 100
                if np.isnan(f):
                    continue
                p = f if np.isnan(p) else p + factor * (f - p)
                out[i] = p
            return out

        return one(one(m))

    return F.ind(("stc", length, fast, slow, factor), calc)


def PSAR_PINE(F, start, inc, mx):
    """TradingView ta.sar(start, inc, max) 와 같은 계산(가속 계수가 start 로 시작)."""

    def calc():
        h, l, c = F.h, F.l, F.c
        n = len(c)
        out = np.full(n, np.nan)
        below, mm, acc, res = True, np.nan, start, np.nan
        for i in range(1, n):
            first = False
            if i == 1:
                if c[1] > c[0]:
                    below, mm, res = True, h[1], l[0]
                else:
                    below, mm, res = False, l[1], h[0]
                first, acc = True, start
            res = res + acc * (mm - res)
            if below:
                if res > l[i]:
                    first, below, res, mm, acc = True, False, max(h[i], mm), l[i], start
            elif res < h[i]:
                first, below, res, mm, acc = True, True, min(l[i], mm), h[i], start
            if not first:
                if below and h[i] > mm:
                    mm, acc = h[i], min(acc + inc, mx)
                elif not below and l[i] < mm:
                    mm, acc = l[i], min(acc + inc, mx)
            if below:
                res = min(res, l[i - 1], l[i - 2] if i > 1 else l[i - 1])
            else:
                res = max(res, h[i - 1], h[i - 2] if i > 1 else h[i - 1])
            out[i] = res
        return out

    return F.ind(("psar_pine", start, inc, mx), calc)


def ADX_SMA(F, n=14):
    """Wilder 누적합으로 만든 DI 에서 DX 를 구하고 SMA 로 평균한 ADX (Braid Filter 전략 코드의 방식)."""

    def calc():
        tr = N(true_range(F.df))
        up, dn = F.h - shf(F.h), shf(F.l) - F.l
        pdm = np.where((up > dn) & (up > 0), up, 0.0)
        mdm = np.where((dn > up) & (dn > 0), dn, 0.0)

        def wsum(x):
            out = np.zeros(len(x))
            s = 0.0
            for i in range(len(x)):
                s = s - s / n + (0.0 if np.isnan(x[i]) else x[i])
                out[i] = s
            return out

        st, sp, sm = wsum(tr), wsum(pdm), wsum(mdm)
        with np.errstate(divide="ignore", invalid="ignore"):
            pdi, mdi = 100 * sp / st, 100 * sm / st
            dx = 100 * np.abs(pdi - mdi) / (pdi + mdi)
        return N(pd.Series(dx).rolling(n).mean())

    return F.ind(("adx_sma", n), calc)


def HALFTREND(F, amp=2):
    """HalfTrend(everget) 의 추세 상태: 0=상승, 1=하락. 매수 화살표 = 1 -> 0 으로 바뀌는 봉."""

    def calc():
        h, l, c = F.h, F.l, F.c
        n = len(c)
        hp, lp, hm, lm = rmax(h, amp), rmin(l, amp), rmean(h, amp), rmean(l, amp)
        trend = np.zeros(n, int)
        t = nt = 0
        maxlow, minhigh = l[0], h[0]
        for i in range(1, n):
            if not np.isnan(hp[i]):
                if nt == 1:
                    maxlow = max(lp[i], maxlow)
                    if hm[i] < maxlow and c[i] < l[i - 1]:
                        t, nt, minhigh = 1, 0, hp[i]
                else:
                    minhigh = min(hp[i], minhigh)
                    if lm[i] > minhigh and c[i] > h[i - 1]:
                        t, nt, maxlow = 0, 1, lp[i]
            trend[i] = t
        return trend

    return F.ind(("halftrend", amp), calc)


def HBO_OS(F, length=11, mult=2.0):
    """Hull Butterfly Oscillator(LuxAlgo) 의 상태 os: +1(상승 전환), -1(하락 전환), 0(기준선 교차 뒤)."""

    def calc():
        sl, hl = int(length / 2), int(np.sqrt(length))
        den1, den2, den3 = sl * (sl + 1) / 2, length * (length + 1) / 2, hl * (hl + 1) / 2
        cc = np.array([2 * max(sl - i, 0) / den1 - (length - i) / den2 for i in range(length)])
        hc = np.convolve(cc, np.array([(hl - j) / den3 for j in range(hl)]))
        m, n = len(hc), len(F)
        hso = (np.convolve(F.c, hc) - np.convolve(F.c, hc[::-1]))[:n]
        hso[:m - 1] = np.nan
        cmean = np.cumsum(np.nan_to_num(np.abs(hso))) / np.maximum(np.arange(n), 1) * mult
        out = np.zeros(n)
        os_ = 0
        for i in range(m, n):
            a, b, cm, cp = hso[i], hso[i - 1], cmean[i], cmean[i - 1]
            if ((a > cm) != (b > cp)) or ((a > -cm) != (b > -cp)):
                os_ = 0
            elif a < b and a > cm:
                os_ = -1
            elif a > b and a < -cm:
                os_ = 1
            out[i] = os_
        return out

    return F.ind(("hbo", length, mult), calc)


@strat("a_y4_tradepro_3ema_srsi", "3 EMA(8/14/50) + Stoch RSI + ATR 청산", "오실레이터",
       "Trade Pro '3 EMA + Stoch RSI + ATR' (Pine 포트)", 15,
       "15분봉(출처 권장 15·30분). Stoch RSI(3,3,14,14)의 %K가 직전 봉에서 %D를 상향 교차했고 10<=%K<=60, EMA8>EMA14>EMA50, 종가>EMA8 이면 매수. "
       "손절=종가-3xATR14, 목표=종가+1xATR14(코드 기본값 그대로; 손익비 1:3 역방향). 매도: 하향 교차, 40<=%K<=95, EMA50>EMA14>EMA8, 종가<EMA8. "
       "해석: 원 코드는 신호 봉 시가 기준인데 진입가에 가까운 종가 기준으로 계산")
def a_y4(F):
    k, d = SRSI(F)
    e8, e14, e50, a = E(F, 8), E(F, 14), E(F, 50), A(F)
    xu = (shf(k) >= shf(d)) & (shf(k, 2) <= shf(d, 2))
    xd = (shf(k) <= shf(d)) & (shf(k, 2) >= shf(d, 2))
    L = xu & (k >= 10) & (k <= 60) & (e8 > e14) & (e14 > e50) & (F.c > e8)
    Sx = xd & (k >= 40) & (k <= 95) & (e50 > e14) & (e14 > e8) & (F.c < e8)
    return Plan(build(F, L, Sx, stop_arr=(F.c - 3 * a, F.c + 3 * a), rr=0, target=(F.c + a, F.c - a), tag="tp3ema"))


@strat("a_y5_tradepro_2ema_srsi", "2 EMA(50/200) + Stoch RSI 저점 상승 + ATR 손절", "오실레이터",
       "Trade Pro '2 EMA + Stoch RSI + ATR' (Pine 포트)", 5,
       "5분봉(해석: 출처에 봉 주기 없음). EMA50>EMA200 인 동안 종가<EMA50 이고 Stoch RSI %K<20 이면 준비(진입하거나 EMA가 역전될 때까지 유지). "
       "그 뒤 %K가 %D를 상향 교차하고, %K의 최근 피벗 저점(좌우 1봉, 1봉 뒤 확정)이 그 전 피벗 저점보다 높으면 매수. "
       "손절=저가-0.7xEMA(TR,14), 목표=2R. 매도는 대칭(%K>80, 피벗 고점 하락). 원 코드의 '1R 도달 시 본절 이동'은 엔진에 없어 생략")
def a_y5(F):
    k, d = SRSI(F)
    e50, e200 = E(F, 50), E(F, 200)
    atre = F.ind("atr_ema14", lambda: N(_bt.ema(true_range(F.df), 14)))
    sigs = []
    armL = armS = False
    pl1 = pl2 = ph1 = ph2 = np.nan
    for i in range(2, len(F)):
        if np.isnan(k[i - 2]) or np.isnan(d[i - 1]) or np.isnan(e200[i]) or np.isnan(atre[i]):
            continue
        if k[i - 1] < k[i - 2] and k[i - 1] < k[i]:
            pl2, pl1 = pl1, k[i - 1]
        if k[i - 1] > k[i - 2] and k[i - 1] > k[i]:
            ph2, ph1 = ph1, k[i - 1]
        bull, bear = e50[i] > e200[i], e50[i] < e200[i]
        wasL, wasS = armL and bull, armS and bear
        armL, armS = wasL, wasS
        if wasL and k[i] > d[i] and k[i - 1] <= d[i - 1] and pl1 > pl2:
            st = F.l[i] - 0.7 * atre[i]
            sigs.append(Sig(i=i, side=1, stop=float(st), target=float(F.c[i] + 2 * (F.c[i] - st)), tag="tp2ema"))
            armL = False
        elif bull and F.c[i] < e50[i] and k[i] < 20:
            armL = True
        if wasS and k[i] < d[i] and k[i - 1] >= d[i - 1] and ph1 < ph2:
            st = F.h[i] + 0.7 * atre[i]
            sigs.append(Sig(i=i, side=-1, stop=float(st), target=float(F.c[i] - 2 * (st - F.c[i])), tag="tp2ema"))
            armS = False
        elif bear and F.c[i] > e50[i] and k[i] > 80:
            armS = True
    return Plan(sigs)


@strat("a_y10_utbot_stc_hull", "UT Bot + STC + Hull (5분봉)", "추세 지표",
       "My Trading Journey 'ULTIMATE Scalping' / Strategy Myth-Busting #1", 5,
       "5분봉. UT Bot(key 2, ATR 6)의 마지막 신호가 매수 상태이고 STC(80,27,50,0.5)가 25 아래에서 상승 중이며 Hull(HMA55)이 2봉 전보다 높으면(초록) 매수 — "
       "조건이 처음 모두 참이 되는 봉에서 진입. 매도는 대칭(STC 75 위에서 하락, Hull 빨강, UT 매도 상태). "
       "해석: 원 스크립트의 손절·익절은 자리표시(15%/100%)라 목록 작성자의 대안인 '10봉 저가 손절, 1.5R'을 씀")
def a_y10(F):
    _, pos = F.ind(("a_ut", 2.0, 6), lambda: tuple(N(x) for x in _bt.ut_bot(F.df, 2.0, 6)))
    stc, hull = STC(F), HMAF(F, 55)
    cL = (stc > shf(stc)) & (stc < 25) & (hull > shf(hull, 2)) & (pos > 0)
    cS = (stc < shf(stc)) & (stc > 75) & (hull < shf(hull, 2)) & (pos < 0)
    return Plan(build(F, cL & ~shb(cL), cS & ~shb(cS), stop="swing10", rr=1.5, tag="utstc"))


@strat("a_y11_braid_adx", "Braid Filter + ADX + EMA100 (15분봉)", "추세 지표",
       "Strategy Myth-Busting #2 (Braid Filter+ADX+EMA-Trend)", 15,
       "15분봉. Braid Filter: EMA(종가,3)·EMA(시가,7)·EMA(종가,14)의 최대-최소 간격이 ATR14의 40%보다 크고 EMA(종가,3)>EMA(시가,7)이면 초록. "
       "새 초록 봉이 나오고 hlc3>=EMA100, ADX(14; DX의 단순평균)>20 이면서 두 봉 연속 3.5 넘게 상승하면 매수. 매도는 빨강·EMA100 아래로 대칭. "
       "손절=최근 10봉 저가(원문 '이동평균 또는 최근 스윙 저점'), 목표 1.5R. 해석: 초록 봉 정의는 표준 Braid Filter 정의를 따름")
def a_y11(F):
    ma1, ma2, ma3 = E(F, 3), F.ind("ema_open7", lambda: N(_bt.ema(F.O, 7))), E(F, 14)
    dif = np.maximum(np.maximum(ma1, ma2), ma3) - np.minimum(np.minimum(ma1, ma2), ma3)
    flt = A(F) * 0.4
    green, red = (ma1 > ma2) & (dif > flt), (ma2 > ma1) & (dif > flt)
    e100, hlc3, ax = E(F, 100), (F.h + F.l + F.c) / 3, ADX_SMA(F)
    ok = (ax > 20) & (shf(ax, 2) + 3.5 < shf(ax)) & (shf(ax) + 3.5 < ax)
    return Plan(build(F, green & ~shb(green) & (hlc3 >= e100) & ok, red & ~shb(red) & (hlc3 < e100) & ok,
                      stop="swing10", rr=1.5, tag="braid"))


@strat("a_y12_bb_buy_st", "BB 중심선(42) 교차 + AO + SuperTrend", "추세 지표",
       "Strategy Myth-Busting #3 (BB_BUY+SuperTrend)", 5,
       "5분봉(해석: 출처에 봉 주기 없음). EMA10이 SMA42(볼린저 중심선)를 상향 교차하고 종가>SMA42, AO 변형(SMA(hl2,10)-SMA(hl2,77))이 직전 봉보다 크고 SuperTrend(10,3)이 상승이면 매수. "
       "매도는 대칭. 원 스크립트에 손절·익절이 없어(자리표시 999%) 반대 신호에 반전하고 그 밖에는 장 마감 청산")
def a_y12(F):
    basis, e10 = S(F, 42), E(F, 10)
    hl2 = (F.h + F.l) / 2
    ao = rmean(hl2, 10) - rmean(hl2, 77)
    _, sd = ST(F, 10, 3.0)
    L = xup(e10, basis) & (F.c > basis) & (ao > shf(ao)) & (sd > 0)
    Sx = xdn(e10, basis) & (F.c < basis) & (ao < shf(ao)) & (sd < 0)
    return Plan(no_stop(F, L, Sx, tag="bbbuy"), reverse=True)


@strat("a_y14_hull_lsma", "Hull Suite + LSMA 교차 (1분봉, 1:4)", "이동평균",
       "Strategy Myth-Busting #9 (HullSuite+LSMA, 'Profit Now' 1분 스캘핑)", 1,
       "1분봉. Hull(HMA55)이 빨강(2봉 전 이하)일 때 LSMA(선형회귀 25)가 Hull을 상향 교차하면 매수, Hull이 초록일 때 하향 교차하면 매도. "
       "손절=최근 스윙 저점/고점(확정 피벗, 없으면 10봉 저/고가), 목표 4R. Myth-Busting #4(같은 교차, 종가가 Hull 위일 것, 5R)는 따로 만들지 않음")
def a_y14(F):
    lsma = F.ind(("lsma", 25), lambda: N(rolling_linreg_last(F.C, 25)))
    hull = HMAF(F, 55)
    return Plan(build(F, xup(lsma, hull) & (hull <= shf(hull, 2)), xdn(lsma, hull) & (hull > shf(hull, 2)),
                      stop_arr=swing_stops(F), rr=4.0, tag="hulllsma"))


@strat("a_y15_psar_ma_sqz_hvi", "PSAR + 200EMA/50SMA + Squeeze Momentum + HawkEye 거래량", "추세 지표",
       "TradeIQ 스캘핑 / Strategy Myth-Busting #6 (PSAR+MA+SQZMOM+HVI)", 5,
       "5분봉(해석: 스크립트는 1·3·5분봉용 PSAR 설정만 밝힘). PSAR(시작 0.02, 증가 0.02, 최대 0.005 — 스크립트의 단기봉 설정)이 가격 아래로 바뀌는 봉에서 "
       "종가>EMA200, 종가>SMA50, SMA50>EMA200, Squeeze Momentum(20,2.0,20,1.5) 값>0, HawkEye 거래량 초록(종가>직전 봉 중간값 등)이면 매수. 매도는 대칭. "
       "해석: 손절·익절이 자리표시라 손절=PSAR 점, 목표 1.5R을 씀. 이동평균 조건은 스크립트 주석(가격이 두 이동평균 아래)이 아니라 실제 코드 조건을 따름")
def a_y15(F):
    sar = PSAR_PINE(F, 0.02, 0.02, 0.005)
    up = sar < F.c
    valid = ~np.isnan(sar) & ~np.isnan(shf(sar))
    e200, s50 = E(F, 200), S(F, 50)
    _, mom = F.ind(("a_sqz", 20, 2.0, 20, 1.5), lambda: tuple(N(x) for x in _bt.squeeze_momentum(F.df)))
    r = F.h - F.l
    ra, va = rmean(r, 200), rmean(F.v, 200)
    mid1 = shf((F.h + F.l) / 2)
    g = (F.c > mid1) | ((F.h > shf(F.h)) & (r < ra / 1.5) & (F.v < va)) | ((F.l < shf(F.l)) & (r < ra / 1.5) & (F.v > va))
    L = valid & up & ~shb(up) & (F.c > e200) & (F.c > s50) & (s50 > e200) & (mom > 0) & g
    Sx = valid & ~up & shb(up) & (F.c < e200) & (F.c < s50) & (s50 < e200) & (mom < 0) & (F.c < mid1)
    return Plan(build(F, L, Sx, stop_arr=(sar, sar), rr=1.5, tag="psarhvi"))


@strat("a_y17_halftrend_hbo", "HalfTrend + Hull Butterfly (5분봉)", "추세 지표",
       "Strategy Myth-Busting #20 (HalfTrend+HullButterfly)", 5,
       "5분봉. Hull Butterfly Oscillator(길이 11, 배수 2)의 상태가 +1로 바뀐 뒤 3봉 안에 HalfTrend(진폭 2)가 매수 화살표(하락->상승 전환)를 내면 매수. 매도는 대칭. "
       "손절=최근 스윙 저점/고점(확정 피벗, 없으면 10봉 저/고가), 목표 1.5R")
def a_y17(F):
    tr = HALFTREND(F, 2).astype(float)
    os_ = HBO_OS(F, 11, 2.0)
    buy, sell = (tr == 0) & (shf(tr) == 1), (tr == 1) & (shf(tr) == 0)
    hL, hS = (os_ == 1) & (shf(os_) != 1), (os_ == -1) & (shf(os_) != -1)
    return Plan(build(F, buy & (rmax(hL.astype(float), 4) > 0), sell & (rmax(hS.astype(float), 4) > 0),
                      stop_arr=swing_stops(F), rr=1.5, tag="hthbo"))


@strat("a_y18_ema_dpo", "EMA 12/40 교차 + DPO", "이동평균",
       "Trade with Pat / Strategy Myth-Busting #23 (2xEMA+DPO)", 5,
       "5분봉(해석: 출처에 봉 주기 없음). EMA12가 EMA40을 상향 교차하고 DPO(21; 종가-11봉 전의 SMA21)가 최근 3봉 모두 0보다 크면 매수, 반대면 매도. "
       "손절=최근 스윙 저점/고점, 목표 2.5R")
def a_y18(F):
    e12, e40 = E(F, 12), E(F, 40)
    dpo = F.c - shf(S(F, 21), 11)
    pos = (dpo > 0) & (shf(dpo) > 0) & (shf(dpo, 2) > 0)
    neg = (dpo < 0) & (shf(dpo) < 0) & (shf(dpo, 2) < 0)
    return Plan(build(F, xup(e12, e40) & pos, xdn(e12, e40) & neg, stop_arr=swing_stops(F), rr=2.5, tag="emadpo"))


@strat("a_t14_halftrend", "HalfTrend 화살표 반전", "추세 지표",
       "TradingView 'HalfTrend' (everget)", 1,
       "1분봉. HalfTrend(진폭 2)가 상승으로 바뀌면 매수, 하락으로 바뀌면 매도(반전 매매, 손절·익절 없음, 장 마감 청산). 해석: 지표의 화살표를 그대로 매매하는 가장 흔한 사용법")
def a_t14(F):
    tr = HALFTREND(F, 2).astype(float)
    return Plan(no_stop(F, (tr == 0) & (shf(tr) == 1), (tr == 1) & (shf(tr) == 0), tag="halftrend"), reverse=True)


# ------------------------------------------------------------ 지표 (2)
def CORAL(F, sm=25, cd=0.4):
    """Coral Trend (6단 지수평활 조합). 초기값은 첫 종가(원 코드는 0에서 시작해 초반에 왜곡됨)."""

    def calc():
        di = (sm - 1.0) / 2.0 + 1.0
        c1 = 2 / (di + 1.0)
        c2 = 1 - c1
        c3 = 3.0 * (cd * cd + cd ** 3)
        c4 = -3.0 * (2.0 * cd * cd + cd + cd ** 3)
        c5 = 3.0 * cd + 1.0 + cd ** 3 + 3.0 * cd * cd
        x = F.c
        st = [x[0]] * 6
        out = np.empty(len(x))
        for t in range(len(x)):
            v = x[t]
            for j in range(6):
                st[j] = c1 * v + c2 * st[j]
                v = st[j]
            out[t] = -cd ** 3 * st[5] + c3 * st[4] + c4 * st[3] + c5 * st[2]
        return out

    return F.ind(("coral", sm, cd), calc)


def LAGRSI(F, alpha=0.2):
    """Laguerre RSI (4단 라게르 필터, 0~100). 초기값은 첫 종가."""

    def calc():
        g = 1 - alpha
        x = F.c
        out = np.zeros(len(x))
        L0 = L1 = L2 = L3 = x[0]
        for i in range(len(x)):
            p0, p1, p2 = L0, L1, L2
            L0 = (1 - g) * x[i] + g * p0
            L1 = -g * L0 + p0 + g * L1
            L2 = -g * L1 + p1 + g * L2
            L3 = -g * L2 + p2 + g * L3
            cu = max(L0 - L1, 0) + max(L1 - L2, 0) + max(L2 - L3, 0)
            cdn = max(L1 - L0, 0) + max(L2 - L1, 0) + max(L3 - L2, 0)
            out[i] = 100 * cu / (cu + cdn) if cu + cdn else 0.0
        return out

    return F.ind(("lagrsi", alpha), calc)


@strat("a_y21_ssl_qqe_wae", "SSL Hybrid 기준선 + QQE MOD + Waddah Attar (5분봉)", "추세 지표",
       "Daily Investments (fpemehd 'Sniper' Pine 포트)", 5,
       "5분봉. 종가>기준선(EMA30; 이 포트의 SSL Hybrid 기준선), QQE MOD(RSI 6, 평활 5, 계수 3, 볼린저 50x0.35)의 두 막대가 이번 봉에 함께 강세로 바뀌고 "
       "(평활 RSI-50>3 이고 >상단 밴드), Waddah Attar t1=(MACD(20,40) 변화x150)>0 이면 매수. 청산=QQE 두 막대가 모두 약세. 매도는 대칭. "
       "해석: 이 포트에 가격 손절이 없어 다른 포트의 '최근 스윙 손절'을 10봉 저/고가로 넣음. 익절 없음")
def a_y21(F):
    base = E(F, 30)
    rs, tl = F.ind(("a_qqe", 6, 5, 3.0), lambda: tuple(N(x) for x in _bt.qqe(F.C, 6, 5, 3.0)))
    x = tl - 50
    basis, dev = rmean(x, 50), 0.35 * N(pd.Series(x).rolling(50).std(ddof=0))
    G = (rs - 50 > 3) & (rs - 50 > basis + dev)
    Rd = (rs - 50 < -3) & (rs - 50 < basis - dev)
    m = E(F, 20) - E(F, 40)
    t1 = (m - shf(m)) * 150
    L = (F.c > base) & G & ~shb(G) & (t1 > 0)
    Sx = (F.c < base) & Rd & ~shb(Rd) & (t1 < 0)
    return Plan(build(F, L, Sx, stop="swing10", rr=0, tag="sslqqe"), exit_long=Rd, exit_short=G)


@strat("a_y22_index_scalp", "Index Scalp (SMA 비율선 교차 + EMA 35/150)", "이동평균",
       "Daily Investments 'Index Scalp' (Pine)", 5,
       "5분봉(해석: 출처에 봉 주기 없음). 단기 비율 SMA3/SMA8 이 장기 비율 SMA20/SMA8 을 상향 교차하고 종가>EMA150, EMA35>EMA150 이면 매수, 반대면 매도. "
       "손절=최근 15봉 저/고가, 목표=신호 봉 고가+1.5xATR14 전량(원문은 여기서 절반, 3xATR에서 나머지)")
def a_y22(F):
    sh, lg = S(F, 3) / S(F, 8), S(F, 20) / S(F, 8)
    e150, e35, a = E(F, 150), E(F, 35), A(F)
    L = xup(sh, lg) & (F.c > e150) & (e35 > e150)
    Sx = xdn(sh, lg) & (F.c < e150) & (e35 < e150)
    return Plan(build(F, L, Sx, stop="swing15", rr=0, target=(F.h + 1.5 * a, F.l - 1.5 * a), tag="idxscalp"))


@strat("a_y24_coral_pullback", "Coral Trend 눌림 재돌파", "추세 지표",
       "TradeIQ 'Coral Trend Pullback' (Pine)", 5,
       "5분봉(해석: 출처에 봉 주기 없음). Coral Trend(평활 25, 상수 0.4)가 상승(초록)인 상태에서 ①종가가 Coral 위로 올라선 뒤 봉 전체가 Coral 위인 봉이 한 번 이상 나오고 "
       "②종가가 Coral 아래로 내려가는 눌림이 생기되 그동안 Coral이 계속 상승이고 ③종가가 다시 Coral 위로 올라오면 매수. 손절=최근 5봉 저가, 목표 1.5R. 매도는 대칭. "
       "선택 확인 지표(ADX·ASH·HawkEye)는 쓰지 않음")
def a_y24(F):
    cor = CORAL(F)
    sigs = []
    for side in (1, -1):
        c, lo, cr = side * F.c, (F.l if side == 1 else -F.h), side * cor
        st, full = 0, False
        for i in range(1, len(F)):
            above, green = c[i] > cr[i], cr[i] > cr[i - 1]
            if st == 0:
                if above and c[i - 1] <= cr[i - 1]:
                    st, full = 1, lo[i] > cr[i]
            elif st == 1:
                if above:
                    full = full or lo[i] > cr[i]
                else:
                    st = 2 if (full and green) else 0
            elif not green:
                st = 0
            elif above:
                sigs.append(i * side)
                st, full = 1, lo[i] > cr[i]
    L, Sx = np.zeros(len(F), bool), np.zeros(len(F), bool)
    L[[s for s in sigs if s > 0]] = True
    Sx[[-s for s in sigs if s < 0]] = True
    return Plan(build(F, L, Sx, stop="swing5", rr=1.5, tag="coral"))


@strat("a_y26_hitman", "5분 Hitman Scalp (3이평 + Laguerre RSI + ADX)", "추세 지표",
       "Soheil PKO '5 min Hitman Scalp' (Pine)", 5,
       "5분봉. EMA16>EMA48>SMA200 이고 Laguerre RSI(알파 0.2)>80, ADX14>20 이 처음 함께 참이 되는 봉에서 매수(09:30~15:55). 청산=EMA16이 EMA48을 하향 교차. "
       "매도는 대칭(EMA16<EMA48<SMA200, Laguerre RSI<20). 선택 사항인 고정 손절·익절(50/100틱)은 쓰지 않아 가격 손절 없음")
def a_y26(F):
    e16, e48, s200, lag, ax = E(F, 16), E(F, 48), S(F, 200), LAGRSI(F), ADX(F)[0]
    cL = (e16 > e48) & (e48 > s200) & (lag > 80) & (ax > 20)
    cS = (e16 < e48) & (e48 < s200) & (lag < 20) & (ax > 20)
    w = win(F, 0, 386)
    return Plan(no_stop(F, cL & ~shb(cL) & w, cS & ~shb(cS) & w, tag="hitman"), exit_long=xdn(e16, e48), exit_short=xup(e16, e48))


@strat("a_y27_ce_zlsma_ha", "Chandelier Exit(1,2) + ZLSMA(50) 하이킨아시", "추세 지표",
       "유튜브 'Chandelier Exit + ZLSMA' 스캘핑 (Pine 전략 코드)", 5,
       "5분봉(해석: 출처는 1~5분). 코드 그대로: 기준값=직전 봉의 (시가+고가+저가+종가)/4. Chandelier Exit(ATR 1봉x2)이 매수로 바뀌는 봉에서 기준값이 ZLSMA(50)를 상향 교차하면 매수, "
       "기준값이 ZLSMA를 하향 교차하면 청산. 매도는 대칭. 가격 손절·익절 없음(코드에 없음). 신호는 평균 가격으로 계산하고 체결은 실제 가격")
def a_y27(F):
    def calc():
        hac = shf((F.o + F.h + F.l + F.c) / 4)
        a1 = 2 * shf(N(true_range(F.df)))
        n = len(F)
        d = np.ones(n)
        ls = ss = np.nan
        cur = 1
        for i in range(n):
            if np.isnan(hac[i]) or np.isnan(a1[i]):
                d[i] = cur
                continue
            ln, sn = hac[i] - a1[i], hac[i] + a1[i]
            lp, sp = (ln if np.isnan(ls) else ls), (sn if np.isnan(ss) else ss)
            ls = max(ln, lp) if hac[i] > lp else ln
            ss = min(sn, sp) if hac[i] < sp else sn
            cur = 1 if hac[i] > sp else (-1 if hac[i] < lp else cur)
            d[i] = cur
        lsma = N(rolling_linreg_last(pd.Series(hac), 50))
        lsma2 = N(rolling_linreg_last(pd.Series(lsma), 50))
        return hac, d, lsma + (lsma - lsma2)

    hac, d, zl = F.ind("ce_zlsma", calc)
    buy, sell = (d == 1) & (shf(d) == -1), (d == -1) & (shf(d) == 1)
    return Plan(no_stop(F, buy & xup(hac, zl), sell & xdn(hac, zl), tag="cezlsma"), exit_long=xdn(hac, zl), exit_short=xup(hac, zl))


@strat("a_y29_hull_srsi", "Hull(180) + Stoch RSI 극단 교차", "오실레이터",
       "DashTrader 'Hull Suite + Stoch RSI Strategy' (Pine)", 5,
       "5분봉(해석: 출처에 봉 주기 없음). HMA180이 2봉 전보다 높고 Stoch RSI %K<5 에서 %K가 %D를 상향 교차하면 매수. HMA180이 2봉 전보다 낮고 %D>88 에서 %D가 %K를 상향 교차하면 매도. "
       "손절 0.7%, 목표 2.1% 전량(원문의 중간 분할 익절은 생략). 해석: Stoch RSI 길이는 3/3/14/14 로 가정")
def a_y29(F):
    hull = HMAF(F, 180)
    k, d = SRSI(F)
    L = (hull > shf(hull, 2)) & (k < 5) & xup(k, d)
    Sx = (hull < shf(hull, 2)) & (d > 88) & xup(d, k)
    return Plan(build(F, L, Sx, stop="pct0.7", target_pct=2.1, tag="hullsrsi"))


@strat("a_y36_bb_rsi_adx", "1분 볼린저(60) + RSI(20) + ADX", "오실레이터",
       "'Forex Scalping 1min Bollinger Bands, RSI and ADX' (Pine)", 1,
       "1분봉. 종가<볼린저(60,2) 상단이고 RSI(20)이 35를 상향 돌파, ADX14<32 이면 매수. RSI가 65를 하향 돌파하고 종가>하단, ADX<32 이면 매도. "
       "청산=종가가 중심선을 교차하거나 손절·목표 각 3xATR14. "
       "해석: 원 코드의 매도 조건은 '종가>상단 밴드'로 적혀 있어 거의 생기지 않으므로 매수와 대칭으로 고침. 원문의 90틱(외환 9핍) 손절·익절은 주식에 옮길 수 없어 3xATR(1분)로 바꿈")
def a_y36(F):
    mid, up, lo = BB(F, 60, 2.0)
    r, ax = R(F, 20), ADX(F)[0]
    L = (F.c < up) & xup(r, 35) & (ax < 32)
    Sx = (F.c > lo) & xdn(r, 65) & (ax < 32)
    x = xup(F.c, mid) | xdn(F.c, mid)
    return Plan(build(F, L, Sx, stop="atr3", rr=1.0, tag="bbrsiadx"), exit_long=x, exit_short=x)


@strat("a_y37_rsi2_tsl", "RSI(2) 스캘핑 + 1% 추적 손절", "오실레이터",
       "'Scalping using RSI 2 indicator with TSL' (Pine)", 1,
       "1분봉(해석: 출처에 봉 주기 없음). EMA50>EMA200, 종가>EMA200, RSI(2)<10 이면 매수. EMA50<EMA200, 종가<EMA200, RSI(2)>90 이면 매도. "
       "청산=1% 추적 손절(진입 뒤 최고가에서 1% 아래; 봉이 끝날 때마다 갱신), 익절 없음")
def a_y37(F):
    e50, e200, r2 = E(F, 50), E(F, 200), R(F, 2)
    L = (e50 > e200) & (F.c > e200) & (r2 < 10)
    Sx = (e50 < e200) & (F.c < e200) & (r2 > 90)
    return Plan(build(F, L, Sx, stop="pct1", rr=0, tag="rsi2tsl"), trail_long=F.h * 0.99, trail_short=F.l * 1.01)


@strat("a_y39_psar_sma50", "PSAR 반전 + SMA50 (1분 Rapid Fire)", "추세 지표",
       "'BTC Rapid Fire 1M Scalping' (Pine)", 1,
       "1분봉. 이번 봉 시가>PSAR(0.02,0.02,0.2)이고 직전 봉 시가<직전 PSAR 이며 시가>SMA50 이면 매수. 목표 +0.5%, 손절 -1.5%. 매도는 대칭. "
       "코드 그대로 시가를 PSAR과 비교함")
def a_y39(F):
    sar, s50 = PSAR_PINE(F, 0.02, 0.02, 0.2), S(F, 50)
    L = (F.o > sar) & (shf(F.o) < shf(sar)) & (F.o > s50)
    Sx = (F.o < sar) & (shf(F.o) > shf(sar)) & (F.o < s50)
    return Plan(build(F, L, Sx, stop="pct1.5", target_pct=0.5, tag="rapidfire"))


@strat("a_y42_ssl_osc_3m", "Oscillating SSL Channel (3분봉)", "추세 지표",
       "'Oscillating SSL Channel Strategy - 3m & 5m' (Pine)", 3,
       "3분봉. SSL 채널(고가·저가의 SMA25). 채널이 상승 상태(종가가 고가 SMA 위로 마감한 뒤)일 때 고가가 위쪽 선을 상향 돌파하면 매수, 채널이 하락으로 뒤집히면 청산. "
       "하락 상태에서 저가가 아래쪽 선을 하향 돌파하면 매도, 채널이 상승으로 뒤집히면 청산. 가격 손절·익절 없음")
def a_y42(F):
    sh, sl = rmean(F.h, 25), rmean(F.l, 25)
    hlv = F.ind(("a_ssl", 25), lambda: N(_bt.ssl_channel(F.df, 25)))
    return Plan(no_stop(F, (hlv > 0) & xup(F.h, sh), (hlv < 0) & xdn(F.l, sl), tag="sslosc"), exit_long=hlv < 0, exit_short=hlv > 0)


@strat("a_y46_ft_scalp", "freqtrade Scalp (EMA5 저가선 아래 + 빠른 스토캐스틱 교차)", "오실레이터",
       "freqtrade-strategies 'Scalp' (1분, 매수 전용)", 1,
       "1분봉. 시가<EMA5(저가), ADX14>30, 빠른 스토캐스틱(5,3)의 %K·%D가 모두 30 아래에서 %K가 %D를 상향 교차하면 매수. "
       "청산=시가>=EMA5(고가) 또는 %K·%D가 70을 상향 돌파, 목표 +1%, 손절 -4%. 매수 전용(출처가 코인 현물용)")
def a_y46(F):
    el = F.ind("ema5_low", lambda: N(_bt.ema(F.L, 5)))
    eh = F.ind("ema5_high", lambda: N(_bt.ema(F.H, 5)))
    fk, fd = STO(F, 5, 1, 3)
    L = (F.o < el) & (ADX(F)[0] > 30) & (fk < 30) & (fd < 30) & xup(fk, fd)
    return Plan(build(F, L, None, stop="pct4", target_pct=1.0, tag="ftscalp"), exit_long=(F.o >= eh) | xup(fk, 70) | xup(fd, 70))


@strat("a_y51_ft_strategy001", "freqtrade Strategy001 (EMA20/50 교차 + 하이킨아시)", "이동평균",
       "freqtrade-strategies 'Strategy001' (5분, 매수 전용)", 5,
       "5분봉. EMA20이 EMA50을 상향 교차하고 하이킨아시 종가>EMA20, 하이킨아시 양봉이면 매수. 청산=EMA50이 EMA100을 상향 교차하고 하이킨아시 종가<EMA20·음봉, "
       "목표 +5%(원문은 시간이 지날수록 1%까지 낮아지는 사다리, 첫 단계만 씀), 손절 -10%. 매수 전용")
def a_y51(F):
    e20, e50, e100 = E(F, 20), E(F, 50), E(F, 100)
    hao, _, _, hac = F.ind("a_ha", lambda: tuple(N(x) for x in _bt.heikin_ashi(F.df)))
    L = xup(e20, e50) & (hac > e20) & (hac > hao)
    return Plan(build(F, L, None, stop="pct10", target_pct=5.0, tag="ft001"), exit_long=xup(e50, e100) & (hac < e20) & (hac < hao))


@strat("a_c13_adx_dmi_trend", "ADX-DMI 추세 (ADX 상승 + 거래량 2배)", "추세 지표",
       "'ADX - DMI Trend Strategy' (Pine)", 5,
       "5분봉(해석: 출처에 봉 주기 없음). ADX14가 3봉 연속 상승하고 ADX>23, +DI>-DI, 종가>=EMA200, 거래량>직전 20봉 평균의 2배이면 매수. "
       "청산=ADX가 꺾이거나(직전 봉보다 낮음) 2xATR14 추적 손절. 매도는 대칭. 기존 adx_di 는 ADX 임계와 DI 교차만 본 것")
def a_c13(F):
    ax, pdi, mdi = ADX(F)
    a, e200 = A(F), E(F, 200)
    rising = (ax > shf(ax)) & (shf(ax) > shf(ax, 2)) & (shf(ax, 2) > shf(ax, 3)) & (ax > 23) & (F.v > 2 * VMA(F, 20))
    L, Sx = rising & (pdi > mdi) & (F.c >= e200), rising & (mdi > pdi) & (F.c <= e200)
    fall = ax < shf(ax)
    return Plan(build(F, L, Sx, stop="atr2", rr=0, tag="adxdmi"), exit_long=fall, exit_short=fall,
                trail_long=F.c - 2 * a, trail_short=F.c + 2 * a)


@strat("a_c3_macd_rsi", "MACD 교차 + 최근 RSI 과매도", "오실레이터",
       "'MACD+RSI' (Pine)", 1,
       "1분봉(해석: 출처에 봉 주기 없음). MACD(12,26,9)가 시그널을 상향 교차했고 최근 5봉 안에 RSI14<30 이 있었으면 매수. "
       "청산=최근 5봉 안에 RSI>70 이 있은 뒤의 하향 교차(목표 +10%는 사실상 닿지 않음). "
       "해석: 원문은 매수 전용인데 청산 조건을 그대로 매도 진입으로 써서 반전 매매로 만듦")
def a_c3(F):
    m, sg, _ = MACD(F)
    r = R(F, 14)
    L = xup(m, sg) & (rmin(r, 5) < 30)
    Sx = xdn(m, sg) & (rmax(r, 5) > 70)
    return Plan(no_stop(F, L, Sx, target_pct=10.0, tag="macdrsi"), reverse=True)


# ============================================================ 7. ICT 계열 (스윕 -> 구조 전환 -> FVG), 가격 행동 (2)
def _sweeps(F, levels):
    """유동성 스윕: 봉이 기준 수준을 넘었다가 3봉 안에 종가가 수준 안쪽으로 돌아옴.

    levels = [(고가 쪽 수준 배열 또는 None, 저가 쪽 수준 배열 또는 None), ...]
    반환 [(확정 봉, 매매 방향(고가 스윕이면 -1), 스윕 극값)] — 확정 봉 순서.
    """
    n, b = len(F), bso(F)
    ev = []
    for hi, lo in levels:
        for side, lv in ((-1, hi), (1, lo)):
            if lv is None:
                continue
            X, C, LV = (F.h, F.c, lv) if side == -1 else (-F.l, -F.c, -np.asarray(lv, float))
            j0 = -10
            for i in range(n):
                if b[i] == 0:
                    j0 = -10
                if np.isnan(LV[i]):
                    continue
                if X[i] > LV[i] and (b[i] == 0 or X[i - 1] <= LV[i]):
                    j0 = i
                if 0 <= i - j0 <= 3 and C[i] < LV[i]:
                    ev.append((i, side, float(X[j0:i + 1].max()) * (-side)))
                    j0 = -10
    return sorted(ev)


def _ict_model(F, t0, t1, mss, levels, stop_mode, per_day):
    """스윕 뒤 (mss 이면 구조 전환 종가 뒤 5봉 안의) 첫 반대 방향 FVG 로 되돌아올 때 진입. 목표 2R."""
    P = PIV(F, 2)
    n = len(F)
    bull = (F.l > shf(F.h, 2)) & (bso(F) >= 2)
    bear = (F.h < shf(F.l, 2)) & (bso(F) >= 2)
    found = {}
    for k, side, ext in _sweeps(F, levels):
        day = F.day[k]
        gap = bear if side == -1 else bull
        lo_i, hi_i = k, min(k + 60, n - 1)
        if mss:
            ref = P["pl1"][k] if side == -1 else P["ph1"][k]
            if np.isnan(ref):
                continue
            m = next((j for j in range(k, min(k + 31, n)) if F.day[j] == day and
                      (F.c[j] < ref if side == -1 else F.c[j] > ref)), None)
            if m is None:
                continue
            lo_i, hi_i = m, min(m + 5, n - 1)
        i = next((j for j in range(lo_i, hi_i + 1) if gap[j] and F.day[j] == day and t0 <= F.tod[j] < t1), None)
        if i is None:
            continue
        near = F.h[i] if side == -1 else F.l[i]
        if stop_mode == "fvg":
            stop = F.h[i - 2:i + 1].max() if side == -1 else F.l[i - 2:i + 1].min()
        else:
            stop = ext
        risk = abs(stop - near)
        for j in range(i + 1, min(i + 61, n)):
            if F.day[j] != day or F.tod[j] >= t1:
                break
            if (F.h[j] >= near) if side == -1 else (F.l[j] <= near):
                found.setdefault(j, Sig(i=j, side=side, stop=float(stop), rr=2.0, tag="ict"))
                break
            if mss and ((F.l[j] <= near - risk) if side == -1 else (F.h[j] >= near + risk)):
                break
    sigs, cnt = [], {}
    for j in sorted(found):
        d = F.day[j]
        if cnt.get(d, 0) < per_day:
            cnt[d] = cnt.get(d, 0) + 1
            sigs.append(found[j])
    return sigs


def _ict_levels(F):
    orh, orl = opening_range(F, 30)
    return [(F.ctx["pdh"], F.ctx["pdl"]), (F.ctx["pmh"], F.ctx["pml"]), (orh, orl)]


@strat("a_i1_silver_bullet_sweep", "Silver Bullet (스윕 뒤 10~11시 첫 FVG)", "기준 가격",
       "ICT 'Silver Bullet' (10:00~11:00)", 1,
       "전일 고저·프리장 고저·첫 30분 고저 중 하나를 1분봉이 넘었다가 3봉 안에 종가가 안쪽으로 돌아오면 스윕. 그 뒤 10:00~10:59에 생긴 첫 반대 방향 FVG"
       "(하락 FVG: 고가[i]<저가[i-2])의 가까운 변으로 가격이 되돌아오면 스윕 반대 방향으로 진입. 손절=FVG 3봉의 극값, 목표 2R, 11:00 이후 진입 없음, 하루 1회. "
       "해석: 원 규칙은 FVG 변에 지정가 주문인데 터치 봉이 끝난 뒤 다음 시가에 들어감. 기존 fvg_silver 는 스윕 조건이 없는 판")
def a_i1(F):
    return Plan(_ict_model(F, 30, 90, False, _ict_levels(F), "fvg", 1), cutoff_tod=90)


@strat("a_i3_ict2022", "ICT 2022 모델 (스윕 -> 구조 전환 -> FVG 되돌림)", "기준 가격",
       "ICT 2022 Mentorship 모델 (TJR 단순판 포함)", 1,
       "09:30~14:00. 전일 고저·프리장 고저·첫 30분 고저 스윕(넘었다가 3봉 안에 종가 복귀) 뒤, 종가가 스윕 시점의 최근 확정 스윙 저점(고가 스윕이면)을 깨면 구조 전환. "
       "그 봉부터 5봉 안에 생긴 FVG의 가까운 변으로 되돌아오면 진입. 손절=스윕 극값, 목표 2R, 되돌아오기 전에 1R만큼 먼저 가 버리면 취소, 하루 2회까지. "
       "해석: 스윙(좌우 2봉)·시한 수치는 목록 작성자의 것. 지정가 대신 터치 봉 다음 시가 진입")
def a_i3(F):
    return Plan(_ict_model(F, 0, 270, True, _ict_levels(F), "sweep", 2), cutoff_tod=270)


@strat("a_i5_first_fvg", "개장 후 첫 FVG 되돌림", "기준 가격",
       "ICT 'First Presented FVG' (09:30 이후 첫 FVG)", 1,
       "09:31~10:00에 처음 생긴 1분봉 FVG를 기록하고, 가격이 그 갭의 가까운 변으로 처음 되돌아오면 갭 방향으로 진입. 손절=갭의 먼 변 바깥($0.01), 목표 2R, 하루 1회. "
       "해석: 출처는 '첫 FVG가 중요하다'는 것만 말하고 진입 규칙은 목록 작성자의 것")
def a_i5(F):
    n = len(F)
    bull = (F.l > shf(F.h, 2)) & (F.tod >= 2) & (F.tod < 30)
    bear = (F.h < shf(F.l, 2)) & (F.tod >= 2) & (F.tod < 30)
    first = first_per_day(F, bull | bear)
    sigs = []
    for i in np.flatnonzero(first):
        side = 1 if bull[i] else -1
        near, far = (F.l[i], F.h[i - 2]) if side == 1 else (F.h[i], F.l[i - 2])
        for j in range(i + 1, n):
            if F.day[j] != F.day[i]:
                break
            if (F.l[j] <= near) if side == 1 else (F.h[j] >= near):
                sigs.append(Sig(i=j, side=side, stop=float(far - side * 0.01), rr=2.0, tag="fvg1"))
                break
    return Plan(sigs)


@strat("a_m4_flat_top_retest", "플랫탑 돌파 후 되돌림 매수", "가격 행동",
       "Ross Cameron(Warrior Trading) Flat Top Breakout", 1,
       "최근 20봉(당일) 안에 고가가 서로 $0.03(또는 0.1%) 이내인 봉이 3봉 이상 떨어져 2개 이상 있으면 그 최고가가 플랫탑 선. 1분봉 종가가 선을 넘은 뒤 10봉 안에 저가가 선까지 되돌아오면 매수. "
       "손절=선-max($0.05, 0.25xATR14), 목표 2R. 매수 전용. 해석: 수치 전부 목록 작성자의 것. 지정가 대신 터치 봉 다음 시가 진입")
def a_m4(F):
    a, b = A(F), bso(F)
    top20 = shf(rmax(F.h, 20))
    sigs = []
    for i in np.flatnonzero((F.c > top20) & (shf(F.c) <= top20) & (b >= 5)):
        w = F.h[i - min(20, b[i]):i]
        top = w.max()
        idx = np.flatnonzero(w >= top - max(0.03, 0.001 * top))
        if F.c[i] <= top or F.c[i - 1] > top or idx.max() - idx.min() < 3 or np.isnan(a[i]):
            continue
        stop = top - max(0.05, 0.25 * a[i])
        for j in range(i + 1, min(i + 11, len(F))):
            if F.day[j] != F.day[i] or F.c[j] < stop:
                break
            if F.l[j] <= top:
                sigs.append(Sig(i=j, side=1, stop=float(stop), rr=2.0, tag="flattop"))
                break
    return Plan(sigs, cooldown=3)


@strat("a_p1_high2", "High 2 / Low 2 (5분봉 두 번째 재돌파)", "가격 행동",
       "Al Brooks High 2 / Low 2", 5,
       "5분봉. 종가>EMA20 이고 EMA20이 10봉 연속 상승인 추세에서, 눌림 중 고가가 직전 봉 고가를 넘는 첫 봉이 High 1, 그 뒤 고가가 낮아진 봉이 한 번 이상 나온 다음 다시 직전 봉 고가를 넘는 봉이 High 2 — 그 봉에서 매수. "
       "손절=신호 봉(직전 봉) 저가-$0.01, 목표 2R. 10:30 전에는 신호 봉이 도지(몸통<범위의 30%)면 쉼. 하락 추세는 Low 2로 대칭. "
       "해석: 세는 방법의 수치화는 목록 작성자의 것. 원문 목표(직전 파동 크기)가 불명확해 대안인 2R을 씀")
def a_p1(F):
    e20 = E(F, 20)
    sigs = []
    for side in (1, -1):
        h, lo, c, o, e = (F.h, F.l, F.c, F.o, e20) if side == 1 else (-F.l, -F.h, -F.c, -F.o, -e20)
        rising = RUN(F, e > shf(e), ("e20rise", side))
        leg, cnt, lower = -np.inf, 0, False
        for i in range(1, len(F)):
            if F.day[i] != F.day[i - 1]:
                leg, cnt, lower = h[i], 0, False
                continue
            if h[i] > h[i - 1] and lower:
                cnt, lower = cnt + 1, False
                if cnt == 2:
                    doji = abs(c[i - 1] - o[i - 1]) < 0.3 * (h[i - 1] - lo[i - 1]) and F.tod[i - 1] < 60
                    if c[i] > e[i] and rising[i] >= 10 and not doji:
                        sigs.append(Sig(i=i, side=side, stop=float(side * (lo[i - 1] - 0.01)), rr=2.0, tag="high2"))
                    cnt = 0
            if h[i] < h[i - 1]:
                lower = True
            if h[i] > leg:
                leg, cnt = h[i], 0
    return Plan(sigs)


@strat("a_p3_velez_20_200", "2분봉 20SMA 눌림 색 전환 (20/200SMA)", "이동평균",
       "Oliver Velez 20/200 SMA 2분봉", 2,
       "2분봉. SMA20이 3봉 전보다 높고 종가가 SMA20·SMA200 위일 때, 직전 봉 저가가 SMA20의 0.1% 이내로 닿았고 이번 봉이 양봉으로 직전 봉 고가 위에서 마감하면 매수. "
       "손절=이번 봉 저가, 목표=최근 확정 스윙 고점(1R보다 가까우면 1R). 09:30~09:32 제외, 매도는 대칭. "
       "해석: 수치는 목록 작성자의 것. SMA200(2분봉)은 전일 봉이 있어야 계산됨")
def a_p3(F):
    s20, s200, P = S(F, 20), S(F, 200), PIV(F, 2)
    ok = (F.tod >= 4) & (bso(F) >= 1)
    L = ok & (s20 > shf(s20, 3)) & (F.c > s20) & (F.c > s200) & (shf(F.l) <= shf(s20) * 1.001) & (F.c > F.o) & (F.c > shf(F.h))
    Sx = ok & (s20 < shf(s20, 3)) & (F.c < s20) & (F.c < s200) & (shf(F.h) >= shf(s20) * 0.999) & (F.c < F.o) & (F.c < shf(F.l))
    rL, rS = F.c - F.l, F.h - F.c
    tL = np.where(P["ph1"] - F.c >= rL, P["ph1"], F.c + rL)
    tS = np.where(F.c - P["pl1"] >= rS, P["pl1"], F.c - rS)
    return Plan(build(F, L, Sx, stop="bar", rr=0, target=(tL, tS), tag="velez"), cooldown=4)


@strat("a_p7_anti", "Anti (느린 스토캐스틱 방향의 빠른 선 되돌림)", "오실레이터",
       "Linda Raschke 'Anti'", 5,
       "5분봉. 스토캐스틱 %K(7, 평활 4), %D(%K의 10봉 평균). %D가 5봉 이상 연속 상승하는 중에 %K가 3봉 이상 내리다가 위로 꺾인 봉이 나오고, 이후 2봉 안에 그 봉 고가를 넘으면 매수. "
       "손절=최근 4봉 저가, 목표 1R, 25분(5봉) 지나면 청산. 매도는 대칭. 해석: 수치는 목록 작성자의 것, 손절 위치는 출처에 없어 눌림 저가로 둠")
def a_p7(F):
    k, d = STO(F, 7, 4, 10)
    dU, dD = RUN(F, d > shf(d), "antiDu"), RUN(F, d < shf(d), "antiDd")
    kD, kU = RUN(F, k < shf(k), "antiKd").astype(float), RUN(F, k > shf(k), "antiKu").astype(float)
    turnU = (k > shf(k)) & (shf(kD) >= 3) & (dU >= 5)
    turnD = (k < shf(k)) & (shf(kU) >= 3) & (dD >= 5)
    ok = bso(F) >= 2
    L = ok & ((shb(turnU) & (F.h > shf(F.h))) | (shb(turnU, 2) & (shf(F.h) <= shf(F.h, 2)) & (F.h > shf(F.h, 2))))
    Sx = ok & ((shb(turnD) & (F.l < shf(F.l))) | (shb(turnD, 2) & (shf(F.l) >= shf(F.l, 2)) & (F.l < shf(F.l, 2))))
    return Plan(build(F, L, Sx, stop="swing4", rr=1.0, max_hold=25, tag="anti"))


@strat("a_p12_ttm_squeeze_5m", "TTM Squeeze 5분봉 (5봉 이상 스퀴즈 뒤 첫 해제)", "추세 지표",
       "John Carter TTM Squeeze", 5,
       "5분봉. 볼린저(20,2)가 켈트너(20,1.5) 안에 든 스퀴즈가 5봉 이상 이어진 뒤 처음 풀리는 봉에서 모멘텀 막대의 부호 방향으로 진입. "
       "청산=모멘텀 막대가 2봉 연속 약해질 때, 손절=스퀴즈 구간의 저가/고가. "
       "해석: 파라미터는 목록 작성자의 미확인 기억(LazyBear 판 기본값). 기존 squeeze_mom 은 1분봉·스퀴즈 길이 조건 없음·1봉 약화 청산")
def a_p12(F):
    on, mom = F.ind(("a_sqz", 20, 2.0, 20, 1.5), lambda: tuple(N(x) for x in _bt.squeeze_momentum(F.df)))
    run = RUN(F, on > 0, "sqzon")
    rel = (on == 0) & (shf(run.astype(float)) >= 5)
    lo, hi = shf(run_ext(F.l, run)), shf(run_ext(F.h, run, "max"))
    weakL = (mom < shf(mom)) & (shf(mom) < shf(mom, 2))
    weakS = (mom > shf(mom)) & (shf(mom) > shf(mom, 2))
    return Plan(build(F, rel & (mom > 0), rel & (mom < 0), stop_arr=(lo, hi), rr=0, tag="ttm"), exit_long=weakL, exit_short=weakS)


@strat("a_o7_ripster_clouds", "Ripster EMA 클라우드 (10분봉 5-12 구름 눌림)", "이동평균",
       "Ripster EMA Clouds (10분봉)", 5,
       "10분봉(5분봉 둘을 묶어 계산, 10분봉이 끝날 때만 신호). 종가>max(EMA34, EMA50) 인 동안 저가가 EMA5~EMA12 구름 안으로 내려왔다가 종가가 EMA5 위에서 끝나면 매수, "
       "10분봉 종가가 EMA12 아래로 내려가면 청산. 매도는 대칭. 가격 손절 없음. "
       "해석: 출처는 구름의 역할만 설명하고 진입·청산 방아쇠는 목록 작성자의 것")
def a_o7(F):
    g = AGG(F, 10)
    df = g["df"]
    c, lo, hi = N(df["close"]), N(df["low"]), N(df["high"])
    e5, e12, e34, e50 = (N(_bt.ema(df["close"], k)) for k in (5, 12, 34, 50))
    L10 = (c > np.maximum(e34, e50)) & (lo <= np.maximum(e5, e12)) & (c > e5)
    S10 = (c < np.minimum(e34, e50)) & (hi >= np.minimum(e5, e12)) & (c < e5)
    idx = np.clip(g["last"], 0, len(c) - 1)
    at = g["done"] & (g["last"] >= 0)
    return Plan(no_stop(F, at & L10[idx], at & S10[idx], tag="ripster"), exit_long=at & (c < e12)[idx], exit_short=at & (c > e12)[idx])
