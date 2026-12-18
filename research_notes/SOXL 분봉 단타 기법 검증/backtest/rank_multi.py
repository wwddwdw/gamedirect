"""여러 날 자료로 돌린 결과(results.csv)에서 기법 순위표를 만든다.

사용법:
    python3 -I rank_multi.py <결과 폴더> <저장할 .md 경로> [자료 설명 .md]

rank.py가 검증일 하루의 순위라면, 이 파일은 자료에 있는 모든 거래일을 합친 순위다.
  1. 순수익 순위: 전체 기간 순수익 합계 (슬리피지 왕복 2센트 + 수수료 편도 0.07% 가정)
  2. 정확도 순위: 방향 적중률이 무작위 진입보다 얼마나 높았나 (신호가 충분한 기법만)
  3. 종합 순위: 위 두 순위의 평균
  4. 검증일 순위가 다른 날에도 유지됐는지 (순위 상관, 검증일 상위 기법의 다른 날 성적)
"""
from __future__ import annotations

import json
import math
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rank import md_table, origin, pct  # noqa: E402


def pval(p):
    if p is None or (isinstance(p, float) and math.isnan(p)):
        return "–"
    return "<0.001" if p < 0.001 else f"{p:.3f}"


def prep(R, scope, win, n_days):
    g = lambda k: R[f"{scope}_{win}_{k}"] if f"{scope}_{win}_{k}" in R else pd.Series(np.nan, index=R.index)
    D = pd.DataFrame({
        "id": R["id"], "name": R["name"], "family": R["family"], "tf": R["tf"].astype(int), "origin": R["id"].map(origin),
        "n": g("c0_n").fillna(0).astype(int), "nl": g("n_long").fillna(0).astype(int), "ns": g("n_short").fillna(0).astype(int),
        "win": g("c0_win"), "hit": g("hit"), "base": g("basehit"), "p": g("p"), "gross": g("gross"),
        "net": g("c7_total"), "net25": g("c25_total"), "net0": g("c0_total"), "pf": g("c7_pf"), "mdd": g("c7_mdd"),
        "days": g("days").fillna(0).astype(int), "posdays": g("posdays"), "worst": g("worstday"), "best": g("bestday"),
    })
    D["excess"] = D["hit"] - D["base"]
    D["perday"] = D["net"] / max(n_days, 1)
    return D


def label(r):
    return f"{r['name']} (`{r['id']}`)"


def spearman(x, y):
    """순위 상관(동순위는 평균 순위)."""
    if len(x) < 3:
        return float("nan")
    return float(np.corrcoef(pd.Series(x).rank().to_numpy(), pd.Series(y).rank().to_numpy())[0, 1])


