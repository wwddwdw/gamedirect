"""새로 받은 1분봉이 기준 자료와 같은 날을 같은 시각으로 가리키는지 확인한다.

사용법: python3 -I crosscheck_minutes.py <새 1분봉 CSV> <기준 1분봉 CSV> <날짜 YYYY-MM-DD>

두 자료의 그날 정규장 종가를 -2분 ~ +2분씩 밀어 가며 비교한다.
밀지 않았을 때(0분) 가장 잘 맞아야 시각 해석(봉 시작 시각)이 서로 같은 것이다.
"""
import sys

import pandas as pd

NY = "America/New_York"


def day_close(path, day):
    df = pd.read_csv(path)
    t = pd.to_datetime(df["ts"], utc=True).dt.tz_convert(NY)
    mins = t.dt.hour * 60 + t.dt.minute
    keep = (t.dt.strftime("%Y-%m-%d") == day) & (mins >= 570) & (mins < 960)
    return pd.Series(df.loc[keep, "close"].astype(float).values, index=t[keep].dt.tz_localize(None).values).sort_index()


def main():
    new, ref, day = day_close(sys.argv[1], sys.argv[3]), day_close(sys.argv[2], sys.argv[3]), sys.argv[3]
    print(f"{day} 정규장 봉 수: 새 자료 {len(new)}, 기준 자료 {len(ref)}")
    if not len(new) or not len(ref):
        print("비교할 봉이 없다.")
        return 1
    rows = []
    for shift in (-2, -1, 0, 1, 2):
        s = new.copy()
        s.index = s.index + pd.Timedelta(minutes=shift)  # 새 자료의 시각을 shift 분 늦춘다
        both = pd.concat([s.rename("new"), ref.rename("ref")], axis=1, sort=True).dropna()
        if both.empty:
            continue
        rel = (both["new"] / both["ref"] - 1).abs()
        rows.append((shift, len(both), float(rel.median()), float((rel <= 0.0005).mean()), float(rel.max())))
        print(f"  새 자료를 {shift:+d}분 밀었을 때: 겹친 봉 {len(both)}, 차이 중앙값 {rel.median() * 100:.3f}%, "
              f"0.05% 안에 든 비율 {(rel <= 0.0005).mean() * 100:.1f}%, 최대 차이 {rel.max() * 100:.2f}%")
    best = min(rows, key=lambda r: r[2])
    print(f"가장 잘 맞는 이동: {best[0]:+d}분" + (" (시각 해석이 서로 같다)" if best[0] == 0 else " (시각 해석이 어긋난다. 변환을 고쳐야 한다)"))
    return 0 if best[0] == 0 else 2


if __name__ == "__main__":
    sys.exit(main())
