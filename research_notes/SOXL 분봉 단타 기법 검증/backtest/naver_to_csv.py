"""네이버 증권의 '1일' 차트 자료(JSON)를 검증 코드가 읽는 1분봉 CSV로 바꾼다.

사용법:
    python3 -I naver_to_csv.py <JSON 폴더> <CSV 저장 폴더>

JSON 폴더에는 아래 주소에서 받은 파일이 <코드>_day.json 이름으로 있어야 한다.
    https://api.stock.naver.com/chart/foreign/item/<코드>?periodType=day        (예: SOXL.K, SOXS.K, SOXX.O, QQQ.O, NVDA.O)
    https://api.stock.naver.com/chart/foreign/item/SOXL.K?periodType=dayCandle  (SOXL.K_dayCandle.json, 일봉)

이 자료의 성격 (중요):
  - 분마다 '가격 하나'와 '누적 거래량'만 있다. 분봉의 시가·고가·저가는 없다.
  - 가장 최근 거래일 하루치(09:30~16:00, 391개)와 그 전날 오후 일부만 준다.
  - 첫 점(09:30)의 가격이 공식 시가와 1% 넘게 다른 종목이 있어(NVDA, SOXL), 각 점은
    '그 분이 끝날 때의 가격'(= 1분봉 종가)으로 해석했다. 16:00 점은 장 마감 뒤 가격이라 버린다.

그래서 1분봉을 이렇게 만든다 (근사):
  - 종가 = 그 분의 가격
  - 시가 = 직전 분의 종가 (그날 첫 봉은 자료에 적힌 공식 시가)
  - 고가 = max(시가, 종가), 저가 = min(시가, 종가)  -> 분 안에서 생긴 꼬리는 알 수 없어 빠진다
  - SOXL 첫 봉의 저가만 일봉 저가로 보정한다 (일봉 저가가 모든 분 가격보다 낮으면 첫 1분 안에 찍힌 것)
  - 거래량 = 누적 거래량의 차이. 그날 첫 봉은 프리장 거래량과 섞여 있어 알 수 없으므로 둘째 봉 값을 넣는다.
"""
from __future__ import annotations

import json
import os
import sys

import pandas as pd

SYMBOLS = {"SOXL.K": "SOXL", "SOXS.K": "SOXS", "SOXX.O": "SOXX", "QQQ.O": "QQQ", "NVDA.O": "NVDA"}
NY = "America/New_York"


def bars_from_points(points, first_open=None):
    """points: [{localDateTime, currentPrice, accumulatedTradingVolume}] (한 거래일, 시간순)"""
    rows = []
    prev_c = prev_v = None
    for p in points:
        t = pd.Timestamp(p["localDateTime"][:8] + " " + p["localDateTime"][8:10] + ":" + p["localDateTime"][10:12])
        mins = t.hour * 60 + t.minute
        if mins >= 960:  # 16:00 이후 점은 버린다
            continue
        if mins < 570:  # 09:30 이전 점은 봉으로 만들지 않고 직전 값으로만 쓴다
            prev_c, prev_v = float(p["currentPrice"]), float(p["accumulatedTradingVolume"])
            continue
        c = float(p["currentPrice"])
        cv = float(p["accumulatedTradingVolume"])
        if prev_c is None:
            o = float(first_open) if first_open is not None else c
            v = float("nan")
        else:
            o = prev_c
            v = max(cv - prev_v, 0.0)
        rows.append(dict(ts=t, open=o, high=max(o, c), low=min(o, c), close=c, volume=v))
        prev_c, prev_v = c, cv
    df = pd.DataFrame(rows)
    if len(df) > 1 and pd.isna(df.loc[0, "volume"]):
        df.loc[0, "volume"] = df.loc[1, "volume"]
    return df


def main():
    src, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    daily = None
    dp = os.path.join(src, "SOXL.K_dayCandle.json")
    if os.path.exists(dp):
        d = json.load(open(dp, encoding="utf-8"))
        daily = pd.DataFrame(
            [dict(date=f"{x['localDate'][:4]}-{x['localDate'][4:6]}-{x['localDate'][6:]}", open=x["openPrice"], high=x["highPrice"],
                  low=x["lowPrice"], close=x["closePrice"], volume=x["accumulatedTradingVolume"]) for x in d["priceInfos"]]
        ).set_index("date")
        daily.to_csv(os.path.join(out, "SOXL_1d.csv"))
        print(f"SOXL_1d.csv: {len(daily)}일, {daily.index[0]} ~ {daily.index[-1]}")
    for code, sym in SYMBOLS.items():
        p = os.path.join(src, f"{code}_day.json")
        if not os.path.exists(p):
            print(f"{sym}: 파일 없음")
            continue
        d = json.load(open(p, encoding="utf-8"))
        parts = []
        if d.get("lastPriceInfos"):
            parts.append(bars_from_points(d["lastPriceInfos"]))
        cur = bars_from_points(d["priceInfos"], first_open=d.get("openPrice"))
        if sym == "SOXL" and daily is not None:
            day = f"{d['tradeBaseAt'][:4]}-{d['tradeBaseAt'][4:6]}-{d['tradeBaseAt'][6:]}"
            if day in daily.index and float(daily.loc[day, "low"]) < cur["low"].min():
                cur.loc[0, "low"] = float(daily.loc[day, "low"])
        parts.append(cur)
        df = pd.concat(parts, ignore_index=True)
        ts = df["ts"].dt.tz_localize(NY).dt.tz_convert("UTC")
        df["ts"] = ts.dt.strftime("%Y-%m-%dT%H:%M:%SZ")
        df.to_csv(os.path.join(out, f"{sym}_1m.csv"), index=False)
        print(f"{sym}_1m.csv: {len(df)}행 (검증일 {len(cur)}봉, 시가 {cur['open'].iloc[0]}, 마지막 종가 {cur['close'].iloc[-1]}, 거래량 합 {cur['volume'].sum():,.0f})")


if __name__ == "__main__":
    main()
