"""검증일 차트와 기법 비교 그림을 만든다.

사용법:
    python3 -I make_charts.py <결과 폴더> <그림 저장 폴더> <글꼴 폴더> [기법 id,기법 id,...|-] [자료 설명 한 줄] [--target-only]

네 번째 인자를 주면 그 기법들의 진입·청산을 차트에 표시한다. 없거나 "-"이면 검증일 개장 후 90분 순수익 상위 4개.
다섯 번째 인자는 그림 아래에 붙일 자료 설명(출처·한계)이다. --target-only 는 다른 날과의 비교 그림을 만들지 않는다.
"""
from __future__ import annotations

import glob
import json
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib import font_manager
from matplotlib.lines import Line2D

BLUE, ORANGE = "#257de0", "#f47230"       # 범주 색 1, 2 (validate_palette.js 통과)
INK, INK2, GRID, MUTED = "#191919", "#666666", "#e6e6e6", "#b0b0b0"
MIN_N = 3


def setup_fonts(font_dir):
    for p in glob.glob(os.path.join(font_dir, "*.ttf")):
        font_manager.fontManager.addfont(p)
    plt.rcParams.update({
        "font.family": "NanumGothic", "axes.unicode_minus": False, "font.size": 10,
        "axes.edgecolor": GRID, "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
        "text.color": INK, "axes.spines.top": False, "axes.spines.right": False,
        "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8, "axes.axisbelow": True,
        "figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white",
    })


CAPTION = ""


def footnote(fig, ax):
    """그림 아래에 자료 설명을 붙인다 (그림만 따로 돌아다녀도 한계가 함께 가도록)."""
    if CAPTION:
        ax.annotate(CAPTION, xy=(0, 0), xycoords="axes fraction", xytext=(0, -42), textcoords="offset points",
                    ha="left", va="top", fontsize=8.5, color=INK2)


def tod_label(m):
    t = pd.Timestamp("2000-01-01 09:30") + pd.Timedelta(minutes=int(m))
    return f"{t:%H:%M}"


def time_axis(ax, lo, hi, step=30):
    ticks = np.arange(lo - lo % step if lo % step == 0 else lo + (step - lo % step), hi + 1, step)
    ax.set_xticks(ticks)
    ax.set_xticklabels([tod_label(t) for t in ticks])
    ax.set_xlim(lo - 1, hi + 1)


def load_day(out_dir, meta):
    g = pd.read_csv(os.path.join(out_dir, f"{meta['symbol']}_{meta['target']}_1m.csv"))
    ts = pd.to_datetime(g["ts"], utc=True).dt.tz_convert("America/New_York")
    g["tod"] = (ts.dt.hour * 60 + ts.dt.minute - 570).to_numpy()
    tp = (g["high"] + g["low"] + g["close"]) / 3
    g["vwap"] = (tp * g["volume"]).cumsum() / g["volume"].cumsum().replace(0, np.nan)
    return g


def chart_day(g, meta, path):
    fig, (ax, av) = plt.subplots(2, 1, figsize=(11, 6.6), sharex=True, gridspec_kw={"height_ratios": [3.4, 1], "hspace": 0.08})
    ax.plot(g["tod"], g["close"], color=BLUE, lw=1.8, solid_joinstyle="round", label="1분봉 종가")
    ax.plot(g["tod"], g["vwap"], color=ORANGE, lw=1.8, solid_joinstyle="round", label="VWAP (거래량 가중 평균가)")
    or5 = g[g["tod"] < 5]
    for val, nm, up in ((or5["high"].max(), "첫 5분 고가", True), (or5["low"].min(), "첫 5분 저가", False)):
        ax.axhline(val, color=INK2, lw=1.2, ls=(0, (6, 4)))
        ax.annotate(f"{nm} {val:.2f}", xy=(g["tod"].max(), val), xytext=(-4, 4 if up else -4), textcoords="offset points",
                    ha="right", va="bottom" if up else "top", color=INK2, fontsize=9)
    if meta.get("prev_close"):
        pc = meta["prev_close"]
        lo, hi = g["low"].min(), g["high"].max()
        if lo - (hi - lo) * 0.5 <= pc <= hi + (hi - lo) * 0.5:
            ax.axhline(pc, color=INK2, lw=1.2, ls=(0, (6, 4)))
            ax.annotate(f"전일 종가 {pc:.2f}", xy=(g["tod"].max(), pc), xytext=(-4, 4), textcoords="offset points", ha="right", va="bottom", color=INK2, fontsize=9)
    ax.axvline(90, color=MUTED, lw=0.8)
    ax.annotate("개장 후 90분", xy=(90, ax.get_ylim()[1]), xytext=(4, -4), textcoords="offset points", ha="left", va="top", color=INK2, fontsize=9)
    ax.set_ylabel("가격 (달러)")
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=2, frameon=False, borderaxespad=0.2)
    chg = meta["close"] / meta["open"] - 1
    ax.set_title(f"{meta['symbol']} {meta['target']} 정규장 1분봉: 시가 {meta['open']:.2f} → 마지막 봉 {meta['close']:.2f} ({chg * 100:+.1f}%)",
                 loc="left", fontsize=13, fontweight="bold", pad=30)
    av.bar(g["tod"], g["volume"] / 1e6, width=0.8, color=MUTED)
    av.set_ylabel("거래량 (백만 주)")
    av.set_xlabel("뉴욕 시각")
    time_axis(av, 0, int(g["tod"].max()))
    footnote(fig, av)
    fig.savefig(path, dpi=200, bbox_inches="tight")
    plt.close(fig)


