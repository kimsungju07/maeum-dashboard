# 마음지도 (B반)

질문: 1인가구 비율이 높은 시군구일수록 우울감 경험률도 높을까?

## 파일
- `app.py` : Streamlit 대시보드 화면
- `logic.py` : 계산 함수 (filter_data, kpi, sido_mean, factor_corr)
- `test_logic.py` : 함수 테스트 (`python test_logic.py`)
- `prep.py` : KOSIS 원본 CSV 3개 → `data/merged.csv` 전처리
- `eda.py` : 보고서용 근거 그래프 3개 → `figs/`
- `data/merged.csv` : 병합 결과 (687행 × 10열, UTF-8)

## 데이터 출처 (KOSIS)
- 시·군·구별 연간 우울감 경험률 (질병관리청 지역사회건강조사): https://kosis.kr/statHtml/statHtml.do?orgId=177&tblId=DT_H_MENTAL_DEPRESS
- 가구주의 연령 및 가구원수별 가구(일반가구) - 시군구 (국가데이터처 인구총조사): https://kosis.kr/statHtml/statHtml.do?orgId=101&tblId=DT_1JC1511
- 시·군·구별 스트레스 인지율 (질병관리청 지역사회건강조사): https://kosis.kr/statHtml/statHtml.do?orgId=177&tblId=DT_H_MENTAL_STRESS

## 실행
```
pip install -r requirements.txt
streamlit run app.py
```
