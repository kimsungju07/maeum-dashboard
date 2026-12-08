"""마음지도 전처리: KOSIS CSV 3개 -> data/merged.csv"""
import sys, json
import pandas as pd

DEP, HH, ST, OUT = sys.argv[1:5]
YEARS = [2022, 2023, 2024]
log = {}

def survey_long(path, value_name, strip_code=False):
    """지역사회건강조사 표(우울감·스트레스) -> 시도·시군구·연도·값 (세로)"""
    df = pd.read_csv(path, encoding='cp949', header=[0, 1])
    cols = ['시도', '시군구', '구']
    for y in YEARS:
        cols += [f'{y}_응답자수', f'{y}_조율', f'{y}_조율SE', f'{y}_표준화율', f'{y}_표준화율SE']
    df.columns = cols
    if strip_code:   # "001 서울특별시" -> "서울특별시"
        for c in ['시도', '시군구', '구']:
            df[c] = df[c].str.split(' ', n=1).str[-1]
    raw = df.shape
    sgg = df[(df['시군구'] != '소계') & (df['구'] == '소계')]       # 시도 소계·일반구 행 제외
    long = sgg.melt(id_vars=['시도', '시군구'], value_vars=[f'{y}_조율' for y in YEARS],
                    var_name='연도', value_name=value_name)
    long['연도'] = long['연도'].str[:4].astype(int)
    long[value_name] = pd.to_numeric(long[value_name], errors='coerce')   # "-" -> NaN
    n_na = int(long[value_name].isna().sum())
    na_rows = long[long[value_name].isna()][['시도', '시군구', '연도']].values.tolist()
    long = long.dropna(subset=[value_name])
    return long, dict(raw=raw, 시군구행=len(sgg), 세로=len(long) + n_na, 결측=n_na, 결측행=na_rows, 정리후=len(long))

dep, log['우울감'] = survey_long(DEP, '우울감경험률')
st, log['스트레스'] = survey_long(ST, '스트레스인지율', strip_code=True)

# 가구 데이터
SIDO = {'11': '서울특별시', '21': '부산광역시', '22': '대구광역시', '23': '인천광역시', '24': '광주광역시',
        '25': '대전광역시', '26': '울산광역시', '29': '세종특별자치시', '31': '경기도', '32': '강원특별자치도',
        '33': '충청북도', '34': '충청남도', '35': '전북특별자치도', '36': '전라남도', '37': '경상북도',
        '38': '경상남도', '39': '제주특별자치도'}
h = pd.read_csv(HH, encoding='cp949', dtype=str).iloc[:, :10]
h.columns = ['코드', '시군구', '연령코드', '연령', '항목코드', '항목', '단위', '2022', '2023', '2024']
h_raw = h.shape
h = h[h['항목'].isin(['일반가구[가구]', '1인[가구]'])]
h = h[~h['코드'].str[-3:].isin(['003', '004', '005'])]   # 동부·읍부·면부 제외
h = h[h['코드'].str[-1] == '0']                          # 일반구 제외 (시 단위만)
h['시도'] = h['코드'].str[:2].map(SIDO)
OLD = ['65~69세', '70~74세', '75~79세', '80~84세', '85세이상']
hl = h.melt(id_vars=['시도', '시군구', '연령', '항목'], value_vars=[str(y) for y in YEARS],
            var_name='연도', value_name='가구수')
hl['연도'] = hl['연도'].astype(int)
hl['가구수'] = pd.to_numeric(hl['가구수'], errors='coerce')
k = ['시도', '시군구', '연도']
tot = hl[(hl['연령'] == '합계') & (hl['항목'] == '일반가구[가구]')].set_index(k)['가구수']
one = hl[(hl['연령'] == '합계') & (hl['항목'] == '1인[가구]')].set_index(k)['가구수']
old1 = hl[hl['연령'].isin(OLD) & (hl['항목'] == '1인[가구]')].groupby(k)['가구수'].sum(min_count=1)
hh = pd.DataFrame({'일반가구수': tot, '1인가구수': one, '고령1인가구수': old1}).reset_index()
hh_na = hh[hh[['일반가구수', '1인가구수']].isna().any(axis=1)][k].values.tolist()
hh['1인가구비율'] = (hh['1인가구수'] / hh['일반가구수'] * 100).round(1)
hh['독거노인가구비율'] = (hh['고령1인가구수'] / hh['일반가구수'] * 100).round(1)
log['가구'] = dict(raw=h_raw, 세로=len(hh), 결측=len(hh_na), 결측행=hh_na)
hh = hh.dropna(subset=['1인가구비율'])
log['가구']['정리후'] = len(hh)

m = dep.merge(hh, on=k, how='left', indicator=True)
log['병합1_미매칭'] = int((m['_merge'] != 'both').sum())
m = m.drop(columns='_merge').merge(st, on=k, how='left', indicator=True)
log['병합2_미매칭'] = int((m['_merge'] != 'both').sum())
m = m.drop(columns='_merge')
m = m[['시도', '시군구', '연도', '우울감경험률', '스트레스인지율', '1인가구비율', '독거노인가구비율',
       '일반가구수', '1인가구수', '고령1인가구수']].sort_values(k).reset_index(drop=True)
for c in ['일반가구수', '1인가구수', '고령1인가구수']:
    m[c] = m[c].astype(int)
log['병합후'] = m.shape
log['병합후_결측'] = int(m.isna().sum().sum())

# 이상치 (IQR 1.5배)
out = {}
for c in ['우울감경험률', '스트레스인지율', '1인가구비율', '독거노인가구비율']:
    q1, q3 = m[c].quantile([.25, .75]); iqr = q3 - q1
    sel = m[(m[c] < q1 - 1.5 * iqr) | (m[c] > q3 + 1.5 * iqr)]
    out[c] = dict(개수=len(sel), 하한=round(q1 - 1.5 * iqr, 1), 상한=round(q3 + 1.5 * iqr, 1),
                 예=sel.sort_values(c)[['시도', '시군구', '연도', c]].head(3).values.tolist() +
                    sel.sort_values(c)[['시도', '시군구', '연도', c]].tail(3).values.tolist())
log['이상치'] = out
m.to_csv(OUT, index=False, encoding='utf-8-sig')
print(json.dumps(log, ensure_ascii=False, indent=1, default=str))