def chart_signals(g, meta, TD, R, ids, path, hi=120):
    ids = [i for i in ids if i in set(R["id"])]
    if not ids:
        return False
    n = len(ids)
    fig, axes = plt.subplots(n, 1, figsize=(11, 2.9 * n + 0.6), sharex=True, gridspec_kw={"hspace": 0.32})
    axes = np.atleast_1d(axes)
    gg = g[g["tod"] <= hi]
    for ax, sid in zip(axes, ids):
        r = R[R["id"] == sid].iloc[0]
        ax.plot(gg["tod"], gg["close"], color=MUTED, lw=1.5, solid_joinstyle="round", zorder=1)
        t = TD[(TD["id"] == sid) & (TD["tod"] <= hi)]
        for _, x in t.iterrows():
            c = BLUE if x["side"] == 1 else ORANGE
            x1 = min(x["tod"] + x["held"], hi)
            # 청산이 그림 범위를 넘으면 범위 끝의 가격까지만 선을 긋는다
            y1 = x["exit"] if x["tod"] + x["held"] <= hi else float(gg["close"].iloc[-1])
            ax.plot([x["tod"], x1], [x["entry"], y1], color=c, lw=2, solid_capstyle="round", zorder=2)
            ax.scatter([x["tod"]], [x["entry"]], marker="^" if x["side"] == 1 else "v", s=70, color=c, edgecolor="white", linewidth=1.5, zorder=4)
            if x["tod"] + x["held"] <= hi:
                ax.scatter([x1], [x["exit"]], marker="o", s=34, facecolor="white", edgecolor=INK, linewidth=1.3, zorder=3)
        k = len(t)
        net = (t["ret"] - meta["slip_roundtrip"] - 2 * 0.0007).sum() if k else 0.0
        ax.set_title(f"{r['name']} — 이 구간에 진입한 거래 {k}건, 순수익 {net * 100:+.2f}% (수수료 0.07%)", loc="left", fontsize=11, fontweight="bold")
        ax.set_ylabel("가격 (달러)")
    handles = [
        Line2D([], [], color=MUTED, lw=1.5, label="1분봉 종가"),
        Line2D([], [], color=BLUE, lw=2, marker="^", markersize=8, markeredgecolor="white", label="매수 진입 → 청산"),
        Line2D([], [], color=ORANGE, lw=2, marker="v", markersize=8, markeredgecolor="white", label="매도(SOXS 매수) 진입 → 청산"),
        Line2D([], [], color="none", marker="o", markersize=6, markerfacecolor="white", markeredgecolor=INK, label="청산"),
    ]
    axes[0].legend(handles=handles, loc="lower left", bbox_to_anchor=(0, 1.16), ncol=4, frameon=False, borderaxespad=0)
    axes[0].annotate(f"{meta['symbol']} {meta['target']} 개장 후 {hi}분: 기법별 진입과 청산", xy=(0, 1.42), xycoords="axes fraction",
                     ha="left", va="bottom", fontsize=13, fontweight="bold")
    axes[-1].set_xlabel("뉴욕 시각")
    time_axis(axes[-1], 0, hi, 15)
    footnote(fig, axes[-1])
    fig.savefig(path, dpi=200, bbox_inches="tight")
    plt.close(fig)
    return True


def chart_rank(R, meta, path, win="open90", top=15, bottom=10):
    n = R[f"t_{win}_c0_n"].fillna(0)
    sub = R[n >= MIN_N].sort_values(f"t_{win}_c7_total", ascending=False)
    if not len(sub):
        return False
    if len(sub) > top + bottom:
        a, b = sub.head(top), sub.tail(bottom)
        gap = True
    else:
        a, b, gap = sub, sub.iloc[0:0], False
    rows = list(a.iterrows()) + ([(None, None)] if gap else []) + list(b.iterrows())
    fig, ax = plt.subplots(figsize=(10, 0.36 * len(rows) + 1.6))
    ys, labels = [], []
    vals = sub[f"t_{win}_c7_total"] * 100
    span = max(abs(vals.max()), abs(vals.min()), 0.5)
    for i, (_, r) in enumerate(rows):
        y = len(rows) - 1 - i
        ys.append(y)
        if r is None:
            labels.append(f"… 중간 {len(sub) - top - bottom}개 생략 …")
            continue
        v = r[f"t_{win}_c7_total"] * 100
        ax.barh(y, v, height=0.56, color=BLUE)
        ax.annotate(f"{v:+.2f}%", xy=(v, y), xytext=(6 if v >= 0 else -6, 0), textcoords="offset points",
                    ha="left" if v >= 0 else "right", va="center", fontsize=9, color=INK)
        labels.append(f"{r['name']} ({int(r[f't_{win}_c0_n'])}건)")
    ax.set_yticks(ys)
    ax.set_yticklabels(labels, fontsize=9, color=INK)
    ax.axvline(0, color=INK2, lw=0.8)
    ax.set_xlim(-span * 1.25, span * 1.25)
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("검증일 순수익 합계 (%, 슬리피지 왕복 2센트 + 수수료 편도 0.07%)")
    wname = "개장 후 90분에 진입한 거래" if win == "open90" else "정규장 전체"
    ax.set_title(f"{meta['symbol']} {meta['target']} {wname}: 기법별 순수익 (거래 {MIN_N}건 이상, 괄호는 거래 수)", loc="left", fontsize=12, fontweight="bold", pad=10)
    footnote(fig, ax)
    fig.savefig(path, dpi=200, bbox_inches="tight")
    plt.close(fig)
    return True


