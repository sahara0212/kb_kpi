import pandas as pd

# 1. Summary KPI (담당 부서 및 미션 추가)
# 문서 등을 참조하여 부서 매핑
df_kpi = pd.DataFrame({
    "ID": ["cost_saving", "work_diet", "mobile_sales", "platform_biz"],
    "Name": ["극단적 비용절감", "Work-Diet", "모바일 매출 비중", "플랫폼 제휴 발굴"],
    "Target": [15, 100000, 5, 12],
    "Actual": [9.5, 45000, 2.1, 8],
    "Unit": ["억원", "시간", "%", "건"],
    "Owner": ["장기상품부 / 총무부", "전사 혁신 TFT / 인사부", "다이렉트플랫폼부", "디지털전략부 / ICT본부"], # [cite: 39, 656, 659]
    "Mission_Critical": [
        "종이약관 발송 즉시 중단 및 '알림톡 전자약관' 전환율 60% 달성 추진", # [cite: 627, 656]
        "단순 반복 업무 RPA 추가 발굴 및 부서장 평가에 '마이워크 활용' 반영", # [cite: 700, 751]
        "모바일 청약 프로세스 간소화 및 LTE 노트북 보급률 점검", # [cite: 83, 94]
        "KB Innovation HUB 연계하여 헬스케어 스타트업 제휴 2건 이상 성사" # [cite: 35, 1147]
    ]
})

# 2. Strategy Progress (변동 없음)
df_strategy = pd.DataFrame({
    "Strategy": ["미래아키텍처 구축", "비용절감/조직최적화", "전통채널 디지털무장", "책임경영체계"],
    "Progress": [75, 60, 45, 92]
})

# 3. Funnel (담당 부서 추가)
df_funnel = pd.DataFrame({
    "Stage": ["고객니즈탐색", "상품추천", "계약체결", "보상서비스", "갱신관리"],
    "Scenario_Count": [15, 42, 30, 12, 25],
    "Conversion_Rate": [12, 25, 60, 90, 45],
    "Owner": ["마케팅기획부", "장기상품부", "다이렉트플랫폼부", "보상지원부", "장기계약관리부"] # 
})

# 4. Partner Ecosystem (변동 없음)
df_partner = pd.DataFrame({
    "Partner": ["보맵", "토스", "카카오페이", "뱅크샐러드", "투어모즈", "마이뱅크", "KB금융그룹"],
    "Type": ["InsurTech", "Platform", "Payment", "MyData", "Travel", "Bank", "Internal"],
    "Impact": [80, 95, 90, 70, 50, 60, 100],
    "Status": ["Active", "Active", "Active", "PoC", "Active", "PoC", "Core"]
})

# 5. Cost Pie (변동 없음)
df_cost = pd.DataFrame({
    "Label": ["전자약관 도입", "DM 발송 축소", "업무 프로세스 개선", "기타"],
    "Value": [5.5, 2.3, 2.0, 1.4]
})

# 6. Dev Resource (책임자 추가)
df_dev = pd.DataFrame({
    "Division": ["장기보상", "자동차보상", "마케팅", "GA영업", "법인영업"],
    "Limit": [100, 120, 80, 90, 60],
    "Usage": [95, 115, 95, 40, 55],
    "Owner": ["장기보상본부장", "자동차보상본부장", "마케팅본부장", "GA본부장", "법인영업본부장"], # [cite: 101]
    "Mission_Critical": [
        "중복/과잉 CSR 전수 재심사 및 차월 개발 한도 10% 삭감 조치",
        "중복/과잉 CSR 전수 재심사 및 차월 개발 한도 10% 삭감 조치",
        "신규 마케팅 요건 우선순위 재조정 (개발팀 협의 필수)",
        "-", "-"
    ]
})

# 엑셀 저장
with pd.ExcelWriter("kb_data_v3.xlsx") as writer:
    df_kpi.to_excel(writer, sheet_name="Summary_KPI", index=False)
    df_strategy.to_excel(writer, sheet_name="Strategy_Progress", index=False)
    df_funnel.to_excel(writer, sheet_name="Funnel_Data", index=False)
    df_partner.to_excel(writer, sheet_name="Partner_Eco", index=False)
    df_cost.to_excel(writer, sheet_name="Cost_Pie", index=False)
    df_dev.to_excel(writer, sheet_name="Dev_Resource", index=False)

print("✅ 'kb_data_v3.xlsx' (부서/미션 포함) 생성 완료!")