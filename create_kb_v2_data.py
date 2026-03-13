import pandas as pd

# 1. Summary KPI (액션 가이드 추가)
df_kpi = pd.DataFrame({
    "ID": ["cost_saving", "work_diet", "mobile_sales", "platform_biz"],
    "Name": ["극단적 비용절감", "Work-Diet (업무효율)", "모바일 매출 비중", "플랫폼 제휴 발굴"],
    "Target": [15, 100000, 5, 12],
    "Actual": [9.5, 45000, 2.1, 8], # 시뮬레이션을 위해 일부러 수치를 낮게 조정함
    "Unit": ["억원", "시간", "%", "건"],
    "Action_Warning": [
        "⚠️ 종이약관 발송비중 축소 및 모바일 전자약관(알림톡) 전환 가속화 ", 
        "⚠️ 단순/반복 업무 RPA 추가 발굴 및 마이워크 사용 독려 [cite: 928]",
        "⚠️ LTE 노트북 보급 확대 및 모바일 청약 UX/UI 긴급 점검 [cite: 332]",
        "⚠️ KB Innovation HUB 연계 스타트업 발굴 및 Open API 테스트 지원 [cite: 1385]"
    ]
})

# 2. Strategy Progress
df_strategy = pd.DataFrame({
    "Strategy": ["미래아키텍처 구축", "비용절감/조직최적화", "전통채널 디지털무장", "책임경영체계"],
    "Progress": [75, 60, 45, 92]
})

# 3. Customer Factory (Funnel)
df_funnel = pd.DataFrame({
    "Stage": ["고객니즈탐색", "상품추천", "계약체결", "보상서비스", "갱신관리"],
    "Scenario_Count": [15, 42, 30, 12, 25],
    "Conversion_Rate": [12, 25, 60, 90, 45]
})

# 4. Partner Ecosystem
df_partner = pd.DataFrame({
    "Partner": ["보맵", "토스", "카카오페이", "뱅크샐러드", "투어모즈", "마이뱅크", "KB금융그룹"],
    "Type": ["InsurTech", "Platform", "Payment", "MyData", "Travel", "Bank", "Internal"],
    "Impact": [80, 95, 90, 70, 50, 60, 100],
    "Status": ["Active", "Active", "Active", "PoC", "Active", "PoC", "Core"]
})

# 5. Cost Pie
df_cost = pd.DataFrame({
    "Label": ["전자약관 도입", "DM 발송 축소", "업무 프로세스 개선", "기타"],
    "Value": [5.5, 2.3, 2.0, 1.4]
})

# 6. Dev Resource (액션 가이드 추가)
df_dev = pd.DataFrame({
    "Division": ["장기보상", "자동차보상", "마케팅", "GA영업", "법인영업"],
    "Limit": [100, 120, 80, 90, 60],
    "Usage": [95, 115, 95, 40, 55],
    "Action_Critical": [
        "🚨 중복/과잉 요건 심사 강화 및 CSR 처리 레벨업 교육 실시 ",
        "🚨 중복/과잉 요건 심사 강화 및 CSR 처리 레벨업 교육 실시 ",
        "🚨 마케팅 관련 신규 요건 우선순위 재조정 및 총량제 평가 반영 [cite: 339]",
        "-", "-"
    ]
})

# 엑셀 파일로 저장
with pd.ExcelWriter("kb_data_v2.xlsx") as writer:
    df_kpi.to_excel(writer, sheet_name="Summary_KPI", index=False)
    df_strategy.to_excel(writer, sheet_name="Strategy_Progress", index=False)
    df_funnel.to_excel(writer, sheet_name="Funnel_Data", index=False)
    df_partner.to_excel(writer, sheet_name="Partner_Eco", index=False)
    df_cost.to_excel(writer, sheet_name="Cost_Pie", index=False)
    df_dev.to_excel(writer, sheet_name="Dev_Resource", index=False)

print("✅ 'kb_data_v2.xlsx' (액션 포함) 파일 생성 완료!")
