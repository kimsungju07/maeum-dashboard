import altair as alt
import streamlit as st

from logic import load_data, filter_data, kpi, sido_mean, factor_corr

st.set_page_config(page_title="마음지도", page_icon="🗺️", layout="wide")


@st.cache_data
def get_data():
    return load_data("data/merged.csv")


df = get_data()

# ---------------- 사이드바: 필터는 한곳에 ----------------
st.sidebar.header("필터")
all_sido = sorted(df["시도"].unique())
sidos = st.sidebar.multiselect("시도 선택", all_sido, default=all_sido)
year = st.sidebar.selectbox("연도 선택", sorted(df["연도"].unique(), reverse=True))
lo, hi = float(df["1인가구비율"].min()), float(df["1인가구비율"].max())
ratio_range = st.sidebar.slider("1인가구 비율 범위 (%)", lo, hi, (lo, hi), step=0.5)

fdf = filter_data(df, sidos, year, ratio_range)

# ---------------- 제목과 한 줄 결론 ----------------
st.title("1인가구 비율이 높은 시군구일수록 우울감 경험률도 높을까?")
st.caption(
    "한 줄 결론: 1인가구 비율과 우울감은 거의 관계가 없었고(r ≈ 0), "
    "우울감은 스트레스 인지율이 높은 동네에서 더 높았다(r ≈ 0.39).  "
    "| 출처: 질병관리청 지역사회건강조사, 국가데이터처 인구총조사 (2022~2024)"
)

if fdf.empty:
    st.warning("선택한 조건에 맞는 시군구가 없어요. 필터를 넓혀 주세요.")
    st.stop()

# ---------------- KPI: 중요한 숫자는 크게 ----------------
dep, one, r = kpi(fdf)
c1, c2, c3 = st.columns(3)
c1.metric("평균 우울감 경험률", f"{dep}%")
c2.metric("평균 1인가구 비율", f"{one}%")
c3.metric("1인가구–우울감 상관계수", "-" if r is None else f"{r:+.2f}")
st.caption(f"선택한 시군구 {len(fdf)}곳 · {year}년 기준")

# ---------------- 차트 3개 이내 ----------------
left, right = st.columns(2)

with left:
    st.subheader("근거 1 · 시도별 평균 우울감 경험률")
    bar = (
        alt.Chart(sido_mean(fdf))
        .mark_bar(color="#2f6fd1", cornerRadiusEnd=4)
        .encode(
            x=alt.X("평균 우울감 경험률:Q", title="우울감 경험률 (%)"),
            y=alt.Y("시도:N", sort="-x", title=None),
            tooltip=["시도", "평균 우울감 경험률"],
        )
        .properties(height=420)
    )
    st.altair_chart(bar, use_container_width=True)

with right:
    tab1, tab2 = st.tabs(["근거 2 · 산점도", "근거 3 · 요인별 상관계수"])
    with tab1:
        points = (
            alt.Chart(fdf)
            .mark_circle(size=50, opacity=0.5, color="#2f6fd1")
            .encode(
                x=alt.X("1인가구비율:Q", title="1인가구 비율 (%)", scale=alt.Scale(zero=False)),
                y=alt.Y("우울감경험률:Q", title="우울감 경험률 (%)"),
                tooltip=["시도", "시군구", "1인가구비율", "우울감경험률", "스트레스인지율"],
            )
        )
        trend = points.transform_regression("1인가구비율", "우울감경험률").mark_line(color="#202124", size=2)
        st.altair_chart((points + trend).properties(height=380), use_container_width=True)
    with tab2:
        corr = factor_corr(fdf)
        cbar = (
            alt.Chart(corr)
            .mark_bar(cornerRadiusEnd=4)
            .encode(
                x=alt.X("상관계수:Q", title="우울감 경험률과의 상관계수 (r)", scale=alt.Scale(domain=[-0.6, 0.6])),
                y=alt.Y("요인:N", sort="-x", title=None),
                color=alt.condition("datum.상관계수 > 0.3", alt.value("#2f6fd1"), alt.value("#b0b6bd")),
                tooltip=["요인", "상관계수"],
            )
            .properties(height=380)
        )
        st.altair_chart(cbar, use_container_width=True)

# ---------------- 데이터 보기 ----------------
with st.expander("데이터 보기"):
    st.dataframe(
        fdf[["시도", "시군구", "연도", "우울감경험률", "스트레스인지율", "1인가구비율", "독거노인가구비율"]],
        use_container_width=True,
        hide_index=True,
    )
