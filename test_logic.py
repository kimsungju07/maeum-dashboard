"""logic.py 함수 테스트: python test_logic.py"""
from logic import load_data, filter_data, kpi, sido_mean, factor_corr, pair_corr

df = load_data("data/merged.csv")
ALL = sorted(df["시도"].unique())
results = []


def check(name, how, cond, shown):
    results.append((name, how, "통과" if cond else "실패", shown))


f = filter_data(df, ALL, 2024, (0, 100))
check("filter_data", "전체 시도·2024년·전체 범위", len(f) == 229, f"{len(f)}행")
f2 = filter_data(df, ["서울특별시"], 2024, (0, 100))
check("filter_data", "서울특별시만 선택", len(f2) == 25 and set(f2["시도"]) == {"서울특별시"}, f"{len(f2)}행, 시도 {set(f2['시도'])}")
f3 = filter_data(df, ALL, 2024, (40, 100))
check("filter_data", "1인가구 비율 40% 이상", f3["1인가구비율"].min() >= 40, f"{len(f3)}행, 최솟값 {f3['1인가구비율'].min()}")

k = kpi(f)
check("kpi", "2024년 전체 데이터", k[0] > 0 and k[2] is not None, str(k))
k0 = kpi(df.iloc[0:0])
check("kpi", "빈 데이터", k0 == (0.0, 0.0, None), str(k0))

s = sido_mean(f)
check("sido_mean", "2024년 전체 데이터", len(s) == 17 and s["평균 우울감 경험률"].is_monotonic_decreasing, f"{len(s)}개 시도, 1위 {s.iloc[0, 0]}")

c = factor_corr(df)
check("factor_corr", "3년 전체 데이터", len(c) == 3 and c.iloc[0, 0] == "스트레스 인지율", c.to_dict("records"))
c0 = factor_corr(df.iloc[0:2])
check("factor_corr", "2행뿐인 데이터", c0.empty, "빈 표")

p1 = pair_corr(df, "스트레스인지율")
check("pair_corr", "3년 전체·스트레스 인지율", p1 == 0.39, str(p1))
p0 = pair_corr(df.iloc[0:2], "1인가구비율")
check("pair_corr", "2행뿐인 데이터", p0 is None, str(p0))

for r in results:
    print(" | ".join(map(str, r)))
print("실패", sum(r[2] == "실패" for r in results), "개")
