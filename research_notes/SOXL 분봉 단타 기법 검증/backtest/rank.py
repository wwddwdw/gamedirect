"""검증 결과(results.csv)로 기법 순위표를 만든다.

사용법:
    python3 -I rank.py <결과 폴더> <저장할 .md 경로> [자료 설명 .md]

순위 기준 세 가지를 따로 낸다.
  1. 순수익 순위: 기법 규칙대로 거래했을 때 검증일 하루의 순수익 (슬리피지 왕복 2센트 + 수수료 편도 0.07%)
  2. 정확도 순위: 방향 적중률이 무작위 진입보다 얼마나 높았나 (신호 5건 이상인 기법만)
  3. 종합 순위: 위 두 순위의 평균 (신호 5건 이상인 기법만)
"""
from __future__ import annotations

import json
import math
import os
import sys

import numpy as np
import pandas as pd

MIN_ACC = 5  # 정확도·종합 순위에 넣는 최소 신호 수


def pct(x, d=2, sign=True):
    if x is None or (isinstance(x, float) and (math.isnan(x) or math.isinf(x))):
        return "–"
    return f"{x * 100:+.{d}f}%" if sign else f"{x * 100:.{d}f}%"


def md_table(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + "|".join(["---"] * len(header)) + "|"]
    for r in rows:
        out.append("| " + " | ".join(str(c).replace("|", "/") for c in r) + " |")
    return "\n".join(out)


def origin(sid):
    if sid.startswith("a_"):
        return "영어권 유튜브·지표"
    if sid.startswith("b_"):
        return "한국"
    if sid.startswith("c_"):
        return "해외 커뮤니티"
    if sid.startswith("base_"):
        return "비교 기준"
    return "공통(1차 구현)"


def prep(R, win):
    D = pd.DataFrame({
        "id": R["id"], "name": R["name"], "family": R["family"], "tf": R["tf"].astype(int), "origin": R["id"].map(origin),
        "n": R[f"t_{win}_c0_n"].fillna(0).astype(int),
        "nl": R.get(f"t_{win}_n_long", pd.Series(0, index=R.index)).fillna(0).astype(int),
        "ns": R.get(f"t_{win}_n_short", pd.Series(0, index=R.index)).fillna(0).astype(int),
        "win": R[f"t_{win}_c0_win"], "hit": R[f"t_{win}_hit"], "base": R[f"t_{win}_basehit"], "p": R[f"t_{win}_p"],
        "gross": R[f"t_{win}_gross"], "net": R[f"t_{win}_c7_total"], "net25": R[f"t_{win}_c25_total"], "net0": R[f"t_{win}_c0_total"],
    })
    D["excess"] = D["hit"] - D["base"]
    return D


