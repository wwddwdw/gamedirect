"""한국 유튜브·커뮤니티 카탈로그(korean_methods.md)의 기법 중 strategies.py에 없는 것을 규칙으로 옮긴 것.

- id는 모두 b_ 로 시작한다. 카탈로그 ID(Y01, C03 ...)는 각 기법의 src 끝에 적었다.
- desc의 "해석:" 뒤는 출처에 없는 수치·조건(카탈로그 조사자의 [내 해석] 또는 구현 시 정한 값)이다.
- 엔진 제약: 한 번에 한 포지션만 잡으므로 분할 매수·분할 청산·본절 이동은 옮기지 못했다(해당 기법 desc에 표시).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from bt import Frame, Plan, Sig, heikin_ashi, ichimoku
from strategies import *  # noqa: F401,F403  (strat, build, E, S, A, R, VW, VMA, MACD, BB, STO, ADX, bso, HOD, LOD, ...)


# ------------------------------------------------------------ helpers
def HTF(F, n):
    """F에서 n분봉 프레임 H와 kd를 만든다. kd[i] = F의 i번째 봉이 끝난 시점에 '완성된' 마지막 n분봉의 번호.

    n분봉은 시계 기준((tod + F.n) % n == 0)으로 끝난 뒤에만 완성으로 본다(미래 참조 방지).
    장 마감으로 잘린 그날 마지막 n분봉은 다음 날 첫 봉부터 완성으로 본다. 봉 묶음은 bt.make_frames와 같다.
    """
    if n == F.n:
        return F, np.arange(len(F))

    def calc():
        key = F.day.astype(np.int64) * 1000 + F.tod // n
        base = F.df[["open", "high", "low", "close", "volume"]]
        g = base.groupby(key, sort=True)
        df = pd.DataFrame({"open": g["open"].first(), "high": g["high"].max(), "low": g["low"].min(),
                           "close": g["close"].last(), "volume": g["volume"].sum()})
        pos = np.arange(len(F))
        first_pos = pd.Series(pos).groupby(key, sort=True).first().to_numpy()
        last_pos = pd.Series(pos).groupby(key, sort=True).last().to_numpy()
        df.index = F.df.index[first_pos]
        H = Frame(df, n, F.end1[last_pos], F.day[first_pos], F.tod[first_pos])
        for k, v in F.ctx.items():
            H.ctx[k] = v if k == "days" else np.asarray(v)[first_pos]
        gid = np.unique(key, return_inverse=True)[1]
        done = (F.tod + F.n) % n == 0
        return H, np.where(done, gid, gid - 1)

    return F.ind(("htf", n), calc)


def up(arr, kd):
    """n분봉 기준 배열을 F의 봉에 붙인다(완성된 봉의 값만)."""
    a = np.asarray(arr, float)
    out = np.full(len(kd), np.nan)
    m = kd >= 0
    out[m] = a[kd[m]]
    return out


def htf_event(kd):
    """새 n분봉이 막 완성된 F 봉에서만 True."""
    return np.r_[False, kd[1:] != kd[:-1]]


def runlen(cond):
    """cond가 연속으로 참인 봉 수(현재 봉 포함)."""
    c = np.asarray(cond, bool)
    out = np.zeros(len(c), int)
    k = 0
    for i in range(len(c)):
        k = k + 1 if c[i] else 0
        out[i] = k
    return out


def first_per(cond, key):
    """key 값이 같은 묶음 안에서 cond가 처음 참인 봉만 남긴다."""
    c = np.asarray(cond, bool)
    cs = pd.Series(c.astype(int)).groupby(np.asarray(key)).cumsum().to_numpy()
    return c & (cs == 1)


def day_start(F):
    """각 봉이 속한 날의 첫 봉 번호."""
    return F.ind("dstart", lambda: pd.Series(np.where(F.is_first, np.arange(len(F)), np.nan)).ffill().to_numpy().astype(int))


def prevday(F, vals, how):
    """전일 하루 동안의 집계값(mean/first/last/sum/max/min)을 당일 모든 봉에 붙인다. 첫날은 NaN."""
    g = pd.Series(np.asarray(vals, float)).groupby(F.day)
    agg = getattr(g, how)().shift(1)
    return agg.to_numpy()[F.day]


def day_first(F, vals):
    """당일 첫 봉의 값(첫 봉이 끝난 뒤부터 알 수 있는 값이므로 tod>=0 봉 종가 판단에만 쓴다)."""
    return pd.Series(np.asarray(vals, float)).groupby(F.day).transform("first").to_numpy()


def kijun_flags(H, bm=2.0, vm=2.0):
    """기준봉·장대양봉(카탈로그 공통 해석 규약): 양봉, 몸통 >= 직전 20봉 평균 몸통의 bm배, 거래량 >= 직전 20봉 평균의 vm배."""

    def calc():
        b = H.c - H.o
        ab = shf(rmean(np.abs(b), 20))
        return (b > 0) & (b >= bm * ab) & (H.v >= vm * VMA(H, 20))

    return H.ind(("kijun", bm, vm), calc)


def kijun_state(F, n, life, bm=2.0, vm=2.0):
    """F의 각 봉 종가 시점에 유효한 '가장 최근 n분 기준봉'의 정보를 붙인다(anchor_state 참고)."""
    return anchor_state(F, n, life, lambda H: kijun_flags(H, bm, vm), ("kijun", bm, vm))


def anchor_state(F, n, life, flags, key):
    """F의 각 봉 종가 시점에 유효한 '가장 최근 n분 기준 봉'(flags(H)가 참인 n분봉)의 정보를 붙인다.

    유효 = 같은 날이고 기준 봉 완성 뒤 n분봉 life개 이내. 새 기준 봉이 나오면 그것으로 바뀐다.
    o/h/l/c/v = 기준 봉 값, kid = 기준 봉 번호(-1 = 없음), since = 기준 봉 완성 뒤 지난 F 봉 수(완성 봉은 0),
    lmin/hmax = 기준 봉 완성 뒤 F 봉들의 최저 저가/최고 고가(완성 봉 제외, 현재 봉 포함), vsum = 그 봉들의 거래량 합.
    """

    def calc():
        H, kd = HTF(F, n)
        isk = np.asarray(flags(H), bool)
        nF = len(F)
        keys = ("o", "h", "l", "c", "v", "lmin", "hmax", "vsum")
        out = {k: np.full(nF, np.nan) for k in keys}
        out["since"] = np.full(nF, -1)
        out["kid"] = np.full(nF, -1)
        cur, start, lmin, hmax, vsum = -1, -1, np.nan, np.nan, 0.0
        for i in range(nF):
            k = kd[i]
            if i > 0 and F.day[i] != F.day[i - 1]:
                cur = -1
            newly = k >= 0 and (i == 0 or kd[i - 1] != k)
            if newly and isk[k] and H.day[k] == F.day[i]:
                cur, start, lmin, hmax, vsum = k, i, np.nan, np.nan, 0.0
            elif cur >= 0:
                if k - cur > life:
                    cur = -1
                else:
                    lmin = F.l[i] if np.isnan(lmin) else min(lmin, F.l[i])
                    hmax = F.h[i] if np.isnan(hmax) else max(hmax, F.h[i])
                    vsum += F.v[i]
            if cur >= 0:
                out["o"][i], out["h"][i], out["l"][i], out["c"][i], out["v"][i] = H.o[cur], H.h[cur], H.l[cur], H.c[cur], H.v[cur]
                out["lmin"][i], out["hmax"][i], out["vsum"][i] = lmin, hmax, vsum
                out["since"][i], out["kid"][i] = i - start, cur
        return out

    return F.ind(("anchor", n, life, key), calc)


def time_stop(F, sig_idx, n):
    """조건부 시간 손절(1분 프레임 전용): 신호 봉 i 뒤 n번째 봉의 종가가 진입가(i+1 봉 시가) 이하이면 그 봉 종가에 청산 신호.

    청산 배열은 포지션과 무관하게 평가되므로, 앞 신호로 잡은 포지션이 남아 있을 때 뒤 신호의 시간 손절이 그 포지션을 닫을 수 있다.
    """
    ex = np.zeros(len(F), bool)
    for i in np.asarray(sig_idx, int):
        j = i + n
        if j < len(F) and F.day[j] == F.day[i] and F.c[j] <= F.o[i + 1]:
            ex[j] = True
    return ex


def ICHI(F):
    return F.ind("ichi", lambda: tuple(N(x) for x in ichimoku(F.df)))


def swing(F, n):
    """(최근 n봉 저가, 최근 n봉 고가)이되 당일 봉만 본다(장 시작 직후 전일 봉이 섞여 손절폭이 갭만큼 벌어지는 것을 막는다)."""
    return np.fmax(rmin(F.l, n), LOD(F)), np.fmin(rmax(F.h, n), HOD(F))


NOSTOP = "none"  # build()에 넘기면 가격 손절 없이 신호만 만든다


# ============================================================ Y: 한국 유튜브 강의 요약
@strat("b_ma20_pullback_1m", "1분봉 20이평 눌림목(거래량 감소)", "이동평균", "강창권 기법으로 소개된 제3자 요약(TILNOTE) — Y01", 1,
       "1분봉 20이평 부근까지 눌렸다가(저가<=20이평x1.001) 3봉 안에 20이평 위 양봉으로 마감하면 매수. 눌림 구간 거래량이 줄어야 함. "
       "청산=종가가 2봉 연속 20이평 아래(출처: '확실한 이탈'에 손절, 추세 종료도 20이평으로 판단), 고정 익절·가격 손절 없음, 장 마감 청산. "
       "해석: 개장 5분 뒤부터, 상승 추세=직전 10봉 중 8봉 이상 종가>20이평이고 20이평이 5봉 전보다 높음, 거래량 감소=최근 20봉 고점 이후 봉들의 평균 거래량<고점 봉까지 10봉의 평균, '확실한 이탈'=2봉 연속")
def s_ma20_pullback_1m(F):
    return _ma_pullback(F, 20, vol_dec=True, tag="y01")


def _ma_pullback(F, n, vol_dec, tag):
    s = S(F, n)
    above = F.c > s
    trend = (pd.Series(shb(above).astype(float)).rolling(10).sum().to_numpy() >= 8) & (s > shf(s, 5))
    touch = F.l <= s * 1.001
    t3 = touch | shb(touch) | shb(touch, 2)
    cand = trend & t3 & above & (F.c > F.o) & (bso(F) >= 5)
    L = np.zeros(len(F), bool)
    if vol_dec:
        ds = day_start(F)
        for i in np.flatnonzero(cand):
            w0 = max(i - 19, ds[i])
            hi = w0 + int(np.argmax(F.h[w0:i + 1]))
            if hi >= i:
                continue  # 고점 이후 눌림 봉이 없다
            a0 = max(hi - 9, ds[i])
            if F.v[hi + 1:i + 1].mean() < F.v[a0:hi + 1].mean():
                L[i] = True
    else:
        L = cand
    below = F.c < s
    return Plan(build(F, L, None, stop=NOSTOP, rr=0, tag=tag), exit_long=below & shb(below), cooldown=3)


@strat("b_gap_open_3min_stop", "갭상승 시초가 매수 + 3분 시간 손절", "시간·갭", "TILNOTE 단타 강의 요약 묶음(페이지 미특정) — Y02", 1,
       "갭상승일(시가>전일 종가)에 시초가 매수를 전제로 한 청산 규칙. 손절=당일 시가 이탈, 개장 후 3분 안에 시가 부근을 돌파하는 양봉이 없으면 매도. "
       "해석: 엔진이 첫 봉 종가에서 판단하므로 09:31 시가에 매수(첫 1분봉이 시가 아래로 끝난 날은 이미 손절된 경우라 진입하지 않음 → 결과가 유리하게 치우칠 수 있음), "
       "돌파 양봉=시가 아래에서 시작해 시가 위로 끝난 양봉 또는 종가>첫 봉 고가인 양봉이 09:33까지 없으면 다음 시가에 청산, 익절 2R")
def s_gap_open_3min(F):
    do, pdc = F.ctx["dopen"], F.ctx["pdc"]
    L = (F.tod == 0) & (do > pdc)
    h0 = day_first(F, F.h)
    brk = (F.c > F.o) & (((F.o < do) & (F.c > do)) | (F.c > h0)) & (F.tod >= 1)
    ex = (F.tod == 2) & ~(dcum(F, brk.astype(float)) > 0)
    return Plan(build(F, L, None, stop_arr=(do, do), rr=2.0, tag="y02"), exit_long=ex)


@strat("b_gap_first_bear_short", "갭상승 첫 1분봉 장대음봉 = 하락 신호", "시간·갭", "TILNOTE 단타 강의 요약 묶음(페이지 미특정) — Y03", 1,
       "갭상승(7% 이상 갭은 제외) 뒤 첫 1분봉이 대량 거래 장대음봉이면 하락 전환 신호. "
       "해석: 출처의 '매도 신호'를 09:31 시가 매도(SOXS 매수)로 옮겨 방향만 시험, 장대음봉=몸통>=전일 1분봉 평균 몸통의 2배, 대량=전일 첫 1분봉 거래량 이상, "
       "손절=첫 봉 고가, 익절 2R. 7% 기준은 국내 개별주 수치를 그대로 씀")
def s_gap_first_bear(F):
    gap = F.ctx["gap"]
    pb, pv0 = prevday(F, np.abs(body(F)), "mean"), prevday(F, F.v, "first")
    Sx = (F.tod == 0) & (gap > 0) & (gap < 0.07) & (-body(F) >= 2 * pb) & (F.v >= pv0)
    return Plan(build(F, None, Sx, stop="bar", rr=2.0, tag="y03"))


@strat("b_kijun3_stoch_pullback", "3분 기준봉 + 1분 스토캐스틱 과매도 눌림", "거래량", "lilys.ai 단타 중급 강의 요약(강사 '양매매윤'으로 표기, 미검증) — Y04", 1,
       "3분봉 기준봉 뒤 조정 구간(완성된 3분봉 종가가 기준봉 종가 아래·시가 위)에서 1분봉 스토캐스틱 슬로우 %K가 20 이하로 내려오는 봉에 매수, 종가가 1분봉 일목 구름 위일 때만. 손절=기준봉 시가. "
       "해석: 기준봉=양봉·몸통과 거래량이 직전 20봉 평균의 2배 이상, 스토캐스틱 5-3-3, 일목 9-26-52, 기준봉 뒤 30분까지 유효(저가가 기준봉 시가에 닿으면 무효), 분할 매수는 1회 진입으로 단순화, 익절 2R")
def s_kijun3_stoch(F):
    ks = kijun_state(F, 3, 10)
    H, kd = HTF(F, 3)
    hc = up(H.c, kd)
    K, _ = STO(F, 5, 3, 3)
    _, _, sa, sb = ICHI(F)
    pb = (ks["since"] >= 1) & (hc < ks["c"]) & (hc > ks["o"]) & ~(ks["lmin"] <= ks["o"])
    L = pb & (K <= 20) & (shf(K) > 20) & (F.c > np.fmax(sa, sb))
    return Plan(build(F, L, None, stop_arr=(ks["o"], ks["o"]), rr=2.0, tag="y04"))


def _kijun_break(F, n=3, life=10, extra=True):
    """n분 기준봉이 완성된 뒤 F 봉 종가가 기준봉 종가를 처음 넘는 봉(그 전에 기준봉 시가를 건드리지 않았을 것)."""
    ks = kijun_state(F, n, life)
    cond = (ks["since"] >= 1) & (F.c > ks["c"]) & ~(ks["lmin"] <= ks["o"]) & extra
    return first_per(cond, ks["kid"]), ks


@strat("b_kijun3_close_break", "3분 기준봉 종가 돌파", "거래량", "lilys.ai 단타 중급 강의 요약(강사 '양매매윤'으로 표기, 미검증) — Y05", 1,
       "3분봉 기준봉이 선 뒤 1분봉 종가가 기준봉 종가를 처음 넘으면 매수. 손절=기준봉 시가 이탈. "
       "해석: 기준봉=양봉·몸통과 거래량이 직전 20봉 평균의 2배 이상, 기준봉 뒤 30분까지 유효(저가가 기준봉 시가에 닿으면 무효), 기준봉 하나당 1회, 익절 2R")
def s_kijun3_break(F):
    L, ks = _kijun_break(F)
    return Plan(build(F, L, None, stop_arr=(ks["o"], ks["o"]), rr=2.0, tag="y05"))


@strat("b_mid_bb_break_3m", "3분봉 중심선+볼린저 상단 동시 돌파", "오실레이터", "lilys.ai '필승단타법' 영상 요약(채널 미확인) — Y06", 3,
       "당일 최고·최저의 중간값(중심선)과 볼린저밴드 상단이 가까워진 뒤 3분봉 양봉이 두 선을 함께 돌파하면 매수. "
       "해석: 중심선=직전 봉까지의 당일 (고가+저가)/2, 볼린저 20/2, '가까워짐'=두 선 간격이 종가의 0.3% 이내, 개장 15분 뒤부터, 손절=중심선, 익절 2R(출처에 청산 규칙 없음)")
def s_mid_bb_break(F):
    _, u, _ = BB(F)
    pm, pu = shf((HOD(F) + LOD(F)) / 2), shf(u)
    near = np.abs(pu - pm) / F.c <= 0.003
    L = near & (F.c > F.o) & (F.c > np.fmax(pm, u)) & (shf(F.c) <= np.fmax(pm, pu)) & (bso(F) >= 5)
    return Plan(build(F, L, None, stop_arr=(pm, pm), rr=2.0, tag="y06"))


@strat("b_ma10_34_rsi_5m", "5분봉 10·34 이평 교차 + RSI 55/45", "이동평균", "마하세븐의 초단타 스캘핑으로 소개된 영상 요약(lilys.ai, 본인 확인 안 됨) — Y07", 5,
       "5분봉 10이평이 34이평을 상향 돌파하고 RSI>55면 매수, 하향 돌파하고 RSI<45면 매도(SOXS). 반대 교차에 청산. "
       "해석: 단순이평, RSI 14, 손절 -0.5%·익절 +1%(출처는 '짧게 정해 기계적으로'라고만 함)")
def s_ma10_34_rsi(F):
    a, b, r = S(F, 10), S(F, 34), R(F, 14)
    return Plan(build(F, xup(a, b) & (r > 55), xdn(a, b) & (r < 45), stop="pct0.5", rr=2.0, tag="y07"),
                exit_long=xdn(a, b), exit_short=xup(a, b))


@strat("b_ma5_hold_red_3m", "3분봉 5이평 비훼손 음봉 매수", "거래량", "lilys.ai '3분봉 단타매매 기법' 영상 요약(채널 미확인) — Y08", 3,
       "3분봉 기준봉 뒤 조정에서 5이평을 깨지 않는 거래량 감소 음봉(종가가 기준봉 종가 이하)에 매수. 손절=기준봉 몸통 중간선. "
       "해석: 기준봉=양봉·몸통과 거래량이 직전 20봉 평균의 2배 이상, 거래량 감소=직전 봉보다 적음, 기준봉 뒤 10봉까지 유효, 분할 매수는 1회로 단순화, 익절 2R. "
       "종목 조건(거래대금 순위 등)은 ETF 한 종목이라 적용하지 못함")
def s_ma5_hold_red(F):
    ks = kijun_state(F, 3, 10)
    s5 = S(F, 5)
    mid = (ks["o"] + ks["c"]) / 2
    L = (ks["since"] >= 1) & (F.c < F.o) & (F.c >= s5) & (F.v < shf(F.v)) & (F.c <= ks["c"]) & (F.c > mid) & ~(ks["lmin"] <= mid)
    return Plan(build(F, L, None, stop_arr=(mid, mid), rr=2.0, tag="y08"))


@strat("b_surge_pullback_ma20", "장대양봉 뒤 첫 눌림목(음봉 2~4개 → 양봉)", "거래량", "lilys.ai '급등주 분봉 매수 포인트' 영상 요약 — Y09(b)", 1,
       "대량 거래 장대양봉 뒤 음봉 2~4개가 이어지며 이평선 부근에서 멈추고 양봉으로 바뀌면 매수. "
       "해석: 1분봉(출처는 봉 주기 미기재), 장대양봉=몸통과 거래량이 직전 20봉 평균의 2배 이상, 이평=20이평(음봉 저가가 ±0.2% 이내), 장대양봉 뒤 10봉까지 유효, 손절=눌림 저점, 익절 2R")
def s_surge_pullback(F):
    ks = kijun_state(F, 1, 10)
    s20 = S(F, 20)
    run = shf(runlen(F.c < F.o))  # 직전 봉까지 이어진 음봉 수
    cand = (ks["since"] >= 3) & (F.c > F.o) & (run >= 2) & (run <= 4) & (ks["since"] > run)
    sigs = []
    for i in np.flatnonzero(cand):
        k = int(run[i])
        lo, ma = F.l[i - k:i], s20[i - k:i]
        if np.any(np.abs(lo / ma - 1) <= 0.002):
            sigs.append(Sig(i=int(i), side=1, stop=float(min(lo.min(), F.l[i])), rr=2.0, tag="y09b"))
    return Plan(sigs)


@strat("b_box_break_vol", "분봉 박스 상단 돌파 + 거래량", "가격 행동", "lilys.ai '급등주 분봉 매수 포인트' 영상 요약 — Y09(d)", 1,
       "분봉 박스권 상단을 거래량과 함께 돌파하면 매수, 양봉이 이미 3개 이어졌으면 추격하지 않음. "
       "해석: 1분봉, 박스=직전 20봉 고저 폭 1% 이내, 종가가 박스 상단 돌파·거래량>=20봉 평균의 2배, 손절=박스 중간값, 익절 2R")
def s_box_break(F):
    hh, ll = shf(rmax(F.h, 20)), shf(rmin(F.l, 20))
    chase = shf(runlen(F.c > F.o)) >= 3
    L = ((hh - ll) / ll <= 0.01) & (F.c > hh) & (F.v >= 2 * VMA(F)) & (bso(F) >= 20) & ~chase
    mid = (hh + ll) / 2
    return Plan(build(F, L, None, stop_arr=(mid, mid), rr=2.0, tag="y09d"), cooldown=5)


@strat("b_vwap_hold5_open", "장 초반 VWAP 5분 안착 매수", "VWAP", "앤드류 아지즈 책을 요약한 영상(부자회사원)의 lilys.ai 노트 — Y14", 1,
       "개장 후 5분은 관망. 그 뒤 약 5분간 가격이 VWAP 위에서 보합을 유지하면 매수. 손절=VWAP 하방 이탈, 익절=5분봉상 신저점이 나오면 매도. "
       "해석: 09:35 이후 1분봉 5개 종가가 모두 VWAP 위이고 그 5봉 고저 폭이 0.5% 이내, 신호는 10:30까지('장 초반'), "
       "손절=신호 시점 VWAP 가격 또는 1분봉 종가<VWAP, 신저점=완성된 5분봉 저가<직전 5분봉 저가")
def s_vwap_hold5(F):
    vw, _ = VW(F)
    H, kd = HTF(F, 5)
    L = (rmin(F.c - vw, 5) > 0) & ((rmax(F.h, 5) - rmin(F.l, 5)) / F.c <= 0.005) & (F.tod >= 9) & (F.tod <= 60)
    newlow = up((H.l < shf(H.l)) & (H.day == shf(H.day)), kd) > 0
    return Plan(build(F, L, None, stop_arr=(vw, vw), rr=0, tag="y14"),
                exit_long=(htf_event(kd) & newlow) | (F.c < vw), cutoff_tod=60, cooldown=5)


@strat("b_tod_mom_30", "첫 30분·마감 전 30분 방향 → 마지막 30분", "시간·갭", "lilys.ai '단타 비법 천기누설' 영상 요약(서울대 석사 논문 인용이라고 함) — Y18", 1,
       "첫 30분(09:30~10:00) 또는 마감 전 두 번째 30분(15:00~15:30)에 올랐으면 15:30에 매수해 종가에 청산(출처는 국내장 9:00~9:30·14:30~15:00 → 15:00~15:30). "
       "해석: 미국장 시각으로 환산, 구간 수익률=구간 첫 시가 대비 끝 종가, 손절·익절 없음")
def s_tod_mom(F):
    def at_tod(t):
        return pd.Series(np.where(F.tod == t, F.c, np.nan)).groupby(F.day).transform("max").to_numpy()

    c10, c15 = at_tod(29), at_tod(329)
    L = (F.tod == 359) & ((c10 > F.ctx["dopen"]) | (F.c > c15))
    return Plan(build(F, L, None, stop=NOSTOP, rr=0, tag="y18"), cutoff_tod=389)


def _gap_open(F, extra, tag):
    do, pdc = F.ctx["dopen"], F.ctx["pdc"]
    L = (F.tod == 0) & (do > pdc) & extra
    h0 = day_first(F, F.h)
    brk = (F.c > F.o) & (((F.o < do) & (F.c > do)) | (F.c > h0)) & (F.tod >= 1)
    ex = (F.tod == 2) & ~(dcum(F, brk.astype(float)) > 0)
    return Plan(build(F, L, None, stop_arr=(do, do), rr=2.0, tag=tag), exit_long=ex)


@strat("b_gap_open_newhigh", "시초가 매수(일봉 신고가일 때만) + 3분 시간 손절", "시간·갭", "lilys.ai 시초가 단타 노트(전제 조건) + TILNOTE 요약(청산) — Y30·Y02", 1,
       "시초가 매매는 일봉이 신고가인 종목에서만 한다는 전제를 b_gap_open_3min_stop에 붙인 것. "
       "해석: 신고가=전일 종가가 직전 10거래일 종가 중 최고(출처는 기간 미기재, 분봉 자료 범위 때문에 10일로 정함. 앞 10거래일 자료가 없는 날은 신호 없음), 나머지는 b_gap_open_3min_stop과 같음(익절 2R)")
def s_gap_open_newhigh(F):
    dc = pd.Series(F.c).groupby(F.day).last().shift(1)
    ok = (dc >= dc.rolling(10).max()).to_numpy()[F.day]
    return _gap_open(F, ok, "y30")


@strat("b_vwap_break_failstop", "VWAP 돌파 매수 / 실패 시 즉시 손절", "VWAP", "디시 나스닥 마이너 갤러리 '(기법 공개) 단타할때 이 지표 활용해봐' — C01", 1,
       "1분봉 종가가 VWAP을 상향 돌파하면 매수, 돌파에 실패하면(종가가 다시 VWAP 아래) 바로 손절. "
       "해석: 가격 손절=신호 시점 VWAP, 익절 2R(출처에 익절 없음). 출처는 VWAP 아래는 숏 유리라고도 하나 매도 규칙은 없어 매수만 구현")
def s_vwap_break_fail(F):
    vw, _ = VW(F)
    L = xup(F.c, vw) & (bso(F) >= 1)
    return Plan(build(F, L, None, stop_arr=(vw, vw), rr=2.0, tag="c01"), exit_long=F.c < vw)


def _c03(F, kind):
    s20, do = S(F, 20), F.ctx["dopen"]
    if kind == "break":
        L = (F.c > np.fmax(s20, do)) & (shf(F.c) <= np.fmax(shf(s20), do))
    else:
        L = (shf(F.c) > shf(s20)) & (F.l <= s20 * 1.002) & (F.c > s20) & (F.c > F.o)
    L &= bso(F) >= 1
    st = s20 * 0.99
    return Plan(build(F, L, None, stop_arr=(st, st), rr=2.0, tag="c03" + kind[0]),
                exit_long=F.c < s20, trail_long=st, cutoff_tod=90, flat_tod=90)


@strat("b_open_ma20_break_3m", "개장 후 3분봉 시가·20이평 돌파 + 20선 -1% 스탑", "이동평균", "디시 해외주식 갤러리 '미장 단타 손절에 대한 고찰' — C03", 3,
       "개장 후 3분봉이 당일 시가와 20이평을 함께 상향 돌파하면 매수. 스탑로스=3분봉 20선의 -1%, 종가가 20선을 이탈하면 전량 정리, 개장 후 1시간~1시간 30분 안에 매매 마감. "
       "해석: 직전 봉 종가는 둘 중 하나 아래, 스탑은 올라갈 때만 따라 올림, 11:00에 신규 진입 중단·잔량 청산, 분할 매수(1:1:2)는 1회로 단순화, 익절 2R. 종목 조건(개장 후 거래량 급증 종목)은 적용하지 못함")
def s_open_ma20_break(F):
    return _c03(F, "break")


@strat("b_ma20_touch_stop1pct_3m", "개장 후 3분봉 20이평 지지 눌림 + 20선 -1% 스탑", "이동평균", "디시 해외주식 갤러리 '미장 단타 손절에 대한 고찰' — C03", 3,
       "개장 후 3분봉에서 20이평 지지가 나오는 눌림목에 매수. 스탑로스=20선의 -1%, 종가가 20선 이탈 시 전량 정리, 개장 후 1시간 30분 안에 마감. "
       "해석: 지지=직전 봉 종가>20이평이고 저가가 20이평의 +0.2% 이내까지 닿은 뒤 20이평 위 양봉 마감, 11:00 신규 진입 중단·잔량 청산, 분할 매수는 1회로 단순화, 익절 2R")
def s_ma20_touch_1pct(F):
    return _c03(F, "touch")


@strat("b_rsi_70_30_5m", "5분봉 RSI 70/30 역추세(반전 보유)", "오실레이터", "디시 차트 갤러리 '5분봉 RSI를 이용한 단타 매매' — C06", 5,
       "5분봉 RSI가 70을 뚫으면 지켜보다가 숏(SOXS), RSI가 30을 하방 돌파하면 숏을 익절하고 롱. 반대 신호까지 보유(손절 규칙 없음). "
       "해석: RSI 14, '지켜보다가'=RSI가 70 위에서 다시 70 아래로 내려오는 봉")
def s_rsi_70_30(F):
    r = R(F, 14)
    return Plan(build(F, xdn(r, 30), xdn(r, 70), stop=NOSTOP, rr=0, tag="c06"), reverse=True)


@strat("b_stoch_triple", "스토캐스틱 패스트 20·50·100 삼중 일치", "오실레이터", "디시 해외선물 갤러리 '1분봉 단타칠 때' — C08", 1,
       "1분봉 스토캐스틱 패스트 %K 세 개(기간 20·50·100)가 모두 과매도(20 이하)에 들어가면 매수, 모두 과매수(80 이상)에 들어가면 매도(SOXS)·매수분 청산. "
       "해석: 출처는 '일치할 때를 본다'는 참고 지표 수준이라 진입·청산을 이렇게 정함, 세 조건이 처음 함께 성립한 봉에 진입, 손절 -0.3%")
def s_stoch_triple(F):
    ks = [STO(F, n, 1, 3)[0] for n in (20, 50, 100)]
    os_ = (ks[0] <= 20) & (ks[1] <= 20) & (ks[2] <= 20)
    ob = (ks[0] >= 80) & (ks[1] >= 80) & (ks[2] >= 80)
    return Plan(build(F, os_ & ~shb(os_), ob & ~shb(ob), stop="pct0.3", rr=0, tag="c08"), exit_long=ob, exit_short=os_)


@strat("b_two_long_red_5m", "5분봉 긴 음봉 2개 역추세 매수", "가격 행동", "디시 전자화폐 갤러리 '스캘핑마스터님의 5분봉 스캘핑 매매법' — C15", 5,
       "5분봉에서 긴 음봉이 2개 연속 나오면 매수, 0.1~0.5% 익절. "
       "해석: 긴 음봉=몸통>=직전 20봉 평균 몸통의 1.5배, 익절 +0.3%, 손절=당일 저가(신호 시점) 이탈, 음봉마다 물량을 늘리는 물타기는 엔진이 지원하지 않아 1회 진입")
def s_two_long_red(F):
    b = body(F)
    big = -b >= 1.5 * shf(rmean(np.abs(b), 20))
    L = big & shb(big) & (bso(F) >= 1)
    lod = LOD(F)
    return Plan(build(F, L, None, stop_arr=(lod, lod), rr=0, target_pct=0.3, tag="c15"))


def _fix(sl, tp):
    def fn(F):
        do, at = F.ctx["dopen"], F.tod == 2
        return Plan(build(F, at & (F.c > do), at & (F.c < do), stop=f"pct{sl}", rr=0, target_pct=tp, tag=f"fix{sl}/{tp}"))

    return fn


for _sl, _tp, _why in (
    (0.2, 0.4, "손절 0.2% 내외(디시 차트 갤러리 '1분봉 단타' 글), 익절은 출처에 없어 2R"),
    (0.5, 0.5, "0.5% 기계적 손절(디시 코인 스캘핑 글) + 손익비 1:1(디시 해외선물 갤러리)"),
    (1.0, 1.0, "손절 -1%~-1.5%(디시 해외주식 갤러리) + 손익비 1:1(디시 해외선물 갤러리)"),
    (1.0, 1.5, "손절 1%·익절 1.5%(TILNOTE 업비트 1분봉 스켈핑 가이드의 청산 규칙, Y25)"),
    (1.0, 2.0, "손절 -1%, 익절 +2%(과제 예시 쌍 — 카탈로그에 따르면 출처에서 그대로 확인된 쌍은 아님)"),
    (2.0, 4.0, "손절 -2~-3%·익절 +4~+6%(디시 미국 주식 갤러리)의 아래쪽 값, 손절 -2%는 수급단타왕 글(O05)에도 나옴"),
    (3.0, 6.0, "손절 -2~-3%·익절 +4~+6%(디시 미국 주식 갤러리)의 위쪽 값"),
):
    strat(f"b_fix_sl{int(round(_sl * 10)):02d}_tp{int(round(_tp * 10)):02d}", f"고정 손절 -{_sl:g}% / 익절 +{_tp:g}%", "고정 % 청산",
          "디시 갤러리 글 모음의 고정 % 손절·익절 규칙 — C17", 1,
          f"청산 규칙만 있는 항목이라 중립 진입에 붙여 시험. {_why}. "
          "해석: 진입=첫 3분봉 방향(09:33에 종가>시가면 매수, 종가<시가면 SOXS 매수), 하루 1회")(_fix(_sl, _tp))


@strat("b_tenkan_break_3m", "장대양봉 뒤 일목 전환선 돌파", "추세 지표", "디시 실전주식투자 갤러리 '단타왕 매매기법 공개'(3분봉 서술은 다른 글일 수 있음) — C24", 3,
       "장대양봉 이후 3분봉 종가가 전환선을 강하게 상향 돌파하면 매수, 수익 1~3%면 바로 매도, 전환선 이탈 시 손절. "
       "해석: 전환선 9, 장대양봉=몸통과 거래량이 직전 20봉 평균의 2배 이상이고 최근 10봉 안, '강하게'=돌파 봉 몸통>=평균의 1.5배, 익절 +1%, 손절=3분봉 종가<전환선")
def s_tenkan_break(F):
    ks = kijun_state(F, 3, 10)
    t = ICHI(F)[0]
    b = body(F)
    L = (ks["since"] >= 1) & xup(F.c, t) & (b >= 1.5 * shf(rmean(np.abs(b), 20)))
    return Plan(build(F, L, None, stop=NOSTOP, rr=0, target_pct=1.0, tag="c24"), exit_long=F.c < t)


@strat("b_heikin_2bar_bb", "하이킨아시 밑꼬리 없는 양봉 2개 + 기준선 위", "추세 지표", "디시 해외주식 갤러리 '하이킨아시 캔들을 사용한 단타방법' — C26", 1,
       "하이킨아시에서 밑꼬리 없는 양봉이 나오면 다음 봉까지 확인(2개 연속)하고 매수, 거래량이 붙고 기준선을 확실히 넘어 있어야 함. "
       "청산=윗꼬리 없이 밑꼬리 달린 음봉, 또는 위아래 꼬리가 모두 달린 십자형 봉. "
       "해석: 기준선=볼린저(20,2) 중심선(HA 시가·종가 모두 위), 거래량>=직전 20봉 평균, 십자형=몸통이 범위의 30% 이하, 손절 규칙 없음")
def s_heikin_2bar(F):
    o, h, l, c = F.ind("ha", lambda: tuple(N(x) for x in heikin_ashi(F.df)))
    m, _, _ = BB(F)
    eps = 1e-9
    green = (c > o) & (np.abs(l - o) < eps)
    L = (runlen(green) == 2) & (c > m) & (o > m) & (F.v >= VMA(F))
    bear = (c < o) & (np.abs(h - o) < eps) & (l < c - eps)
    doji = (h > np.maximum(o, c) + eps) & (l < np.minimum(o, c) - eps) & (np.abs(c - o) <= 0.3 * (h - l))
    return Plan(build(F, L, None, stop=NOSTOP, rr=0, tag="c26"), exit_long=bear | doji)


@strat("b_bb_close_out_rev_15m", "15분봉 볼밴 이탈 마감 뒤 반전봉", "오실레이터", "디시 차트 갤러리 '볼밴매매법'(비트코인 선물) — C30", 15,
       "15분봉이 하단 밴드 밖에서 마감한 다음 봉이 양봉이면 매수, 상단 밴드 밖 마감 다음 봉이 음봉이면 매도(SOXS). 반대 신호에 청산·반전, 물타기·손절 없음. "
       "해석: 볼린저 20/2. 1분봉의 비슷한 규칙은 기존 bb_reentry")
def s_bb_out_rev(F):
    _, u, l = BB(F)
    L = (shf(F.c) < shf(l)) & (F.c > F.o) & (bso(F) >= 1)
    Sx = (shf(F.c) > shf(u)) & (F.c < F.o) & (bso(F) >= 1)
    return Plan(build(F, L, Sx, stop=NOSTOP, rr=0, tag="c30"), reverse=True)


@strat("b_soxl_breakout_141", "SOXL Breakout (시가 +1.41%)", "기준 가격", "TradingView 공개 스크립트 'SOXL Breakout'(영문) — F05", 5,
       "5분봉 종가가 당일 시가의 +1.41% 위로 올라서면 매수(하루 1회), 손절=트리거 가격의 -8%. "
       "해석: 원 스크립트는 다음 날 아침 시가에 청산하지만 엔진이 당일 청산만 지원해 장 마감에 청산")
def s_soxl_breakout(F):
    trig = F.ctx["dopen"] * 1.0141
    return Plan(build(F, first_per_day(F, F.c > trig), None, stop_arr=(trig * 0.92, trig * 0.92), rr=0, tag="f05"))


# ------------------------------------------------------------ Y: 나머지(B 등급)
@strat("b_ma_converge_align", "이평 수렴 뒤 정배열 첫 양봉", "이동평균", "lilys.ai '급등주 분봉 매수 포인트' 영상 요약 — Y09(e)", 1,
       "5·20·60 이평이 모였다가 벌어지며 정배열(5>20>60)이 시작되는 첫 양봉에 매수, 양봉이 이미 3개 이어졌으면 추격하지 않음. "
       "해석: 1분봉 단순이평, 수렴=직전 5봉 안에 세 이평의 최대 간격이 종가의 0.3% 이내, 손절=20이평(신호 시점 가격 또는 종가 이탈), 익절 2R")
def s_ma_converge(F):
    s5, s20, s60 = S(F, 5), S(F, 20), S(F, 60)
    spread = (np.fmax(np.fmax(s5, s20), s60) - np.fmin(np.fmin(s5, s20), s60)) / F.c
    al = (s5 > s20) & (s20 > s60)
    chase = shf(runlen(F.c > F.o)) >= 3
    L = al & ~shb(al) & (rmin(shf(spread), 5) <= 0.003) & (F.c > F.o) & ~chase
    return Plan(build(F, L, None, stop_arr=(s20, s20), rr=2.0, tag="y09e"), exit_long=F.c < s20, cooldown=5)


@strat("b_kijun_pullback_volreturn_3m", "돌파 양봉 뒤 거래량 감소 눌림 → 거래량 재유입", "거래량", "lilys.ai '돌파 & 눌림목 공략 단타 스캘핑' 영상 요약 — Y10", 3,
       "거래량 급등 돌파 양봉 뒤 거래량이 줄어드는 눌림이 나오고, 거래량과 매수세가 다시 따라붙는 양봉에 매수. 3분봉 5이평이 깨지면 청산, 손절=기준봉 시가. "
       "해석: 돌파 양봉=기준봉(몸통·거래량이 직전 20봉 평균의 2배 이상), 눌림=기준봉 뒤 봉들의 평균 거래량<기준봉의 50%이고 직전 봉 종가<기준봉 종가, "
       "재유입=직전 봉보다 거래량이 많고 직전 봉 고가를 넘는 양봉, 기준봉 뒤 10봉까지 유효. '저항에서 절반 청산'은 엔진이 지원하지 않아 5이평 이탈에 전량 청산")
def s_kijun_pullback_vol(F):
    ks = kijun_state(F, 3, 10)
    s5 = S(F, 5)
    pv = shf(ks["vsum"]) / np.maximum(shf(ks["since"]), 1)
    L = ((ks["since"] >= 2) & (shf(ks["kid"]) == ks["kid"]) & (pv < 0.5 * ks["v"]) & (shf(F.c) < ks["c"])
         & (F.c > F.o) & (F.v > shf(F.v)) & (F.c > shf(F.h)) & ~(ks["lmin"] <= ks["o"]))
    return Plan(build(F, L, None, stop_arr=(ks["o"], ks["o"]), rr=0, tag="y10"), exit_long=F.c < s5)


@strat("b_open_above_pdh_orb5", "시가가 주요 구간 위일 때 첫 5분 고가 돌파", "기준 가격", "lilys.ai '확률 95% 당일 단타 매매법' 영상 요약 — Y11", 1,
       "시가가 중요한 구간을 돌파해 시작한 날에만, 1분봉에서 주요 구간을 돌파하는 순간 매수. "
       "해석: '주요 구간'은 재량이라 카탈로그의 근사를 씀 — 당일 시가>전일 고가인 날, 1분봉 종가가 첫 5분 고가를 처음 넘으면 매수, 손절=당일 시가, 익절 2R")
def s_open_above_pdh(F):
    orh, _ = opening_range(F, 5)
    do = F.ctx["dopen"]
    L = first_per_day(F, (do > F.ctx["pdh"]) & (F.c > orh) & (F.tod >= 5))
    return Plan(build(F, L, None, stop_arr=(do, do), rr=2.0, tag="y11"))


@strat("b_morning10_kijun", "아침 10분 필터(갭 3~4%대·거래량 증가) + 기준봉 돌파", "시간·갭", "lilys.ai '아침 10분 단타 매매 방법' 영상 요약 — Y12", 1,
       "개장 10분 동안 전일보다 거래량이 많이 터지고 3~4%대 갭상승인 날에만 기준봉 매매. "
       "해석: 종목 선정 규칙을 매매일 필터로 옮김 — 갭 +3% 이상 +5% 미만, 09:30~09:40 거래량>전일 같은 구간 거래량, 09:40 이후 b_kijun3_close_break와 같은 진입(손절=기준봉 시가, 익절 2R). 갭 기준은 국내 개별주 수치 그대로")
def s_morning10(F):
    gap = F.ctx["gap"]
    v10 = pd.Series(np.where(F.tod < 10, F.v, 0.0)).groupby(F.day).sum()
    ok = (gap >= 0.03) & (gap < 0.05) & (v10.to_numpy()[F.day] > v10.shift(1).to_numpy()[F.day]) & (F.tod >= 9)
    L, ks = _kijun_break(F, extra=ok)
    return Plan(build(F, L, None, stop_arr=(ks["o"], ks["o"]), rr=2.0, tag="y12"))


@strat("b_vol_above_ma5_3m", "5이평 위 거래량 급증 매수 / 5이평 이탈 매도", "거래량", "lilys.ai 단타 강의 요약 묶음(영상 미특정) — Y13", 3,
       "거래량이 터질 때 5일선 위에 있으면 매수, 5일선이 깨지면 매도, 손절 범위 1~2%. "
       "해석: '5일선'이 일봉인지 불명이라 3분봉 5이평으로 시험, 거래량 급증=직전 20봉 평균의 2배 이상인 양봉, 손절 -2%, 청산=3분봉 종가<5이평. "
       "'장대양봉에서 절반 익절 뒤 본절컷'은 엔진이 지원하지 않아 빠짐")
def s_vol_above_ma5(F):
    s5 = S(F, 5)
    L = (F.v >= 2 * VMA(F)) & (F.c > s5) & (F.c > F.o)
    return Plan(build(F, L, None, stop="pct2", rr=0, tag="y13"), exit_long=F.c < s5, cooldown=3)


@strat("b_abcd_5m", "5분봉 ABCD 패턴", "가격 행동", "앤드류 아지즈 책을 요약한 영상(부자회사원)의 lilys.ai 노트 — Y15", 5,
       "급등 고점 A, 눌림 저점 B 뒤 B보다 높은 저점 C에서 횡보(5분봉 저점 약 3개)·VWAP 지지가 확인되면 C 근처에서 매수, C 저점이 뚫리면 손절, D(A 고가)에서 매도. "
       "해석: A=당일 고가, B=A 뒤 저점(A까지 상승폭의 30% 이상 되돌림), C=연속 3개 5분봉 저가가 B 위에서 0.3% 이내로 모이고 종가가 VWAP 위, "
       "C 구간 고가를 종가로 넘는 봉에 매수, 목표=A 고가 전량(출처의 절반 매도+본절 이동은 엔진 미지원), A 하나당 1회")
def s_abcd(F):
    vw, _ = VW(F)
    ds = day_start(F)
    sigs, used = [], set()
    for i in range(len(F)):
        d0 = ds[i]
        if i - d0 < 6:
            continue
        a = d0 + int(np.argmax(F.h[d0:i - 4]))
        if (int(F.day[i]), a) in used or F.h[a + 1:i].max() > F.h[a]:
            continue
        B_ = F.l[a + 1:i - 3].min()
        rise = F.h[a] - F.l[d0:a + 1].min()
        clo = F.l[i - 3:i]
        if rise <= 0 or (F.h[a] - B_) / rise < 0.3 or clo.min() <= B_ or (clo.max() - clo.min()) / clo.min() > 0.003:
            continue
        if not np.all(F.c[i - 3:i] > vw[i - 3:i]) or F.c[i] <= F.h[i - 3:i].max():
            continue
        used.add((int(F.day[i]), a))
        sigs.append(Sig(i=i, side=1, stop=float(clo.min()), target=float(F.h[a]), tag="y15"))
    return Plan(sigs)


def _newlow(F):
    return (F.l < shf(F.l)) & (bso(F) >= 1)


@strat("b_bb_upper_break_5m", "5분봉 볼린저 상단 돌파(수축 뒤)", "오실레이터", "lilys.ai 요약 묶음(아지즈 책 요약 영상으로 추정) — Y16", 5,
       "5분봉이 볼린저 상단을 강하게 돌파하면 매수, 익절=5분봉상 신저점(저가가 직전 봉 저가보다 낮아짐)이 나오면 매도. "
       "해석: 볼린저 20/2, 돌파=양봉 종가가 상단 상향 돌파, 수축=직전 봉 밴드 폭이 최근 20봉 최소값의 1.1배 이내, 손절=중심선(신호 시점 가격 또는 종가 이탈)")
def s_bb_upper_break(F):
    m, u, l = BB(F)
    bw = shf((u - l) / m)
    L = (bw <= 1.1 * rmin(bw, 20)) & xup(F.c, u) & (F.c > F.o)
    return Plan(build(F, L, None, stop_arr=(m, m), rr=0, tag="y16a"), exit_long=_newlow(F) | (F.c < m))


@strat("b_bb_lower_support_5m", "5분봉 볼린저 하단 지지 매수", "오실레이터", "lilys.ai 요약 묶음(아지즈 책 요약 영상으로 추정) — Y16", 5,
       "5분봉 볼린저 하단 근처에서 지지되면 매수, 손절=하단 근처의 저점, 익절=5분봉상 신저점이 나오면 매도. "
       "해석: 볼린저 20/2, 지지=저가가 하단의 +0.1% 이내까지 닿고 하단 위 양봉 마감, 손절=신호 봉 저가")
def s_bb_lower_support(F):
    _, _, l = BB(F)
    L = (F.l <= l * 1.001) & (F.c > l) & (F.c > F.o)
    return Plan(build(F, L, None, stop="bar", rr=0, tag="y16b"), exit_long=_newlow(F))


@strat("b_vwap_flip_rr3", "VWAP 전환 + 손익비 1:3", "VWAP", "lilys.ai '이동평균선 + 거래량 매매법 (VWAP)' 영상 요약 — Y17", 1,
       "지표 색이 바뀌고 봉이 마감되면 다음 봉에 진입(초록=매수, 빨강=매도·SOXS), 손절=진입 전 봉의 저가(고가), 익절=손절폭의 3배, 색이 다시 바뀌면 정리. "
       "해석: 출처 지표의 계산식이 없어 '색 전환'을 1분봉 종가의 세션 VWAP 돌파로 대체, 목표가 절반 익절은 엔진 미지원이라 3R에 전량")
def s_vwap_flip(F):
    vw, _ = VW(F)
    ok = bso(F) >= 1
    return Plan(build(F, xup(F.c, vw) & ok, xdn(F.c, vw) & ok, stop="bar", rr=3.0, tag="y17"),
                exit_long=F.c < vw, exit_short=F.c > vw)


@strat("b_big_wick_support_1m", "장대양봉 꼬리 구간 3봉 지지 확인", "거래량", "lilys.ai '차원이 다른 기발한 주식기법 7' 영상 요약 — Y19", 1,
       "장대양봉 꼬리에서 1분봉 3개 정도 지지가 나오는 것을 확인하고 매수, 목표 +0.5%(1분봉 목표 0.5~3%의 아래쪽), 바로 반등하지 않으면 손절. "
       "해석: 장대양봉=몸통·거래량이 직전 20봉 평균의 2배 이상, 꼬리 구간=장대양봉 종가(-0.1%)~고가, 지지=연속 3봉 저가가 0.2% 폭 안, 장대양봉 뒤 10봉까지·1회, "
       "손절=3봉 최저가, '바로'=진입 3분 뒤 종가가 진입가 이하이면 청산")
def s_big_wick_support(F):
    ks = kijun_state(F, 1, 10)
    hi3, lo3 = rmax(F.l, 3), rmin(F.l, 3)
    cond = (ks["since"] >= 3) & ((hi3 - lo3) / F.c <= 0.002) & (lo3 >= ks["c"] * 0.999) & (hi3 <= ks["h"])
    L = first_per(cond, ks["kid"])
    return Plan(build(F, L, None, stop_arr=(lo3, lo3), rr=0, target_pct=0.5, tag="y19"), exit_long=time_stop(F, np.flatnonzero(L), 3))


def POC(F, step=0.001):
    """전일+당일(현재 봉까지) 가격대별 거래량이 가장 많은 가격(최대 매물대). 가격대 폭 0.1%."""

    def calc():
        b = np.floor(np.log((F.h + F.l + F.c) / 3) / np.log(1 + step)).astype(int)
        b0, nb = b.min(), b.max() - b.min() + 1  # 배열 크기만 정한다(값에는 미래 자료가 들어가지 않음)
        prev, cur = np.zeros(nb), np.zeros(nb)
        out = np.full(len(F), np.nan)
        for i in range(len(F)):
            if F.is_first[i]:
                prev, cur = cur, np.zeros(nb)
            cur[b[i] - b0] += F.v[i]
            out[i] = (1 + step) ** (int(np.argmax(prev + cur)) + b0 + 0.5)
        return out

    return F.ind(("poc", step), calc)


@strat("b_poc_support_1m", "최대 매물대 돌파·지지 + 1시간봉 추세", "거래량", "lilys.ai '1분봉 스캘핑 추세와 거래량 매매법' 영상 요약 — Y20", 1,
       "1시간봉으로 추세를 확인하고, 1분봉에서 매물대(거래량이 많이 쌓인 가격대)를 추세 방향으로 돌파하거나 지지받을 때 매수. 최대 매물대 선을 하락 돌파하면 손절, 손익비 2:1에서 익절. "
       "해석: 매물대=전일+당일 1분봉을 0.1% 가격대로 나눈 거래량 최대 가격, 추세=종가>완성된 60분봉 20이평, 지지=저가가 매물대 +0.1% 이내·매물대 위 양봉 마감, "
       "2R에서 전량 익절(출처는 50%), 4시간봉 추세는 보지 않음")
def s_poc_support(F):
    poc = POC(F)
    H, kd = HTF(F, 60)
    trend = F.c > up(S(H, 20), kd)
    brk = (F.c > poc) & (shf(F.c) <= shf(poc))
    tch = (shf(F.c) > shf(poc)) & (F.l <= poc * 1.001) & (F.c > poc) & (F.c > F.o)
    L = trend & (brk | tch) & (bso(F) >= 1)
    return Plan(build(F, L, None, stop_arr=(poc, poc), rr=2.0, tag="y20"), cooldown=5)


@strat("b_dmi_ema200_atr_1m", "1분봉 DMI + EMA + ATR 손절, 손익비 3:1", "추세 지표", "lilys.ai '비트선물거래 1분봉단타' 영상 요약 — Y21", 1,
       "DMI로 방향, EMA 위·아래로 롱·숏을 거르고, 손절 폭은 ATR, 손익비 3:1. "
       "해석: DMI 14(+DI가 -DI를 상향 교차하면 매수, 하향 교차하면 매도), EMA 200, 손절 1.5ATR(14), 익절 3R. 출처의 전용 지표 '1분봉 이지 스켈핑 시스템'은 계산식이 없어 빠짐")
def s_dmi_ema200(F):
    _, p, m = ADX(F)
    e200 = E(F, 200)
    return Plan(build(F, xup(p, m) & (F.c > e200), xdn(p, m) & (F.c < e200), stop="atr1.5", rr=3.0, tag="y21"))


@strat("b_doji_vol_pullback", "되돌림 뒤 거래량 실린 도지", "가격 행동", "lilys.ai 1분 스캘핑 요약 묶음(영문 영상 요약) — Y24", 1,
       "되돌림 뒤에 거래량이 실린 도지 캔들이 나오면 진입, 손절=도지 저가 바로 아래. "
       "해석: 상승 추세(도지 종가>20이평)에서 고가가 3봉 연속 낮아진 뒤, 몸통이 범위의 20% 이하이고 거래량이 직전 20봉 평균의 1.5배 이상인 봉을 도지로 보고 다음 봉 종가가 도지 고가를 넘으면 매수, 익절 2R")
def s_doji_vol(F):
    pb = (shf(F.h) < shf(F.h, 2)) & (shf(F.h, 2) < shf(F.h, 3)) & (shf(F.h, 3) < shf(F.h, 4))
    doji = (np.abs(body(F)) <= 0.2 * rng(F)) & (F.v >= 1.5 * VMA(F)) & (F.c > S(F, 20)) & pb
    L = shb(doji) & (F.c > shf(F.h)) & (bso(F) >= 6)
    return Plan(build(F, L, None, stop_arr=(shf(F.l), shf(F.l)), rr=2.0, tag="y24"))


@strat("b_true_breakout_vol", "거래량 동반 진성 돌파", "거래량", "재경일보 '단타 매매 기법 실전 가이드' 기사 — Y26", 1,
       "저항선을 상향 돌파하는 순간 분봉 거래량이 직전 봉 대비 수배 이상 폭증하면 매수, 손익비 1:1.5 이상. "
       "해석: 1분봉, 저항=직전 봉까지의 당일 고가(개장 15분 뒤부터), '수배'=직전 봉의 3배, 손절=돌파 봉 저가, 익절 1.5R")
def s_true_breakout(F):
    ph = shf(HOD(F))
    L = (F.c > ph) & (shf(F.c) <= ph) & (F.v >= 3 * shf(F.v)) & (bso(F) >= 15)
    return Plan(build(F, L, None, stop="bar", rr=1.5, tag="y26"), cooldown=3)


@strat("b_vwap_break_retest", "VWAP 돌파 뒤 되돌림 재안착", "VWAP", "리워드팁 'VWAP 위아래 대응법'·tgparkk 블로그(요약이 두 글을 구분하지 않음) — Y27", 1,
       "VWAP 돌파 직후 추격하지 않고, 되돌림에서 VWAP 위를 유지하는지 확인한 뒤 매수. VWAP이 손절 기준, 장 마감 가까이는 쓰지 않음. "
       "해석: 종가가 VWAP을 상향 돌파한 뒤 10봉 안에(그동안 종가는 계속 VWAP 위) 저가가 VWAP의 +0.1% 이내로 닿는 첫 봉에 매수, "
       "손절=신호 시점 VWAP 가격 또는 종가<VWAP, 익절 2R, 15:30 이후 신규 진입 없음, 분할 진입은 1회로 단순화")
def s_vwap_retest(F):
    vw, _ = VW(F)
    n = len(F)
    L = np.zeros(n, bool)
    for i in np.flatnonzero(xup(F.c, vw) & (bso(F) >= 1)):
        for j in range(i + 1, min(i + 11, n)):
            if F.day[j] != F.day[i] or F.c[j] <= vw[j]:
                break
            if F.l[j] <= vw[j] * 1.001:
                L[j] = True
                break
    return Plan(build(F, L, None, stop_arr=(vw, vw), rr=2.0, tag="y27"), exit_long=F.c < vw, cutoff_tod=359)


@strat("b_red12_break_prevhigh", "음봉 1~2개 눌림 뒤 직전 고점 돌파", "가격 행동", "다음 카페 글(카페명·작성자 미확인) — Y28", 1,
       "1분봉에서 음봉 1~2개로 살짝 눌렀다가 직전 고점을 다시 돌파할 때 매수, 3분봉 마감 직전에 꼬리를 달고 내려오는지 확인. "
       "해석: 양봉 → 음봉 1~2개(저가가 양봉 시가 위) → 종가가 그 봉들의 최고가를 넘는 봉에 매수, 신호 봉이 3분봉의 마지막 1분이고 그 3분봉 윗꼬리가 몸통보다 길면 취소, "
       "손절=눌림 음봉 저가, 익절 2R. 10초봉 부분은 자료가 없어 빠짐")
def s_red12_break(F):
    red, green = F.c < F.o, F.c > F.o
    o3 = shf(F.o, 2)
    cancel = (F.tod % 3 == 2) & ((rmax(F.h, 3) - np.maximum(o3, F.c)) > np.abs(F.c - o3))
    sigs = []
    for k in (1, 2):
        r = shb(red, 1) if k == 1 else shb(red, 1) & shb(red, 2)
        lo = shf(F.l, 1) if k == 1 else np.fmin(shf(F.l, 1), shf(F.l, 2))
        ph = np.fmax(shf(F.h, 1), shf(F.h, 2)) if k == 1 else np.fmax(np.fmax(shf(F.h, 1), shf(F.h, 2)), shf(F.h, 3))
        cond = shb(green, k + 1) & r & (lo > shf(F.o, k + 1)) & (F.c > ph) & (bso(F) >= k + 1) & ~cancel
        sigs += build(F, cond, None, stop_arr=(lo, lo), rr=2.0, tag="y28")
    return Plan(sigs)


@strat("b_trendline_ma20_break", "하락 추세선 + 20이평 동시 돌파", "이동평균", "lilys.ai '추세선을 활용한 단타 매매 방법'(해외선물·나스닥) 영상 요약 — Y29", 1,
       "20선을 넘어갔을 때 진입, 손절=20선을 다시 이탈하거나 추세선 이탈. "
       "해석: 1분봉, 추세선=당일 확정된 최근 두 스윙 고점(좌우 3봉보다 높은 고가, 3봉 뒤 확정)이 낮아질 때 그 둘을 이은 선, 종가가 추세선과 20이평을 함께 처음 넘는 봉에 매수(추세선 하나당 1회), "
       "손절=신호 시점 20이평 가격 또는 종가<20이평, 익절 2R")
def s_trendline_ma20(F):
    s20 = S(F, 20)
    w, n = 3, len(F)
    piv, sigs, used = [], [], -1
    for i in range(2 * w, n):
        j = i - w
        if F.h[j] == F.h[j - w:j + w + 1].max():
            piv.append(j)
        if len(piv) < 2:
            continue
        p1, p2 = piv[-2], piv[-1]
        if p2 == used or F.day[p1] != F.day[i] or F.h[p2] >= F.h[p1] or np.isnan(s20[i]):
            continue
        sl = (F.h[p2] - F.h[p1]) / (p2 - p1)
        above = F.c[i] > F.h[p2] + sl * (i - p2) and F.c[i] > s20[i]
        prev = F.c[i - 1] > F.h[p2] + sl * (i - 1 - p2) and F.c[i - 1] > s20[i - 1]
        if above and not prev and i - 1 >= p2 + w:
            used = p2
            sigs.append(Sig(i=i, side=1, stop=float(s20[i]), rr=2.0, tag="y29"))
    return Plan(sigs, exit_long=F.c < s20)


@strat("b_prev_bull_mid_support", "전일 양봉 50% 지지", "기준 가격", "박병창 원칙으로 소개된 2차 요약 글(TILNOTE, 신뢰도 낮다고 표시됨) — Y31", 1,
       "전일 양봉의 절반(50%) 가격대를 지지선으로 본다. "
       "해석: 전일이 양봉(종가>시가)인 날만, 기준선=(전일 시가+전일 종가)/2, 기준선 위에 있다가 저가가 기준선의 +0.1% 이내로 닿고 기준선 위 양봉 마감하면 매수, "
       "손절=기준선(가격 또는 종가 이탈), 익절 2R. 자료 첫날과 전일이 음봉인 날은 신호 없음")
def s_prev_bull_mid(F):
    po, pc = prevday(F, F.o, "first"), prevday(F, F.c, "last")
    lvl = (po + pc) / 2
    L = (pc > po) & (shf(F.c) > lvl) & (F.l <= lvl * 1.001) & (F.c > lvl) & (F.c > F.o) & (bso(F) >= 1)
    return Plan(build(F, L, None, stop_arr=(lvl, lvl), rr=2.0, tag="y31"), exit_long=F.c < lvl, cooldown=5)


@strat("b_ichi_kijun_pullback_3m", "일목 기준선 눌림목 반등", "추세 지표", "TILNOTE '단타 조건검색식 비법 공개'(Y32) · 디시 해외주식 갤러리 '난 당일 단타 지표는 딱 세개만 씀'(C23)", 3,
       "시세 분출 뒤 하락해 일목균형표 기준선까지 눌린 주가가 기준선에서 지지받고 반등할 때 매수(급락 후 눌림목 찾기), 손절=기준선 이탈. "
       "해석: 3분봉(출처는 일봉 예시·주기 미기재), 기준선 26, 급락=최근 26봉 고가 대비 -1% 이상, 지지=저가가 기준선의 +0.1% 이내로 닿고 기준선 위 양봉 마감, "
       "손절=신호 시점 기준선 가격 또는 종가<기준선, 익절 2R")
def s_ichi_kijun_pullback(F):
    k = ICHI(F)[1]
    hh = rmax(F.h, 26)
    L = ((hh - F.l) / hh >= 0.01) & (F.l <= k * 1.001) & (F.c > k) & (F.c > F.o)
    return Plan(build(F, L, None, stop_arr=(k, k), rr=2.0, tag="y32"), exit_long=F.c < k, cooldown=3)


@strat("b_ma10_pullback_3m", "3분봉 10이평 눌림목", "이동평균", "TILNOTE 조건검색식 글 묶음의 '3분봉 10이평을 기준선으로 쓰는 예' — Y32", 3,
       "3분봉 10이평을 기준선으로 쓴다는 서술만 있어 b_ma20_pullback_1m과 같은 틀로 시험. "
       "해석: 상승 추세(직전 10봉 중 8봉 이상 종가>10이평, 10이평 상승)에서 저가가 10이평의 +0.1% 이내로 닿은 뒤 3봉 안에 10이평 위 양봉 마감하면 매수, "
       "청산=종가가 2봉 연속 10이평 아래, 고정 익절·가격 손절 없음(거래량 조건 없음)")
def s_ma10_pullback_3m(F):
    return _ma_pullback(F, 10, vol_dec=False, tag="y32m")


# ============================================================ C: 커뮤니티 글(B 등급)
@strat("b_break5m_line_1m", "5분봉 돌파캔들 기준선 + 1분봉 진입", "기준 가격", "디시 해외주식 갤러리 '내가 개잡주 단타치는 방법' — C04", 1,
       "5분봉 돌파캔들을 기준으로 선을 긋고 1분봉이 그 선 가까이 왔을 때 매수, 손절=돌파캔들 꼬리 저점, 1분봉에서 최고 거래량이 나오면 매도. "
       "해석: 돌파캔들=종가가 직전 봉까지의 당일 고가를 넘은 5분 양봉, 기준선=그 종가, 이후 30분 안에 1분봉 저가가 기준선의 +0.2% 이내로 내려오고 종가는 -0.2% 위인 첫 봉에 매수, "
       "최고 거래량=당일 1분봉 최대 거래량 경신 봉. 일봉 대량거래일 기준 매도선은 자료가 없어 빠짐. 소형 급등주용 글이라 종목 조건은 적용하지 못함")
def s_break5m_line(F):
    ks = anchor_state(F, 5, 6, lambda H: (H.c > H.o) & (H.c > shf(HOD(H))) & (bso(H) >= 1), "brk5")
    cond = (ks["since"] >= 1) & (F.l <= ks["c"] * 1.002) & (F.c >= ks["c"] * 0.998) & ~(ks["lmin"] <= ks["l"])
    L = first_per(cond, ks["kid"])
    vmax = (F.v > shf(dcum(F, F.v))) & (bso(F) >= 1)
    return Plan(build(F, L, None, stop_arr=(ks["l"], ks["l"]), rr=0, tag="c04"), exit_long=vmax)


@strat("b_channel_macd_15m", "15분봉 채널 지지 + MACD 골든크로스", "오실레이터", "디시 미국 주식 갤러리 '(15분봉) 단타 간단하게 하는법' — C05", 15,
       "오르던 주가가 조정받아 채널 지지선에 닿고 MACD가 골든크로스 나면 매수, MACD가 0선 아래로 다시 내려갈 때까지 보유. "
       "해석: MACD 12-26-9, 채널선=확정된 최근 두 스윙 저점(좌우 2봉보다 낮은 저가)이 높아질 때 그 둘을 이은 선(60봉 이내), 최근 3봉 안에 저가가 채널선 ±0.3%에 닿고 이번 봉에 MACD가 시그널 상향 교차, "
       "손절=채널선 -0.3%(출처에 수치 없음), 청산=MACD선이 0선 하향 돌파")
def s_channel_macd(F):
    m, sg, _ = MACD(F)
    x = xup(m, sg)
    w, piv, sigs = 2, [], []
    for i in range(2 * w, len(F)):
        j = i - w
        if F.l[j] == F.l[j - w:j + w + 1].min():
            piv.append(j)
        if not x[i] or len(piv) < 2:
            continue
        p1, p2 = piv[-2], piv[-1]
        if F.l[p2] <= F.l[p1] or i - p1 > 60:
            continue
        sl = (F.l[p2] - F.l[p1]) / (p2 - p1)
        touch = any(q > p2 and abs(F.l[q] / (F.l[p2] + sl * (q - p2)) - 1) <= 0.003 for q in (i, i - 1, i - 2))
        lv = F.l[p2] + sl * (i - p2)
        if touch and F.c[i] > lv:
            sigs.append(Sig(i=i, side=1, stop=float(lv * 0.997), tag="c05"))
    return Plan(sigs, exit_long=xdn(m, 0))


def _rsi5_mtf(F, kind):
    H, kd = HTF(F, 15)
    r15, r1 = R(H, 5), R(F, 5)
    xu, xd = xup(r15, 30), xdn(r15, 70)  # 15분봉 RSI가 침체/과열 구간을 벗어남
    if kind == "pullback":
        L = (up(xu | shb(xu) | shb(xu, 2), kd) > 0) & (r1 < 20) & (shf(r1) >= 20)
        Sx = (up(xd | shb(xd) | shb(xd, 2), kd) > 0) & (r1 > 80) & (shf(r1) <= 80)
    else:
        ev = htf_event(kd)
        L = ev & (up(xu, kd) > 0) & (r1 > 80)
        Sx = ev & (up(xd, kd) > 0) & (r1 < 20)
    if kind == "pullback":  # 과매도·과매수 봉이 곧 최근 저가·고가라 스윙 손절은 폭이 0에 가까워진다
        return Plan(build(F, L, Sx, stop="atr1.5", rr=2.0, tag="c07p"), cooldown=3)
    return Plan(build(F, L, Sx, stop_arr=swing(F, 10), rr=2.0, tag="c07m"), cooldown=3)


@strat("b_rsi5_mtf_pullback", "15분+1분 RSI(5) — 눌림 해석", "오실레이터", "디시 해외선물 갤러리 '단타 기법 하나 투척' — C07", 1,
       "15분봉 RSI(5)가 과열·침체 구간을 벗어날 때 1분봉 RSI(5)가 과열·침체 구간에 강하게 들어가는 시점에 진입(방향이 요약만으로 불명확). "
       "해석(눌림형): 15분봉 RSI(5)가 30을 상향 돌파한 뒤 15분봉 3개 안에 1분봉 RSI(5)가 20 아래로 내려가면 매수(70 하향 돌파 뒤 1분봉 80 위는 매도·SOXS), "
       "손절=신호 봉 종가에서 ATR(14)의 1.5배(진입 봉이 곧 최근 저가·고가라 스윙 손절을 쓸 수 없음), 익절 2R(출처는 손절·손익비를 각자 판단하라고만 함)")
def s_rsi5_mtf_pullback(F):
    return _rsi5_mtf(F, "pullback")


@strat("b_rsi5_mtf_momentum", "15분+1분 RSI(5) — 모멘텀 해석", "오실레이터", "디시 해외선물 갤러리 '단타 기법 하나 투척' — C07", 1,
       "b_rsi5_mtf_pullback과 같은 글의 다른 해석. "
       "해석(모멘텀형): 15분봉 RSI(5)가 30을 상향 돌파해 마감한 시점에 1분봉 RSI(5)가 80 위면 매수(70 하향 돌파 시점에 1분봉 20 아래면 매도·SOXS), 손절=당일 최근 10봉 저가/고가, 익절 2R")
def s_rsi5_mtf_momentum(F):
    return _rsi5_mtf(F, "momentum")


@strat("b_rsi12_divergence", "RSI(12) 75/25 다이버전스 + 지지·저항", "오실레이터", "디시 차트 갤러리 'RSI 다이버전스' — C09", 1,
       "RSI 12, 과매수 75·과매도 25. 다이버전스가 주요 지지·저항 구간에서 나올 때만 진입. "
       "해석: 1분봉, 스윙 저점=좌우 3봉보다 낮은 저가(3봉 뒤 확정), 직전 스윙 저점과 5~30봉 떨어져 가격 저점은 낮아지고 RSI 저점은 높아지며 앞 저점의 RSI<25, "
       "새 저점이 전일 저가·당일 시가·VWAP 중 하나의 ±0.3% 안이면 확정 봉에 매수(고점 쪽은 전일 고가·시가·VWAP에서 대칭 매도·SOXS), 손절=두 번째 저점(고점), 익절 2R")
def s_rsi12_div(F):
    r = R(F, 12)
    vw, _ = VW(F)
    w, plo, phi, sigs = 3, -1, -1, []
    for i in range(2 * w, len(F)):
        j = i - w
        if F.l[j] == F.l[j - w:j + w + 1].min():
            p, plo = plo, j
            if (p >= 0 and F.day[p] == F.day[i] and 5 <= j - p <= 30 and F.l[j] < F.l[p] and r[j] > r[p] and r[p] < 25
                    and any(abs(F.l[j] / lv - 1) <= 0.003 for lv in (F.ctx["pdl"][j], F.ctx["dopen"][j], vw[j]))):
                sigs.append(Sig(i=i, side=1, stop=float(F.l[j]), rr=2.0, tag="c09"))
        if F.h[j] == F.h[j - w:j + w + 1].max():
            p, phi = phi, j
            if (p >= 0 and F.day[p] == F.day[i] and 5 <= j - p <= 30 and F.h[j] > F.h[p] and r[j] < r[p] and r[p] > 75
                    and any(abs(F.h[j] / lv - 1) <= 0.003 for lv in (F.ctx["pdh"][j], F.ctx["dopen"][j], vw[j]))):
                sigs.append(Sig(i=i, side=-1, stop=float(F.h[j]), rr=2.0, tag="c09"))
    return Plan(sigs)


@strat("b_ma7_20_settle", "7·20 이평 교차 안착봉 진입", "이동평균", "디시 선물·코인 갤러리 글(글 미특정) — C10", 1,
       "7선이 20선을 뚫고 올라가거나 내려오는, 안착한 봉이 마감되면 진입(양방향). 손절은 전저·전고 꼬리 밖에 걸고 바꾸지 않음. "
       "해석: 1분봉 단순이평(봉 주기 미기재), 안착=교차 봉 종가가 두 선 위(아래), 손절=당일 최근 10봉 저가 -0.1%(고가 +0.1%), 익절 2R")
def s_ma7_20(F):
    a, b = S(F, 7), S(F, 20)
    L = xup(a, b) & (F.c > a) & (F.c > b)
    Sx = xdn(a, b) & (F.c < a) & (F.c < b)
    lo, hi = swing(F, 10)
    return Plan(build(F, L, Sx, stop_arr=(lo * 0.999, hi * 1.001), rr=2.0, tag="c10"))


@strat("b_ema25_50_100", "25·50·100 EMA 정배열 눌림 + 50 EMA 스탑", "이동평균", "디시 코인 갤러리 글(글 미특정) — C11", 1,
       "25·50·100 EMA를 쓰고 50 EMA에 스탑로스를 건다(진입 조건은 요약에 없음). "
       "해석: 1분봉, EMA25>50>100 정배열에서 저가가 EMA25에 닿고 그 위 양봉 마감하면 매수, 손절=신호 시점 EMA50 가격 또는 종가<EMA50, 익절 2R")
def s_ema25_50_100(F):
    e25, e50, e100 = E(F, 25), E(F, 50), E(F, 100)
    L = (e25 > e50) & (e50 > e100) & (F.l <= e25) & (F.c > e25) & (F.c > F.o)
    return Plan(build(F, L, None, stop_arr=(e50, e50), rr=2.0, tag="c11"), exit_long=F.c < e50, cooldown=5)


@strat("b_big_candle_retest_wick", "거래량 장대양봉 뒤 리테스트 꼬리 진입", "거래량", "디시 차트 갤러리 '단타하면서 느낀 단타 진입방법' — C13", 1,
       "거래량 실린 장대봉을 기준으로 손절가를 잡고, 리테스트에서 긴 꼬리나 꼬리 2개가 생길 때 진입. "
       "해석: 1분봉 장대양봉(몸통·거래량이 직전 20봉 평균의 2배 이상)만, 20봉 안에 저가가 몸통 하단 1/3까지 내려온 봉에서 아래꼬리>=몸통의 2배이거나 직전 봉과 저가가 ±0.1%로 같은 꼬리 2개면 매수(1회), "
       "손절=장대양봉 저가, 익절 2R. 장대음봉 쪽은 방향 서술이 없어 만들지 않음")
def s_big_retest_wick(F):
    ks = kijun_state(F, 1, 20)
    lw = np.minimum(F.o, F.c) - F.l
    zone = (F.l <= ks["o"] + (ks["c"] - ks["o"]) / 3) & (F.l > ks["l"]) & (lw > 0)
    twin = shb(zone) & (shf(ks["kid"]) == ks["kid"]) & (np.abs(F.l / shf(F.l) - 1) <= 0.001)
    cond = (ks["since"] >= 2) & zone & ((lw >= 2 * np.abs(body(F))) | twin) & ~(ks["lmin"] <= ks["l"])
    return Plan(build(F, first_per(cond, ks["kid"]), None, stop_arr=(ks["l"], ks["l"]), rr=2.0, tag="c13"))


@strat("b_big_candle_tail_5m", "5분봉 장대양봉 눌림 아래꼬리 매수", "거래량", "디시 주식 갤러리 '단타 입문> 초보만 보세요.' — C14", 5,
       "5분봉 장대양봉이 빠질 때 아래꼬리를 길게 남기는 자리에서 매수, 장대양봉 시가 아래로 꺼지면 손절. "
       "해석: 장대양봉=몸통·거래량이 직전 20봉 평균의 2배 이상, 이후 10봉 안에 저가가 장대양봉 몸통 안(시가 위·종가 아래)이고 아래꼬리>=몸통인 첫 봉에 매수, 분할 매수는 1회로 단순화, 익절 2R")
def s_big_tail_5m(F):
    ks = kijun_state(F, 5, 10)
    lw = np.minimum(F.o, F.c) - F.l
    cond = (ks["since"] >= 1) & (F.l < ks["c"]) & (F.l > ks["o"]) & (lw > 0) & (lw >= np.abs(body(F))) & ~(ks["lmin"] <= ks["o"])
    return Plan(build(F, first_per(cond, ks["kid"]), None, stop_arr=(ks["o"], ks["o"]), rr=2.0, tag="c14"))


@strat("b_vol_pattern_rsi30_3m", "3분봉 거래량 패턴(상승 때 증가·눌림 때 감소) + RSI 30", "거래량", "디시 해외주식 갤러리 급등주 글 묶음(글별 구분 안 됨) — C16", 3,
       "3분봉에서 상승 때 거래량이 터지고 눌림 때 줄어드는지 확인하고 RSI 30 이하에서 매수, 3~4% 수익에서 매도, 손절=분봉 저점 이탈. "
       "해석: 당일 최근 30봉의 고점을 기준으로 상승 구간(고점 전 최저가~고점) 평균 거래량>눌림 구간(고점 뒤) 평균의 2배, RSI(14)가 30 이하로 내려온 봉에 매수, 익절 +3%, 손절=최근 5봉 저가. "
       "프리장 거래대금 등 급등주 종목 조건은 적용하지 못함")
def s_vol_pattern_rsi30(F):
    r = R(F, 14)
    ds = day_start(F)
    L = np.zeros(len(F), bool)
    for i in np.flatnonzero((r <= 30) & (shf(r) > 30)):
        w0 = max(i - 29, ds[i])
        if i - w0 < 5:
            continue
        hi = w0 + int(np.argmax(F.h[w0:i + 1]))
        if hi >= i - 1 or hi == w0:
            continue
        lo0 = w0 + int(np.argmin(F.l[w0:hi + 1]))
        if F.v[lo0:hi + 1].mean() > 2 * F.v[hi + 1:i + 1].mean():
            L[i] = True
    return Plan(build(F, L, None, stop="swing5", rr=0, target_pct=3.0, tag="c16"))


@strat("b_pdh_near_engulf", "전고 근처 분봉 눌림 뒤 장악형 캔들", "가격 행동", "디시 차트 갤러리 '올바른 진입 잡는법'(퍼온 글) — C21", 1,
       "일봉상 전고 돌파가 가능한 자리에서 분봉 눌림을 기다려 장악형 캔들에 매수, 재돌파하면 익절, 지지 라인 이탈 시 손절. "
       "해석: 전고=전일 고가, 종가가 전일 고가 아래 2% 이내일 때만, 눌림=직전 두 봉의 고가가 연속으로 낮아짐, 장악형=직전 음봉 몸통을 덮는 양봉, 익절=신호 시점 당일 고가, 손절=최근 5봉 저가")
def s_pdh_near_engulf(F):
    pdh, hod = F.ctx["pdh"], HOD(F)
    bull = (shf(body(F)) < 0) & (F.c > shf(F.o)) & (F.o <= shf(F.c)) & (body(F) > 0)
    pb = (shf(F.h) < shf(F.h, 2)) & (shf(F.h, 2) < shf(F.h, 3))
    L = (F.c <= pdh) & (F.c >= pdh * 0.98) & bull & pb & (bso(F) >= 5)
    return Plan(build(F, L, None, stop="swing5", rr=0, target=(hod, hod), tag="c21"), cooldown=3)


@strat("b_ma5_break_vol", "5이평 돌파 + 거래량, 20이평 손절", "이동평균", "디시 해외주식 갤러리 '난 당일 단타 지표는 딱 세개만 씀' — C23", 1,
       "5선은 돌파 매매의 진입 자리, 20선·60선은 지지선이자 손절선, 거래량 확인. "
       "해석: 1분봉 단순이평(봉 주기 미기재), 종가가 5이평을 상향 돌파하고 5이평>20이평이며 거래량이 직전 20봉 평균의 1.5배 이상이면 매수, 손절=신호 시점 20이평 가격 또는 종가<20이평, 익절 2R")
def s_ma5_break_vol(F):
    s5, s20 = S(F, 5), S(F, 20)
    L = xup(F.c, s5) & (s5 > s20) & (F.v >= 1.5 * VMA(F))
    return Plan(build(F, L, None, stop_arr=(s20, s20), rr=2.0, tag="c23a"), exit_long=F.c < s20, cooldown=3)


@strat("b_rsi34_28_dipbuy", "RSI 34~28 구간 매수 '짧먹단타'", "오실레이터", "디시 해외주식 갤러리 '짧먹단타는 rsi 34부근부터 매수하는 연습을 해보세요' — C25", 1,
       "RSI 34~28 구간에서 거래량을 동반한 강한 매도세가 나올 때 매수, 직전 음봉의 50% 지점을 넘는 반등이 나오면 청산. "
       "해석: 1분봉 RSI 14(봉 주기 미기재), 강한 매도세=거래량이 직전 20봉 평균의 1.5배 이상인 음봉, 청산=종가가 가장 최근 그런 음봉의 몸통 중간값 위, 손절 -1%(출처에 손절 없음). "
       "30%씩 3회 분할 매수와 30% 부분 매도는 엔진이 지원하지 않아 1회 진입·전량 청산")
def s_rsi34_28(F):
    r = R(F, 14)
    sell = (F.c < F.o) & (F.v >= 1.5 * VMA(F))
    mid = pd.Series(np.where(sell, (F.o + F.c) / 2, np.nan)).ffill().to_numpy()
    return Plan(build(F, sell & (r <= 34) & (r >= 28), None, stop="pct1", rr=0, tag="c25"), exit_long=F.c > shf(mid))


@strat("b_vwap_ma5_20_confluence", "VWAP + 5·20 이평 동시 지지", "VWAP", "디시 해외주식 갤러리 'vwap도 쓰고 보조지표도 여러개 써라' — C27", 1,
       "VWAP과 5·20 이평이 함께 지지되는 구간이 강한 매수 구간, VWAP을 깨고 내려가면 매도. "
       "해석: 1분봉, 세 선의 최대 간격이 종가의 0.15% 이내이고 저가가 그 묶음에 닿은 뒤 세 선 모두 위에서 양봉 마감하면 매수, 손절=신호 시점 VWAP 가격 또는 종가<VWAP, 익절 2R, 15:00 이후 신규 진입 없음")
def s_vwap_ma_confluence(F):
    vw, _ = VW(F)
    s5, s20 = S(F, 5), S(F, 20)
    hi, lo = np.fmax(np.fmax(vw, s5), s20), np.fmin(np.fmin(vw, s5), s20)
    L = ((hi - lo) / F.c <= 0.0015) & (F.l <= hi) & (F.c > hi) & (F.c > F.o) & (bso(F) >= 5)
    return Plan(build(F, L, None, stop_arr=(vw, vw), rr=2.0, tag="c27"), exit_long=F.c < vw, cutoff_tod=329, cooldown=3)


@strat("b_env15_rsi30", "엔벨로프(15) 하단 + RSI 30 + 양봉 (축소 변형)", "오실레이터", "디시 해외주식 갤러리 '엔밸로프와 볼밴' — C28", 1,
       "엔벨로프 하단 근처에서 RSI 30 부근이면서 양봉이 나올 때 매수, 상단 밴드에서 익절. "
       "해석: 출처 설정 (15, 5%)는 일봉용으로 보이고 1분봉에서는 닿지 않아 폭을 ±0.5%로 줄인 변형(축소 비율은 출처 아님), 15이평 기준, 저가<=하단·RSI(14)<=30·양봉, 익절=상단, 손절=신호 봉 저가. 볼린저 조건은 넣지 않음")
def s_env15_rsi30(F):
    s15 = S(F, 15)
    lo, hi = s15 * 0.995, s15 * 1.005
    L = (F.l <= lo) & (R(F, 14) <= 30) & (F.c > F.o)
    return Plan(build(F, L, None, stop="bar", rr=0, target=(hi, hi), tag="c28"), exit_long=F.c >= hi, cooldown=3)


@strat("b_bb15_h1trend", "15분봉 볼린저 + 1시간봉 추세", "오실레이터", "디시 전자화폐 갤러리 '15분봉 볼린저밴드 매매법' — C29", 15,
       "1시간봉 볼린저 중심선(20선) 방향이 상승이면 15분봉 밴드 하단에서 양봉이 나올 때 롱, 하락이면 상단에서 음봉이 나올 때 숏(SOXS). 목표 1차 5선·2차 20선·3차 반대편 밴드. "
       "해석: 볼린저 20/2, 추세=완성된 60분봉 20이평이 직전 60분봉보다 높음(낮음), 하단(상단)=저가(고가)가 밴드에 닿음, 분할 익절은 엔진 미지원이라 2차 목표(15분봉 20선)에서 전량, 손절=신호 봉 저가(고가)")
def s_bb15_h1(F):
    H, kd = HTF(F, 60)
    s = S(H, 20)
    slope = up(s - shf(s), kd)
    m, u, l = BB(F)
    L = (slope > 0) & (F.l <= l) & (F.c > F.o)
    Sx = (slope < 0) & (F.h >= u) & (F.c < F.o)
    return Plan(build(F, L, Sx, stop="bar", rr=0, target=(m, m), tag="c29"), exit_long=F.c >= m, exit_short=F.c <= m)


@strat("b_rsi3_spread_bb_5m", "3-RSI 이격 + 볼린저 역추세", "오실레이터", "디시 엘리엇파동 갤러리 '3-RSI & 볼밴을 활용한 단타매매법' — C31", 5,
       "가격이 볼린저 상단·하단을 찍을 때 세 RSI 간 이격이 커지면 역추세 진입, 이격이 좁혀지면 청산. "
       "해석: 5분봉, RSI 기간 7·14·21(출처에 없음), 볼린저 20/2, 저가<=하단(고가>=상단)이고 세 RSI의 최대-최소>=15면 매수(매도·SOXS), 이격<=5면 청산, "
       "손절 1.5ATR(출처는 '10~15틱 안에서 정리'라고만 함), 분할 진입은 1회로 단순화")
def s_rsi3_spread(F):
    rs = np.vstack([R(F, 7), R(F, 14), R(F, 21)])
    sp = rs.max(axis=0) - rs.min(axis=0)
    _, u, l = BB(F)
    return Plan(build(F, (F.l <= l) & (sp >= 15), (F.h >= u) & (sp >= 15), stop="atr1.5", rr=0, tag="c31"),
                exit_long=sp <= 5, exit_short=sp <= 5)


# ============================================================ F·O: 해외 플랫폼 한국어 자료, 호가창 기법의 봉 근사
@strat("b_bb_rsi_stoch_5m", "5분봉 볼린저 + RSI + 스토캐스틱 역추세", "오실레이터", "Forex Tester 한국어 블로그(매수·매도 서술이 섞여 있다고 요약이 경고) — F01", 5,
       "볼린저(20,2)·RSI(14)·스토캐스틱(5,3,3). 종가가 하단 아래·RSI<30·%K<20이면 매수, 종가가 상단 위·RSI>70·%K>=80이면 매도(SOXS), 중간 밴드에서 청산, 손절=신호 봉 저가(고가) 밖. "
       "해석: 요약의 방향 서술이 충돌해 역추세로 통일, 손절 여유 10핍·익절 20핍은 환산할 수 없어 0.1ATR 여유·중심선 목표로 대체")
def s_bb_rsi_stoch(F):
    m, u, l = BB(F)
    r, (K, _) = R(F, 14), STO(F, 5, 3, 3)
    L = (F.c < l) & (r < 30) & (K < 20)
    Sx = (F.c > u) & (r > 70) & (K >= 80)
    return Plan(build(F, L, Sx, stop="bar", rr=0, target=(m, m), buf_atr=0.1, tag="f01"), exit_long=F.c >= m, exit_short=F.c <= m)


@strat("b_volburst_timestop", "거래량 급증 눌림 매수 + 2분 시간 손절(호가 기법의 봉 근사)", "거래량", "마하세븐 스캘핑 강좌를 옮겨 적은 디시 글(본인 원문 미확인) — O01의 부속 규칙", 1,
       "원 기법은 호가·체결을 보는 스캘핑이라 재현할 수 없고, 부속 규칙만 시험: 매수 후 1~2분 안에 오르지 못하면 손절, 전고점에서 매도. "
       "해석(원 기법과 같지 않음): 진입=1분봉 거래량이 직전 5봉 평균의 3배 이상이고 직전 20봉 고점 대비 -0.3~-1% 눌린 양봉, "
       "시간 손절=진입 2분 뒤 종가가 진입가 이하이면 청산, 익절=전고점(직전 20봉 고가) 도달, 손절=신호 봉 저가")
def s_volburst_timestop(F):
    hh = shf(rmax(F.h, 20))
    dd = F.c / hh - 1
    L = (F.v >= 3 * shf(rmean(F.v, 5))) & (dd <= -0.003) & (dd >= -0.01) & (F.c > F.o) & (bso(F) >= 20)
    return Plan(build(F, L, None, stop="bar", rr=0, target=(hh, hh), tag="o01"), exit_long=time_stop(F, np.flatnonzero(L), 2), cooldown=2)
