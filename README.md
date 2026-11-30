# KB KPI 대시보드

> 정리일: 2026-11-30 · 관리 분류: **재사용** · 제품 운영 상태: **시안 / 현재 실행 재검증 대기**

## 대표 실행

저장소 루트에서 별도 가상환경을 만든 뒤 실행합니다.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run "kb_dashboard_tab_mission.py"
```


## 데이터와 자산

kb_data_v3.xlsx의 Summary_KPI, Strategy_Progress, Funnel_Data, Partner_Eco, Cost_Pie, Dev_Resource 시트를 읽습니다.

재사용 후보: 월·부서 필터, 미달 미션, 전략·퍼널·개발 리소스 시각화.

## 현재 제한

여러 dashboard 파일은 이전 시안으로 유지합니다. final/pro/복사본을 최신으로 추정하지 않고 대표 파일을 우선합니다. `-e`, `open` 파일의 용도는 후속 확인합니다.

이번 정리는 소스·파일 구성 확인을 기준으로 하며 실제 실행·법적 정확성을 검증 완료로 표시하지 않습니다. 코드·데이터는 원본을 유지합니다.

## 다음 작업

[재현·분류 이슈 #1](https://github.com/sahara0212/kb_kpi/issues/1)의 완료 기준에 따라 확인합니다. 다음 검증에서는 환경·실행 커밋·입력 예시·화면/다운로드 결과를 기록합니다.

## 버전과 보관

조사 기준 커밋: `c5be5004ae7894f5775c5ba6214745f4783c8b5e`. 대표 실행 파일을 검증한 뒤 `demo-YYYY-MM-DD` 태그와 검증 범위를 기록합니다. 검증 전에는 안정 버전으로 표시하지 않습니다. '보관'은 문서상 분류이며 GitHub Archive나 파일 삭제를 의미하지 않습니다.
