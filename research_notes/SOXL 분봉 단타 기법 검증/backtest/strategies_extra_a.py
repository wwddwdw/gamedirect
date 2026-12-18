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