def main():
    out_dir, md_path = sys.argv[1], sys.argv[2]
    note_path = sys.argv[3] if len(sys.argv) > 3 else None
    R = pd.read_csv(os.path.join(out_dir, "results.csv"))
    meta = json.load(open(os.path.join(out_dir, "meta.json"), encoding="utf-8"))
    if "error" in R:
        R = R[R["error"].isna()].reset_index(drop=True)
    n_days = int(meta["n_days"])
    min_acc = max(20, n_days)  # 정확도·종합 순위에 넣는 최소 신호 수
    L = []
    A = L.append
    A(f"# {meta['symbol']} {meta['first_day']} ~ {meta['last_day']} ({n_days}거래일) 기법 순위표\n")
    A(f"검증한 기법 {len(R)}개. 순수익은 전체 기간의 거래 수익을 더한 값에서 슬리피지(왕복 2센트)와 수수료(편도 0.07% 가정)를 뺀 것이다(복리 아님). "
      "'방향 적중률'은 모든 기법에 같은 자(진입가에서 1분봉 ATR의 3배 거리에 먼저 닿는 쪽, 60분 제한)를 댄 값이고, "
      "'무작위 기준'은 같은 날들에 같은 방향으로 아무 때나 진입했을 때의 적중률이다. "
      f"정확도·종합 순위는 전체 기간 신호가 {min_acc}건 이상인 기법만 대상으로 한다.\n")
    if note_path and os.path.exists(note_path):
        A(open(note_path, encoding="utf-8").read().strip() + "\n")
    summary = {}
    for win, title in (("full", "정규장 전체"), ("open90", "개장 후 90분에 진입한 거래")):
        D = prep(R, "a", win, n_days)
        act = D[D["n"] > 0].copy()
        a = act.sort_values("net", ascending=False).reset_index(drop=True)
        a["rank_net"] = np.arange(1, len(a) + 1)
        A(f"## {title}: 순수익 순위 (거래가 나온 {len(a)}개 기법, {n_days}거래일 합계)\n")
        rows = [[r.rank_net, label(r), r["family"], r["origin"], f"{r['tf']}분", f"{r['n']} ({r['nl']}/{r['ns']})",
                 f"{r['days']}/{n_days}", pct(r["posdays"], 0, False), pct(r["win"], 0, False), pct(r["gross"]), pct(r["net"]),
                 pct(r["perday"], 3), pct(r["worst"]), pct(r["best"]), pct(r["net25"])] for _, r in a.iterrows()]
        A(md_table(["순위", "기법", "계열", "수집처", "봉", "거래 (매수/매도)", "거래한 날", "수익 난 날 비율", "승률", "비용 전",
                    "순수익 (0.07%)", "하루 평균", "최악의 날", "최고의 날", "순수익 (0.25%)"], rows) + "\n")
        b = act[act["n"] >= min_acc].sort_values(["excess", "net"], ascending=False).reset_index(drop=True)
        b["rank_acc"] = np.arange(1, len(b) + 1)
        A(f"## {title}: 정확도 순위 (신호 {min_acc}건 이상인 {len(b)}개 기법, 방향 적중률 초과 순)\n")
        rows = [[r.rank_acc, label(r), r["family"], r["origin"], f"{r['n']} ({r['nl']}/{r['ns']})", pct(r["hit"], 1, False),
                 pct(r["base"], 1, False), pct(r["excess"], 1), pval(r["p"]), pct(r["win"], 0, False), pct(r["net"])] for _, r in b.iterrows()]
        A(md_table(["순위", "기법", "계열", "수집처", "신호 (매수/매도)", "방향 적중률", "무작위 기준", "초과", "p값", "승률", "순수익 (0.07%)"], rows) + "\n")
        if len(b):
            k5, k1 = int((b["p"] < 0.05).sum()), int((b["p"] < 0.01).sum())
            bonf = 0.05 / len(b)
            A(f"- 여러 기법을 한꺼번에 시험한 데 따른 우연: {len(b)}개 중 p<0.05는 {k5}개(우연만으로 많아야 약 {len(b) * 0.05:.1f}개 기대), "
              f"p<0.01은 {k1}개(많아야 약 {len(b) * 0.01:.1f}개), 본페로니 기준 {bonf:.5f}을 넘은 기법은 {int((b['p'] < bonf).sum())}개. "
              "같은 날의 신호는 서로 독립이 아니어서 p값은 실제보다 작게 나온다.\n")
        c = b.copy()
        c["r_net"] = c["net"].rank(ascending=False, method="min")
        c["r_acc"] = c["excess"].rank(ascending=False, method="min")
        c["score"] = (c["r_net"] + c["r_acc"]) / 2
        c = c.sort_values(["score", "net"], ascending=[True, False]).reset_index(drop=True)
        c["rank_all"] = np.arange(1, len(c) + 1)
        A(f"## {title}: 종합 순위 (신호 {min_acc}건 이상, 순수익 순위와 정확도 순위의 평균)\n")
        rows = [[r.rank_all, label(r), r["family"], r["origin"], r["n"], int(r["r_net"]), int(r["r_acc"]), pct(r["net"]),
                 pct(r["posdays"], 0, False), pct(r["hit"], 1, False), pct(r["excess"], 1), pval(r["p"]), pct(r["win"], 0, False)] for _, r in c.iterrows()]
        A(md_table(["종합 순위", "기법", "계열", "수집처", "신호 수", "순수익 순위", "정확도 순위", "순수익 (0.07%)", "수익 난 날 비율",
                    "방향 적중률", "초과", "p값", "승률"], rows) + "\n")
        # 검증일 순위가 다른 날에도 유지됐는가
        T, O = prep(R, "t", win, 1), prep(R, "o", win, max(n_days - 1, 1))
        both = (T["n"] > 0) & (O["n"] > 0)
        A(f"## {title}: 검증일({meta['target']}) 순위는 다른 날에도 유지됐나\n")
        if n_days < 2 or not both.any():
            A("다른 날 자료가 없어 비교하지 못했다.\n")
        else:
            rho_net = spearman(T.loc[both, "net"], O.loc[both, "net"])
            ok = both & T["excess"].notna() & O["excess"].notna()
            rho_acc = spearman(T.loc[ok, "excess"], O.loc[ok, "excess"])
            A(f"- 검증일과 다른 {n_days - 1}거래일 모두에서 거래가 나온 기법 {int(both.sum())}개의 순위 상관(스피어만): "
              f"순수익 {rho_net:+.2f}, 방향 적중률 초과 {rho_acc:+.2f}. 1이면 순위가 그대로, 0이면 무관, 음수면 뒤집혔다는 뜻이다.\n")
            orank = O.loc[O["n"] > 0, "net"].rank(ascending=False, method="min")
            top = T[T["n"] > 0].sort_values("net", ascending=False).head(20)
            rows = []
            for i, (ix, r) in enumerate(top.iterrows(), 1):
                o = O.loc[ix]
                rows.append([i, label(r), pct(r["net"]), int(o["n"]), pct(o["net"]) if o["n"] else "–", pct(o["perday"], 3) if o["n"] else "–",
                             pct(o["posdays"], 0, False) if o["n"] else "–", f"{int(orank[ix])}/{int((O['n'] > 0).sum())}" if o["n"] else "거래 없음"])
            A(md_table(["검증일 순위", "기법", "검증일 순수익", "다른 날 거래 수", "다른 날 순수익 합계", "다른 날 하루 평균", "다른 날 수익 난 날 비율", "다른 날 순위"], rows) + "\n")
        none = D[D["n"] == 0]
        A(f"### {title}: 전체 기간에 신호가 한 번도 없던 기법 {len(none)}개\n")
        A((", ".join(label(r) for _, r in none.iterrows()) + "\n") if len(none) else "없음.\n")
        summary[win] = (a, b, c)
    with open(md_path, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    for win in ("full", "open90"):
        a, b, c = summary[win]
        print(f"\n===== {win}: {n_days} days, active {len(a)}, n>={min_acc}: {len(b)}, positive net {int((a['net'] > 0).sum())}")
        show = lambda r: (f"{r['id']:26s} {r['name'][:24]:24s} n={r['n']:4d} days={r['days']:2d} pos={r['posdays']:.0%} hit={r['hit']:.1%} "
                          f"ex={r['excess']:+.1%} p={pval(r['p'])} gross={r['gross']:+.2%} net={r['net']:+.2%} worst={r['worst']:+.2%}")
        print("-- net top 15")
        for _, r in a.head(15).iterrows():
            print(f"{int(r.rank_net):3d}", show(r))
        print("-- net bottom 5")
        for _, r in a.tail(5).iterrows():
            print(f"{int(r.rank_net):3d}", show(r))
        print("-- combined top 15")
        for _, r in c.head(15).iterrows():
            print(f"{int(r.rank_all):3d} rnet={int(r['r_net'])} racc={int(r['r_acc'])}", show(r))


if __name__ == "__main__":
    main()