def chart_consistency(R, meta, path, win="open90", min_other=10):
    tn, on = R[f"t_{win}_c0_n"].fillna(0), R[f"o_{win}_c0_n"].fillna(0)
    sub = R[(tn >= 1) & (on >= min_other)].copy()
    if len(sub) < 3:
        return False
    sub["x"] = sub[f"o_{win}_c7_avg"] * 100
    sub["y"] = sub[f"t_{win}_c7_avg"] * 100
    fig, ax = plt.subplots(figsize=(9, 6.4))
    ax.axhline(0, color=INK2, lw=0.8)
    ax.axvline(0, color=INK2, lw=0.8)
    ax.scatter(sub["x"], sub["y"], s=46, color=BLUE, edgecolor="white", linewidth=1.5, zorder=3)
    both = sub[(sub["x"] > 0) & (sub["y"] > 0)].copy()
    both["score"] = both["x"].rank() + both["y"].rank()
    key = []
    for k, (_, r) in enumerate(both.sort_values("score", ascending=False).head(8).iterrows(), 1):
        ax.annotate(str(k), xy=(r["x"], r["y"]), xytext=(6, 4), textcoords="offset points", fontsize=10, fontweight="bold", color=INK)
        key.append(f"{k}. {r['name']}  (다른 날 {r['x']:+.2f}%, 검증일 {r['y']:+.2f}%)")
    if key:
        ax.text(1.03, 1.0, "양쪽 모두 수익인 기법 (합산 순위 상위)\n\n" + "\n".join(key), transform=ax.transAxes, ha="left", va="top", fontsize=9, color=INK, linespacing=1.6)
    ax.set_xlabel(f"다른 {meta['n_days'] - 1}거래일의 거래당 순수익 (%, 수수료 0.07%)")
    ax.set_ylabel("검증일의 거래당 순수익 (%)")
    wname = "개장 후 90분" if win == "open90" else "정규장 전체"
    ax.set_title(f"검증일에 통한 기법이 다른 날에도 통했는가 ({wname}, 점 하나가 기법 하나)\n오른쪽 위 = 양쪽 모두 수익 {len(both)}개 / {len(sub)}개",
                 loc="left", fontsize=12, fontweight="bold", pad=10)
    fig.savefig(path, dpi=200, bbox_inches="tight")
    plt.close(fig)
    return True


def main():
    global CAPTION
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    target_only = "--target-only" in sys.argv
    out_dir, fig_dir, font_dir = args[0], args[1], args[2]
    CAPTION = args[4] if len(args) > 4 else ""
    os.makedirs(fig_dir, exist_ok=True)
    setup_fonts(font_dir)
    meta = json.load(open(os.path.join(out_dir, "meta.json"), encoding="utf-8"))
    R = pd.read_csv(os.path.join(out_dir, "results.csv"))
    if "error" in R:
        R = R[R["error"].isna()]
    tdp = os.path.join(out_dir, "trades_target_day.csv")
    TD = pd.read_csv(tdp) if os.path.exists(tdp) else pd.DataFrame(columns=["id", "tod", "held", "side", "entry", "exit", "ret"])
    g = load_day(out_dir, meta)
    if len(args) > 3 and args[3] != "-":
        ids = args[3].split(",")
    else:
        n = R["t_open90_c0_n"].fillna(0)
        ids = R[(n >= MIN_N) & ~R["id"].str.startswith("base_")].sort_values("t_open90_c7_total", ascending=False)["id"].head(4).tolist()
    made = []
    chart_day(g, meta, os.path.join(fig_dir, "chart_day.png")); made.append("chart_day.png")
    if chart_signals(g, meta, TD, R, ids, os.path.join(fig_dir, "chart_signals.png")):
        made.append("chart_signals.png")
    for win in ("open90", "full"):
        if chart_rank(R, meta, os.path.join(fig_dir, f"chart_rank_{win}.png"), win):
            made.append(f"chart_rank_{win}.png")
        if not target_only and meta["n_days"] > 1 and chart_consistency(R, meta, os.path.join(fig_dir, f"chart_consistency_{win}.png"), win):
            made.append(f"chart_consistency_{win}.png")
    print("made:", ", ".join(made))


if __name__ == "__main__":
    main()