def main():
    out_dir, md_path = sys.argv[1], sys.argv[2]
    note_path = sys.argv[3] if len(sys.argv) > 3 else None
    R = pd.read_csv(os.path.join(out_dir, "results.csv"))
    meta = json.load(open(os.path.join(out_dir, "meta.json"), encoding="utf-8"))
    if "error" in R:
        R = R[R["error"].isna()]
    L = []
    A = L.append
    A(f"# {meta['symbol']} {meta['target']} 기법 순위표\n")
    A(f"검증한 기법 {len(R)}개. 순수익은 슬리피지(왕복 2센트)와 수수료(편도 0.07% 가정)를 뺀 값이다. "
      "'방향 적중률'은 모든 기법에 같은 자(진입가에서 1분봉 ATR의 3배 거리에 먼저 닿는 쪽, 60분 제한)를 댄 값이고, "
      "'무작위 기준'은 같은 날 같은 방향으로 아무 때나 진입했을 때의 적중률이다.\n")
    if note_path and os.path.exists(note_path):
        A(open(note_path, encoding="utf-8").read().strip() + "\n")
    ranks = {}
    for win, title in (("full", "정규장 전체"), ("open90", "개장 후 90분에 진입한 거래")):
        D = prep(R, win)
        act = D[D["n"] > 0].copy()
        # 1. 순수익 순위
        a = act.sort_values("net", ascending=False).reset_index(drop=True)
        a["rank_net"] = np.arange(1, len(a) + 1)
        A(f"## {title}: 순수익 순위 (거래가 나온 {len(a)}개 기법)\n")
        rows = [[r.rank_net, f"{r['name']} (`{r['id']}`)", r["family"], r["origin"], f"{r['tf']}분", f"{r['n']} ({r['nl']}/{r['ns']})",
                 pct(r["win"], 0, False), pct(r["hit"], 0, False), pct(r["base"], 0, False), pct(r["excess"], 0),
                 pct(r["gross"]), pct(r["net"]), pct(r["net25"])] for _, r in a.iterrows()]
        A(md_table(["순위", "기법", "계열", "수집처", "봉", "거래 (매수/매도)", "승률", "방향 적중률", "무작위 기준", "초과",
                    "비용 전", "순수익 (0.07%)", "순수익 (0.25%)"], rows) + "\n")
        # 2. 정확도 순위
        b = act[act["n"] >= MIN_ACC].copy()
        b = b.sort_values(["excess", "net"], ascending=False).reset_index(drop=True)
        b["rank_acc"] = np.arange(1, len(b) + 1)
        A(f"## {title}: 정확도 순위 (신호 {MIN_ACC}건 이상인 {len(b)}개 기법, 방향 적중률 초과 순)\n")
        rows = [[r.rank_acc, f"{r['name']} (`{r['id']}`)", r["family"], r["origin"], f"{r['n']} ({r['nl']}/{r['ns']})",
                 pct(r["hit"], 0, False), pct(r["base"], 0, False), pct(r["excess"], 0),
                 ("<0.001" if r["p"] < 0.001 else f"{r['p']:.3f}") if not pd.isna(r["p"]) else "–",
                 pct(r["win"], 0, False), pct(r["net"])] for _, r in b.iterrows()]
        A(md_table(["순위", "기법", "계열", "수집처", "신호 (매수/매도)", "방향 적중률", "무작위 기준", "초과", "p값", "승률", "순수익 (0.07%)"], rows) + "\n")
        # 3. 종합 순위
        c = b.copy()
        c["r_net"] = c["net"].rank(ascending=False, method="min")
        c["r_acc"] = c["excess"].rank(ascending=False, method="min")
        c["score"] = (c["r_net"] + c["r_acc"]) / 2
        c = c.sort_values(["score", "net"], ascending=[True, False]).reset_index(drop=True)
        c["rank_all"] = np.arange(1, len(c) + 1)
        A(f"## {title}: 종합 순위 (신호 {MIN_ACC}건 이상, 순수익 순위와 정확도 순위의 평균)\n")
        rows = [[r.rank_all, f"{r['name']} (`{r['id']}`)", r["family"], r["origin"], r["n"], int(r["r_net"]), int(r["r_acc"]),
                 pct(r["net"]), pct(r["hit"], 0, False), pct(r["excess"], 0), pct(r["win"], 0, False)] for _, r in c.iterrows()]
        A(md_table(["종합 순위", "기법", "계열", "수집처", "신호 수", "순수익 순위", "정확도 순위", "순수익 (0.07%)", "방향 적중률", "초과", "승률"], rows) + "\n")
        ranks[win] = (a, b, c)
        none = D[D["n"] == 0]
        A(f"### {title}: 신호가 나오지 않은 기법 {len(none)}개\n")
        A(", ".join(f"{r['name']} (`{r['id']}`)" for _, r in none.iterrows()) + "\n" if len(none) else "없음.\n")
    with open(md_path, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    # 화면 출력: 요약
    for win in ("full", "open90"):
        a, b, c = ranks[win]
        print(f"\n===== {win}: active {len(a)}, n>={MIN_ACC}: {len(b)}")
        print("-- net top 25")
        for _, r in a.head(25).iterrows():
            print(f"{int(r.rank_net):3d} {r['id']:28s} {r['name'][:26]:26s} n={r['n']:3d} ({r['nl']}/{r['ns']}) win={r['win']:.0%} hit={r['hit']:.0%} ex={r['excess']:+.0%} gross={r['gross']:+.2%} net={r['net']:+.2%} net25={r['net25']:+.2%}")
        print("-- net bottom 8")
        for _, r in a.tail(8).iterrows():
            print(f"{int(r.rank_net):3d} {r['id']:28s} {r['name'][:26]:26s} n={r['n']:3d} win={r['win']:.0%} hit={r['hit']:.0%} gross={r['gross']:+.2%} net={r['net']:+.2%}")
        print("-- combined top 20")
        for _, r in c.head(20).iterrows():
            print(f"{int(r.rank_all):3d} {r['id']:28s} {r['name'][:26]:26s} n={r['n']:3d} ({r['nl']}/{r['ns']}) rnet={int(r['r_net'])} racc={int(r['r_acc'])} net={r['net']:+.2%} hit={r['hit']:.0%} base={r['base']:.0%} ex={r['excess']:+.0%} win={r['win']:.0%} p={r['p']:.3f}")
        bl = a[a["id"] == "base_long_open"]
        if len(bl):
            print("base_long_open rank", int(bl["rank_net"].iloc[0]), f"net={bl['net'].iloc[0]:+.2%}")


if __name__ == "__main__":
    main()
