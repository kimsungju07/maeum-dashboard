"""마음지도 대시보드에서 쓰는 계산 함수 (화면과 분리해 테스트하기 쉽게 만듦)"""
import pandas as pd

FACTORS = {
    "스트레스 인지율": "스트레스인지율",
    "1인가구 비율": "1인가구비율",
    "독거노인가구 비율": "독거노인가구비율",
}


def load_data(path):
    """merged.csv를 읽어 DataFrame으로 돌려준다."""
    return pd.read_csv(path, encoding="utf-8-sig")


def filter_data(df, sidos, year, ratio_range):
    """사이드바에서 고른 시도·연도·1인가구 비율 범위에 맞는 행만 남긴다."""
    low, high = ratio_range
    mask = (
        df["시도"].isin(sidos)
        & (df["연도"] == year)
        & df["1인가구비율"].between(low, high)
    )
    return df[mask]


def kpi(df):
    """KPI 카드 3개 값: (평균 우울감 경험률, 평균 1인가구 비율, 1인가구-우울감 상관계수).
    데이터가 없으면 (0, 0, None), 상관계수는 3행 미만이면 None."""
    if len(df) == 0:
        return 0.0, 0.0, None
    dep = float(round(df["우울감경험률"].mean(), 1))
    one = float(round(df["1인가구비율"].mean(), 1))
    r = float(round(df["1인가구비율"].corr(df["우울감경험률"]), 2)) if len(df) >= 3 else None
    return dep, one, r


def sido_mean(df):
    """근거 1: 시도별 평균 우울감 경험률 (높은 순)."""
    out = (df.groupby("시도", as_index=False)["우울감경험률"].mean()
             .rename(columns={"우울감경험률": "평균 우울감 경험률"})
             .sort_values("평균 우울감 경험률", ascending=False))
    out["평균 우울감 경험률"] = out["평균 우울감 경험률"].round(2)
    return out.reset_index(drop=True)


def factor_corr(df):
    """근거 3: 요인별로 우울감 경험률과의 상관계수. 3행 미만이면 빈 표."""
    if len(df) < 3:
        return pd.DataFrame(columns=["요인", "상관계수"])
    rows = [(name, round(df[col].corr(df["우울감경험률"]), 2)) for name, col in FACTORS.items()]
    return pd.DataFrame(rows, columns=["요인", "상관계수"]).sort_values("상관계수", ascending=False).reset_index(drop=True)


def top_region(df):
    """선택 범위에서 우울감 경험률이 가장 높은 시군구 (한 줄 결론용)."""
    if len(df) == 0:
        return None
    row = df.loc[df["우울감경험률"].idxmax()]
    return f'{row["시도"]} {row["시군구"]} ({row["우울감경험률"]}%)'


def pair_corr(df, xcol, ycol="우울감경험률"):
    """근거 2 산점도 위에 보여 줄 두 열의 상관계수. 3행 미만이면 None."""
    if len(df) < 3:
        return None
    return float(round(df[xcol].corr(df[ycol]), 2))
