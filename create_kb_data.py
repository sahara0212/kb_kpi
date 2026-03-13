import pandas as pd

# 1. Summary KPI
df_kpi = pd.DataFrame({
    "ID": ["cost_saving", "work_diet", "mobile_sales", "platform_biz"],
    "Name": ["극단적 비용절감", "Work-Diet", "모바일 매출 비중", "플랫폼 제휴 발굴"],
    "Target": [15, 100000, 5, 12],
    "Actual": [11.2, 67000, 3.8, 14],
    "Unit": ["억원", "시간", "%", "건"],
    "Desc": ["전산비 및 Paperless 절감", "RPA/마이워크 기반 업무 절감", "모바일 활용 매출 비중", "스타트업/ICT 제휴 발굴"]
})

# 2. Strategy Progress
df_strategy = pd.DataFrame({
    "Strategy": ["미래아키텍처 구축", "비용절감/조직최적화", "전통채널 디지털무장", "책임경영체계"],
    "Progress": [75, 88, 60, 92]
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

# 6. Dev Resource
df_dev = pd.DataFrame({
    "Division": ["장기보상", "자동차보상", "마케팅", "GA영업", "법인영업"],
    "Limit": [100, 120, 80, 90, 60],
    "Usage": [85, 110, 95, 40, 55]
})

# 엑셀 파일로 저장
with pd.ExcelWriter("kb_data.xlsx") as writer:
    df_kpi.to_excel(writer, sheet_name="Summary_KPI", index=False)
    df_strategy.to_excel(writer, sheet_name="Strategy_Progress", index=False)
    df_funnel.to_excel(writer, sheet_name="Funnel_Data", index=False)
    df_partner.to_excel(writer, sheet_name="Partner_Eco", index=False)
    df_cost.to_excel(writer, sheet_name="Cost_Pie", index=False)
    df_dev.to_excel(writer, sheet_name="Dev_Resource", index=False)

print("✅ 'kb_data.xlsx' 파일이 성공적으로 생성되었습니다!")
