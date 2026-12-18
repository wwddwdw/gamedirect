"""1분봉 장중 백테스트 도구 (정규장 전용).

- 지표: EMA, RSI, MACD, 볼린저밴드, 스토캐스틱, ATR, SuperTrend, PSAR, ADX 등
- 엔진: 신호 봉 종가에서 판단 -> 다음 1분봉 시가에 진입, 손절/익절은 1분봉 고저로 판정
  (같은 봉에서 손절과 익절이 모두 닿으면 손절로 처리), 당일 마지막 봉 종가에 강제 청산
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

NY = "America/New_York"
OPEN_MIN = 570  # 09:30
CLOSE_MIN = 960  # 16:00


# ---------------------------------------------------------------- data
def load_csv(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    df["ts"] = pd.to_datetime(df["ts"], utc=True).dt.tz_convert(NY)
    df = df.set_index("ts").sort_index()
    return df[~df.index.duplicated(keep="last")]


def split_sessions(df: pd.DataFrame):
    mins = df.index.hour * 60 + df.index.minute
    rth = df[(mins >= OPEN_MIN) & (mins < CLOSE_MIN)].copy()
    pre = df[(mins >= 240) & (mins < OPEN_MIN)].copy()
    return rth, pre


def regularize(rth: pd.DataFrame) -> pd.DataFrame:
    """날짜별로 09:30부터 마지막 체결 분까지 빈 분을 직전 종가의 보합 봉으로 채운다."""
    out = []
    for _, g in rth.groupby(rth.index.date):
        g = g.dropna(subset=["close"])
        if len(g) < 30:
            continue
        start = g.index[0].normalize() + pd.Timedelta(minutes=OPEN_MIN)
        grid = pd.date_range(start, g.index[-1], freq="1min")
        g2 = g.reindex(grid)
        g2["volume"] = g2["volume"].fillna(0.0)
        g2["close"] = g2["close"].ffill().bfill()
        for col in ("open", "high", "low"):
            g2[col] = g2[col].fillna(g2["close"])
        out.append(g2)
    r = pd.concat(out)
    r.index.name = "ts"
    return r


class Frame:
    """n분봉 프레임. end1[k] = k번째 봉의 마지막 1분이 1분봉 전체 배열에서 차지하는 위치."""

    def __init__(self, df: pd.DataFrame, n: int, end1: np.ndarray, day: np.ndarray, tod: np.ndarray):
        self.df = df
        self.n = n
        self.end1 = end1
        self.day = day
        self.tod = tod  # 봉 시작 시각 (09:30 기준 분)
        self.o = df["open"].to_numpy(float)
        self.h = df["high"].to_numpy(float)
        self.l = df["low"].to_numpy(float)
        self.c = df["close"].to_numpy(float)
        self.v = df["volume"].to_numpy(float)
        self.O, self.H, self.L, self.C, self.V = df["open"], df["high"], df["low"], df["close"], df["volume"]
        self.is_last = np.r_[day[1:] != day[:-1], True]
        self.is_first = np.r_[True, day[1:] != day[:-1]]
        self._cache: dict = {}
        self.ctx: dict = {}

    def __len__(self):
        return len(self.c)

    def ind(self, key, fn):
        if key not in self._cache:
            self._cache[key] = fn()
        return self._cache[key]

    def s(self, arr) -> pd.Series:
        return pd.Series(np.asarray(arr), index=self.df.index)


def make_frames(rth: pd.DataFrame, ns=(1, 2, 3, 5, 15)) -> dict:
    idx = rth.index
    dates = np.array(idx.date)
    _, day = np.unique(dates, return_inverse=True)
    tod = (idx.hour * 60 + idx.minute - OPEN_MIN).to_numpy()
    pos = np.arange(len(rth))
    frames = {}
    base = rth[["open", "high", "low", "close", "volume"]].copy()
    frames[1] = Frame(base, 1, pos.copy(), day.copy(), tod.copy())
    for n in ns:
        if n == 1:
            continue
        key = day.astype(np.int64) * 1000 + tod // n
        g = base.groupby(key, sort=True)
        df = pd.DataFrame(
            {
                "open": g["open"].first(),
                "high": g["high"].max(),
                "low": g["low"].min(),
                "close": g["close"].last(),
                "volume": g["volume"].sum(),
            }
        )
        first_pos = pd.Series(pos).groupby(key, sort=True).first().to_numpy()
        last_pos = pd.Series(pos).groupby(key, sort=True).last().to_numpy()
        df.index = idx[first_pos]
        frames[n] = Frame(df, n, last_pos, day[first_pos], tod[first_pos])
    return frames


def add_context(frames: dict, rth: pd.DataFrame, pre: pd.DataFrame, daily: pd.DataFrame | None = None):
    """일 단위 기준값(전일 고저종, 프리장 고저, 시가, 일봉 ATR)을 각 프레임의 봉에 붙인다."""
    f1 = frames[1]
    days = sorted(set(rth.index.date))
    g = rth.groupby(rth.index.date)
    d_open, d_high, d_low, d_close = g["open"].first(), g["high"].max(), g["low"].min(), g["close"].last()
    d_vol = g["volume"].sum()
    pm = pre.dropna(subset=["close"])
    pg = pm.groupby(pm.index.date)
    pmh, pml = pg["high"].max(), pg["low"].min()
    info = pd.DataFrame(index=days)
    info["dopen"] = d_open
    info["pdc"], info["pdh"], info["pdl"] = d_close.shift(1), d_high.shift(1), d_low.shift(1)
    info["pmh"], info["pml"] = pmh, pml
    info["pdvol"] = d_vol.shift(1)
    if daily is not None and len(daily):
        dd = daily.copy()
        dd.index = pd.to_datetime(dd.index).date
        pc = dd["close"].shift(1)
        tr = pd.concat([dd["high"] - dd["low"], (dd["high"] - pc).abs(), (dd["low"] - pc).abs()], axis=1).max(axis=1)
        atr14 = tr.rolling(14).mean().shift(1)  # 전일까지의 14일 ATR
        info["datr"] = atr14.reindex(info.index)
        # 일봉 자료가 있으면 전일 고가·저가·종가·거래량은 일봉(공식 값)을 우선한다.
        # 분봉이 하루를 다 덮지 못하는 날(자료 첫날, 일부만 받은 날)에도 값이 맞게 된다.
        for col, src in (("pdc", "close"), ("pdh", "high"), ("pdl", "low"), ("pdvol", "volume")):
            info[col] = dd[src].shift(1).reindex(info.index).fillna(info[col])
    else:
        info["datr"] = np.nan
    info["gap"] = info["dopen"] / info["pdc"] - 1
    for F in frames.values():
        for col in info.columns:
            F.ctx[col] = info[col].to_numpy(float)[F.day]
        F.ctx["days"] = days
    return info


# ---------------------------------------------------------------- indicators
def ema(s, n):
    return s.ewm(span=n, adjust=False).mean()


def sma(s, n):
    return s.rolling(n).mean()


def rma(s, n):
    return s.ewm(alpha=1.0 / n, adjust=False).mean()


def wma(s, n):
    w = np.arange(1, n + 1, dtype=float)
    return s.rolling(n).apply(lambda x: float(np.dot(x, w) / w.sum()), raw=True)


def hma(s, n):
    return wma(2 * wma(s, n // 2) - wma(s, n), int(round(np.sqrt(n))))


def true_range(df):
    pc = df["close"].shift(1)
    return pd.concat([df["high"] - df["low"], (df["high"] - pc).abs(), (df["low"] - pc).abs()], axis=1).max(axis=1)


def atr(df, n=14):
    return rma(true_range(df), n)


def rsi(s, n=14):
    d = s.diff()
    up, dn = rma(d.clip(lower=0), n), rma((-d).clip(lower=0), n)
    return 100 - 100 / (1 + up / dn.replace(0, np.nan))


def macd(s, fast=12, slow=26, sig=9):
    m = ema(s, fast) - ema(s, slow)
    sg = ema(m, sig)
    return m, sg, m - sg


def bbands(s, n=20, k=2.0):
    m = sma(s, n)
    sd = s.rolling(n).std(ddof=0)
    return m, m + k * sd, m - k * sd


def stoch(df, k=14, smooth=3, d=3):
    ll, hh = df["low"].rolling(k).min(), df["high"].rolling(k).max()
    raw = 100 * (df["close"] - ll) / (hh - ll).replace(0, np.nan)
    K = sma(raw, smooth)
    return K, sma(K, d)


def stoch_rsi(s, rsi_n=14, st_n=14, k=3, d=3):
    r = rsi(s, rsi_n)
    ll, hh = r.rolling(st_n).min(), r.rolling(st_n).max()
    raw = 100 * (r - ll) / (hh - ll).replace(0, np.nan)
    K = sma(raw, k)
    return K, sma(K, d)


def cci(df, n=20):
    tp = (df["high"] + df["low"] + df["close"]) / 3
    m = sma(tp, n)
    md = tp.rolling(n).apply(lambda x: float(np.mean(np.abs(x - x.mean()))), raw=True)
    return (tp - m) / (0.015 * md.replace(0, np.nan))


def willr(df, n=14):
    hh, ll = df["high"].rolling(n).max(), df["low"].rolling(n).min()
    return -100 * (hh - df["close"]) / (hh - ll).replace(0, np.nan)


def adx(df, n=14):
    up, dn = df["high"].diff(), -df["low"].diff()
    plus = pd.Series(np.where((up > dn) & (up > 0), up, 0.0), index=df.index)
    minus = pd.Series(np.where((dn > up) & (dn > 0), dn, 0.0), index=df.index)
    a = atr(df, n)
    pdi, mdi = 100 * rma(plus, n) / a, 100 * rma(minus, n) / a
    dx = 100 * (pdi - mdi).abs() / (pdi + mdi).replace(0, np.nan)
    return rma(dx, n), pdi, mdi


def keltner(df, n=20, mult=1.5, atr_n=None):
    mid = ema(df["close"], n)
    a = atr(df, atr_n or n)
    return mid, mid + mult * a, mid - mult * a


def donchian(df, n=20):
    return df["high"].rolling(n).max().shift(1), df["low"].rolling(n).min().shift(1)


def supertrend(df, n=10, mult=3.0):
    """returns (line, direction) direction=+1 상승, -1 하락"""
    hl2 = np.array((df["high"] + df["low"]) / 2, dtype=float)
    a = np.array(atr(df, n), dtype=float)
    c = np.array(df["close"], dtype=float)
    ub, lb = hl2 + mult * a, hl2 - mult * a
    N = len(c)
    fub, flb = ub.copy(), lb.copy()
    d = np.ones(N)
    line = np.full(N, np.nan)
    for i in range(1, N):
        if np.isnan(a[i - 1]):
            continue
        fub[i] = ub[i] if (ub[i] < fub[i - 1] or c[i - 1] > fub[i - 1]) else fub[i - 1]
        flb[i] = lb[i] if (lb[i] > flb[i - 1] or c[i - 1] < flb[i - 1]) else flb[i - 1]
        if d[i - 1] == 1:
            d[i] = -1 if c[i] < flb[i] else 1
        else:
            d[i] = 1 if c[i] > fub[i] else -1
        line[i] = flb[i] if d[i] == 1 else fub[i]
    return pd.Series(line, index=df.index), pd.Series(d, index=df.index)


def psar(df, step=0.02, max_step=0.2):
    h, l = df["high"].to_numpy(), df["low"].to_numpy()
    N = len(h)
    sar = np.full(N, np.nan)
    d = np.ones(N)
    if N < 3:
        return pd.Series(sar, index=df.index), pd.Series(d, index=df.index)
    up = True
    af, ep = step, h[0]
    sar[0] = l[0]
    for i in range(1, N):
        s = sar[i - 1] + af * (ep - sar[i - 1])
        if up:
            s = min(s, l[i - 1], l[i - 2] if i > 1 else l[i - 1])
            if l[i] < s:
                up, s, ep, af = False, ep, l[i], step
            else:
                if h[i] > ep:
                    ep, af = h[i], min(af + step, max_step)
        else:
            s = max(s, h[i - 1], h[i - 2] if i > 1 else h[i - 1])
            if h[i] > s:
                up, s, ep, af = True, ep, h[i], step
            else:
                if l[i] < ep:
                    ep, af = l[i], min(af + step, max_step)
        sar[i] = s
        d[i] = 1 if up else -1
    return pd.Series(sar, index=df.index), pd.Series(d, index=df.index)


def heikin_ashi(df):
    c = (df["open"] + df["high"] + df["low"] + df["close"]) / 4
    o = np.empty(len(df))
    cv, ov = c.to_numpy(), df["open"].to_numpy()
    o[0] = (ov[0] + df["close"].to_numpy()[0]) / 2
    for i in range(1, len(df)):
        o[i] = (o[i - 1] + cv[i - 1]) / 2
    o = pd.Series(o, index=df.index)
    return o, pd.concat([df["high"], o, c], axis=1).max(axis=1), pd.concat([df["low"], o, c], axis=1).min(axis=1), c


def ichimoku(df, a=9, b=26, c=52):
    tenkan = (df["high"].rolling(a).max() + df["low"].rolling(a).min()) / 2
    kijun = (df["high"].rolling(b).max() + df["low"].rolling(b).min()) / 2
    span_a = ((tenkan + kijun) / 2).shift(b)
    span_b = ((df["high"].rolling(c).max() + df["low"].rolling(c).min()) / 2).shift(b)
    return tenkan, kijun, span_a, span_b


def ut_bot(df, key=1.0, atr_n=10):
    """UT Bot Alerts (ATR 추적 손절선). returns (stop_line, pos) pos=+1/-1"""
    c = df["close"].to_numpy()
    nl = key * atr(df, atr_n).to_numpy()
    N = len(c)
    ts = np.zeros(N)
    for i in range(1, N):
        if np.isnan(nl[i]):
            ts[i] = c[i]
            continue
        p = ts[i - 1]
        if c[i] > p and c[i - 1] > p:
            ts[i] = max(p, c[i] - nl[i])
        elif c[i] < p and c[i - 1] < p:
            ts[i] = min(p, c[i] + nl[i])
        elif c[i] > p:
            ts[i] = c[i] - nl[i]
        else:
            ts[i] = c[i] + nl[i]
    pos = np.where(c > ts, 1, -1)
    return pd.Series(ts, index=df.index), pd.Series(pos, index=df.index)


def ssl_channel(df, n=10):
    smh, sml = sma(df["high"], n).to_numpy(), sma(df["low"], n).to_numpy()
    c = df["close"].to_numpy()
    hlv = np.zeros(len(c))
    for i in range(1, len(c)):
        hlv[i] = 1 if c[i] > smh[i] else (-1 if c[i] < sml[i] else hlv[i - 1])
    return pd.Series(hlv, index=df.index)


def rolling_linreg_last(s, n):
    x = np.arange(n, dtype=float)
    xm = x.mean()
    den = ((x - xm) ** 2).sum()

    def f(y):
        ym = y.mean()
        b = ((x - xm) * (y - ym)).sum() / den
        return ym + b * (n - 1 - xm)

    return s.rolling(n).apply(f, raw=True)


def squeeze_momentum(df, bb_n=20, bb_k=2.0, kc_n=20, kc_mult=1.5):
    """LazyBear Squeeze Momentum. returns (sqz_on(bool), mom)"""
    c = df["close"]
    _, bu, bl = bbands(c, bb_n, bb_k)
    ma = sma(c, kc_n)
    rng = sma(true_range(df), kc_n)
    ku, kl = ma + kc_mult * rng, ma - kc_mult * rng
    on = (bl > kl) & (bu < ku)
    hh, ll = df["high"].rolling(kc_n).max(), df["low"].rolling(kc_n).min()
    val = c - ((hh + ll) / 2 + sma(c, kc_n)) / 2
    return on, rolling_linreg_last(val, kc_n)


def chandelier(df, n=22, mult=3.0):
    a = atr(df, n)
    long_stop = np.array(df["high"].rolling(n).max() - mult * a, dtype=float)
    short_stop = np.array(df["low"].rolling(n).min() + mult * a, dtype=float)
    c = df["close"].to_numpy()
    N = len(c)
    d = np.ones(N)
    for i in range(1, N):
        if np.isnan(long_stop[i]) or np.isnan(long_stop[i - 1]):
            continue
        if c[i - 1] > long_stop[i - 1]:
            long_stop[i] = max(long_stop[i], long_stop[i - 1])
        if c[i - 1] < short_stop[i - 1]:
            short_stop[i] = min(short_stop[i], short_stop[i - 1])
        d[i] = 1 if c[i] > short_stop[i - 1] else (-1 if c[i] < long_stop[i - 1] else d[i - 1])
    return pd.Series(long_stop, index=df.index), pd.Series(short_stop, index=df.index), pd.Series(d, index=df.index)


def wavetrend(df, n1=10, n2=21):
    ap = (df["high"] + df["low"] + df["close"]) / 3
    esa = ema(ap, n1)
    dd = ema((ap - esa).abs(), n1)
    ci = (ap - esa) / (0.015 * dd.replace(0, np.nan))
    wt1 = ema(ci, n2)
    return wt1, sma(wt1, 4)


def qqe(s, rsi_n=14, sf=5, factor=4.236):
    """QQE: 평활 RSI와 추적선. returns (rsi_ma, trail_line)"""
    r = ema(rsi(s, rsi_n), sf)
    wild = rsi_n * 2 - 1
    dar = ema(ema(r.diff().abs(), wild), wild) * factor
    rv, dv = r.to_numpy(), dar.to_numpy()
    N = len(rv)
    tl = np.full(N, np.nan)
    lb, sb = np.zeros(N), np.zeros(N)
    trend = np.ones(N)
    for i in range(1, N):
        if np.isnan(rv[i]) or np.isnan(dv[i]):
            continue
        nl, ns = rv[i] - dv[i], rv[i] + dv[i]
        lb[i] = max(lb[i - 1], nl) if (rv[i - 1] > lb[i - 1] and rv[i] > lb[i - 1]) else nl
        sb[i] = min(sb[i - 1], ns) if (rv[i - 1] < sb[i - 1] and rv[i] < sb[i - 1]) else ns
        if rv[i] > sb[i - 1]:
            trend[i] = 1
        elif rv[i] < lb[i - 1]:
            trend[i] = -1
        else:
            trend[i] = trend[i - 1]
        tl[i] = lb[i] if trend[i] == 1 else sb[i]
    return r, pd.Series(tl, index=s.index)


def range_filter(s, per=100, mult=3.0):
    """Range Filter (DonovanWall 방식의 단순화). returns (filt, dir)"""
    wper = per * 2 - 1
    avrng = ema(s.diff().abs(), per)
    smrng = (ema(avrng, wper) * mult).to_numpy()
    x = s.to_numpy()
    N = len(x)
    f = x.copy()
    for i in range(1, N):
        r = smrng[i]
        if np.isnan(r):
            f[i] = x[i]
            continue
        if x[i] > f[i - 1]:
            f[i] = max(f[i - 1], x[i] - r)
        else:
            f[i] = min(f[i - 1], x[i] + r)
    d = np.zeros(N)
    for i in range(1, N):
        d[i] = 1 if f[i] > f[i - 1] else (-1 if f[i] < f[i - 1] else d[i - 1])
    return pd.Series(f, index=s.index), pd.Series(d, index=s.index)


def session_vwap(F: Frame):
    """세션(일) 단위 VWAP과 거래량 가중 표준편차."""
    tp = (F.h + F.l + F.c) / 3
    df = pd.DataFrame({"pv": tp * F.v, "v": F.v, "pv2": tp * tp * F.v, "day": F.day})
    cs = df.groupby("day")[["pv", "v", "pv2"]].cumsum()
    cv = cs["v"].to_numpy()
    with np.errstate(divide="ignore", invalid="ignore"):
        vw = np.where(cv > 0, cs["pv"].to_numpy() / cv, tp)
        var = np.where(cv > 0, cs["pv2"].to_numpy() / cv - vw * vw, 0.0)
    sd = np.sqrt(np.clip(var, 0, None))
    return F.s(vw), F.s(sd)


def crossup(a, b):
    a, b = pd.Series(a), (b if isinstance(b, pd.Series) else b)
    return (a > b) & (a.shift(1) <= (b.shift(1) if isinstance(b, pd.Series) else b))


def crossdn(a, b):
    a = pd.Series(a)
    return (a < b) & (a.shift(1) >= (b.shift(1) if isinstance(b, pd.Series) else b))


def day_cum(F: Frame, arr, how="max"):
    """당일 누적 최고/최저 (현재 봉 포함)."""
    s = pd.Series(np.asarray(arr, float))
    g = s.groupby(F.day)
    return (g.cummax() if how == "max" else g.cummin()).to_numpy()


def bars_since_open(F: Frame):
    return (F.tod // F.n).astype(int)


# ---------------------------------------------------------------- engine
@dataclass
class Sig:
    i: int  # 신호 봉 (해당 프레임의 봉 번호)
    side: int  # +1 매수, -1 매도(=SOXS 매수에 해당)
    stop: float = np.nan  # 손절 가격
    stop_pct: float = np.nan  # 또는 진입가 대비 손절 폭(%)
    target: float = np.nan  # 익절 가격
    rr: float = np.nan  # 또는 위험 대비 보상 배수
    target_pct: float = np.nan  # 또는 진입가 대비 익절 폭(%)
    max_hold: int = 0  # 최대 보유 분 (0 = 제한 없음)
    tag: str = ""


@dataclass
class Plan:
    sigs: list = field(default_factory=list)
    exit_long: np.ndarray | None = None  # 프레임 봉 기준 bool, 봉 종가에서 판단 -> 다음 1분 시가 청산
    exit_short: np.ndarray | None = None
    trail_long: np.ndarray | None = None  # 프레임 봉 기준 추적 손절선
    trail_short: np.ndarray | None = None
    reverse: bool = False  # 반대 신호가 나오면 청산 후 반대 진입
    start_tod: int = 0  # 신호 허용 시작 (09:30 기준 분)
    cutoff_tod: int = 375  # 신호 허용 종료
    flat_tod: int = 10_000  # 이 시각 이후 강제 청산
    cooldown: int = 0  # 청산 후 재진입 금지 분


def _to_1m(F: Frame, n1: int, arr, kind: str):
    """프레임 봉 기준 배열을 1분봉 기준으로 옮긴다 (봉이 끝나는 1분에만 값이 생긴다)."""
    if arr is None:
        return None
    a = np.asarray(arr)
    if kind == "bool":
        out = np.zeros(n1, bool)
        out[F.end1] = a.astype(bool)
        return out
    out = np.full(n1, np.nan)
    out[F.end1] = a.astype(float)
    return pd.Series(out).ffill().to_numpy()  # 추적선은 다음 봉이 끝날 때까지 유지


def simulate(M: Frame, F: Frame, plan: Plan, min_risk_pct: float = 0.001):
    """M = 1분봉 프레임, F = 신호를 만든 프레임. returns (trades DataFrame, n_skipped)"""
    o, h, l, c, day, tod = M.o, M.h, M.l, M.c, M.day, M.tod
    n = len(c)
    sig_at: dict[int, Sig] = {}
    for s in plan.sigs:
        j = int(F.end1[s.i])
        st = int(F.tod[s.i]) + F.n - 1  # 신호가 확정되는 분
        if st < plan.start_tod or st > plan.cutoff_tod:
            continue
        if j in sig_at:
            if sig_at[j].side != s.side:
                sig_at[j] = None  # 같은 봉에 양방향 신호 -> 무시
            continue
        sig_at[j] = s
    ex_l, ex_s = _to_1m(F, n, plan.exit_long, "bool"), _to_1m(F, n, plan.exit_short, "bool")
    tr_l, tr_s = _to_1m(F, n, plan.trail_long, "f"), _to_1m(F, n, plan.trail_short, "f")
    trades, skipped = [], 0
    pos = None
    last_exit = -10_000

    def close(j, px, why):
        nonlocal pos, last_exit
        e = pos["entry"]
        trades.append(
            dict(
                ei=pos["ei"], xi=j, side=pos["side"], entry=e, exit=px, why=why, tag=pos["tag"],
                risk=pos["risk"], ret=pos["side"] * (px / e - 1.0),
            )
        )
        pos, last_exit = None, j

    for j in range(1, n):
        newday = day[j] != day[j - 1]
        if pos is not None and pos["pending"]:
            close(j, o[j], "signal")
        s = sig_at.get(j - 1)
        if s is not None and not newday:
            if pos is not None and plan.reverse and s.side != pos["side"]:
                close(j, o[j], "reverse")
            if pos is None and (j - last_exit) >= plan.cooldown and tod[j] < plan.flat_tod:
                e = o[j]
                stop = s.stop
                if np.isnan(stop) and not np.isnan(s.stop_pct):
                    stop = e * (1 - s.side * s.stop_pct)
                ok = True
                if not np.isnan(stop):
                    if s.side * (e - stop) <= 0:
                        ok = False  # 진입 시점에 이미 손절선 반대편
                    elif s.side * (e - stop) < e * min_risk_pct:
                        stop = e * (1 - s.side * min_risk_pct)
                if ok:
                    risk = abs(e - stop) if not np.isnan(stop) else np.nan
                    target = s.target
                    if np.isnan(target) and not np.isnan(s.rr) and not np.isnan(risk):
                        target = e + s.side * s.rr * risk
                    if np.isnan(target) and not np.isnan(s.target_pct):
                        target = e * (1 + s.side * s.target_pct)
                    if not np.isnan(target) and s.side * (target - e) <= 0:
                        ok = False  # 목표가가 이미 지나감
                if ok:
                    pos = dict(ei=j, side=s.side, entry=e, stop=stop, target=target, risk=risk,
                               max_hold=s.max_hold, tag=s.tag, pending=False)
                else:
                    skipped += 1
        if pos is None:
            continue
        side, entry_bar = pos["side"], pos["ei"] == j
        tr = tr_l if side == 1 else tr_s
        if tr is not None and not np.isnan(tr[j - 1]):
            lv = tr[j - 1]
            if side == 1 and lv < o[j] and (np.isnan(pos["stop"]) or lv > pos["stop"]):
                pos["stop"] = lv
            elif side == -1 and lv > o[j] and (np.isnan(pos["stop"]) or lv < pos["stop"]):
                pos["stop"] = lv
            elif not entry_bar and ((side == 1 and lv >= o[j]) or (side == -1 and lv <= o[j])):
                close(j, o[j], "trail")
                continue
        st, tg = pos["stop"], pos["target"]
        px = why = None
        if side == 1:
            if not np.isnan(st) and not entry_bar and o[j] <= st:
                px, why = o[j], "stop"
            elif not np.isnan(st) and l[j] <= st:
                px, why = st, "stop"
            elif not np.isnan(tg) and not entry_bar and o[j] >= tg:
                px, why = o[j], "target"
            elif not np.isnan(tg) and h[j] >= tg:
                px, why = tg, "target"
        else:
            if not np.isnan(st) and not entry_bar and o[j] >= st:
                px, why = o[j], "stop"
            elif not np.isnan(st) and h[j] >= st:
                px, why = st, "stop"
            elif not np.isnan(tg) and not entry_bar and o[j] <= tg:
                px, why = o[j], "target"
            elif not np.isnan(tg) and l[j] <= tg:
                px, why = tg, "target"
        if px is None:
            held = j - pos["ei"] + 1
            if pos["max_hold"] and held >= pos["max_hold"]:
                px, why = c[j], "time"
            elif M.is_last[j] or tod[j] >= plan.flat_tod:
                px, why = c[j], "eod"
            else:
                ex = ex_l if side == 1 else ex_s
                if ex is not None and ex[j]:
                    pos["pending"] = True
        if px is not None:
            close(j, px, why)
    T = pd.DataFrame(trades)
    if len(T):
        T["day"] = day[T["ei"].to_numpy()]
        T["tod"] = tod[T["ei"].to_numpy()]
        T["held"] = T["xi"] - T["ei"] + 1
        T["R"] = T["ret"] * T["entry"] / T["risk"]
    return T, skipped


def forward_stats(M: Frame, T: pd.DataFrame, atr1: np.ndarray, horizons=(5, 15, 30), k_atr=3.0, max_bars=60):
    """각 진입에 대해 방법의 청산 규칙과 무관한 '방향 적중' 지표를 붙인다.

    fwdN: 진입 시가 대비 N분 뒤 종가 수익률(신호 방향 기준)
    hit: +k*ATR(1분,14)에 먼저 닿으면 1, -k*ATR에 먼저 닿으면 0, 60분 안에 어느 쪽도 안 닿으면 그때 수익률 부호
    """
    if not len(T):
        return T
    o, h, l, c, day = M.o, M.h, M.l, M.c, M.day
    n = len(c)
    res = {f"fwd{k}": [] for k in horizons}
    hit = []
    for ei, side in zip(T["ei"].to_numpy(), T["side"].to_numpy()):
        e = o[ei]
        for k in horizons:
            j = min(ei + k - 1, n - 1)
            while day[j] != day[ei]:
                j -= 1
            res[f"fwd{k}"].append(side * (c[j] / e - 1))
        b = k_atr * atr1[ei - 1] if ei > 0 and not np.isnan(atr1[ei - 1]) else e * 0.003
        b = max(b, e * 0.0015)
        out = np.nan
        for j in range(ei, min(ei + max_bars, n)):
            if day[j] != day[ei]:
                break
            up, dn = h[j] >= e + b, l[j] <= e - b
            if up and dn:
                out = 0.5
                break
            if up:
                out = 1.0 if side == 1 else 0.0
                break
            if dn:
                out = 0.0 if side == 1 else 1.0
                break
            last = j
        if np.isnan(out):
            r = side * (c[last] / e - 1)
            out = 1.0 if r > 0 else (0.0 if r < 0 else 0.5)
        hit.append(out)
    T = T.copy()
    for k, v in res.items():
        T[k] = v
    T["hit"] = hit
    return T


def summarize(T: pd.DataFrame, cost: float = 0.0) -> dict:
    """cost = 왕복 비용(수익률 단위)."""
    if T is None or not len(T):
        return dict(n=0)
    r = T["ret"].to_numpy() - cost
    wins, losses = r[r > 0], r[r <= 0]
    eq = np.cumsum(r)
    dd = float((np.maximum.accumulate(np.r_[0, eq]) - np.r_[0, eq]).max())
    out = dict(
        n=len(r), n_long=int((T["side"] == 1).sum()), n_short=int((T["side"] == -1).sum()),
        win=float((r > 0).mean()), total=float(r.sum()), avg=float(r.mean()),
        pf=float(wins.sum() / -losses.sum()) if losses.sum() < 0 else np.inf,
        avg_win=float(wins.mean()) if len(wins) else 0.0, avg_loss=float(losses.mean()) if len(losses) else 0.0,
        mdd=dd, held=float(T["held"].mean()),
    )
    for k in ("hit", "fwd5", "fwd15", "fwd30"):
        if k in T:
            out[k] = float(T[k].mean())
    if "fwd5" in T:
        out["dir5"] = float((T["fwd5"] > 0).mean())
        out["dir15"] = float((T["fwd15"] > 0).mean())
    return out
