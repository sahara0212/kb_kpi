import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import os

# --- 설정 및 데이터 로드 ---
st.set_page_config(layout="wide", page_title="KB Digital Command Center : Mission Edition")

@st.cache_data
def load_data():
    file_name = 'kb_data_v3.xlsx'
    if not os.path.exists(file_name):
        return None
    xls = pd.ExcelFile(file_name)
    data = {
        "kpi": pd.read_excel(xls, "Summary_KPI"),
        "strategy": pd.read_excel(xls, "Strategy_Progress"),
        "funnel": pd.read_excel(xls, "Funnel_Data"),
        "partner": pd.read_excel(xls, "Partner_Eco"),
        "cost": pd.read_excel(xls, "Cost_Pie"),
        "dev": pd.read_excel(xls, "Dev_Resource")
    }
    return data

def analyze_pacing(target, actual, current_month):
    time_progress = current_month / 12.0
    if time_progress == 0: return 0, 0
    achievement_rate = actual / target
    pacing_index = achievement_rate / time_progress
    return achievement_rate * 100, pacing_index * 100

# --- UI 메인 ---
st.title("🎖️ KB손해보험 Action Command Center")
st.markdown("**부서별 실적 모니터링 및 미션 할당 시스템**")

# 사이드바
with st.sidebar:
    st.header("🎮 Control Panel")
    current_month = st.slider("Reporting Month (월)", 1, 12, 9)
    st.divider()
    
    # 부서 필터 기능 추가
    st.subheader("🔍 부서별 미션 조회")
    data = load_data()
    if data:
        # 모든 부서 리스트 추출
        all_depts = set(data['kpi']['Owner'].unique()) | set(data['funnel']['Owner'].unique()) | set(data['dev']['Owner'].unique())
        selected_dept = st.selectbox("확인할 부서를 선택하세요", ["전체 보기"] + list(all_depts))
    else:
        selected_dept = "전체 보기"

if data is None:
    st.error("'kb_data_v3.xlsx' 파일이 없습니다. 생성 코드를 먼저 실행하세요.")
    st.stop()

# --- Section 1: CEO's Direct Order (Mission Dispatch) ---
# 빨간불이 들어온 항목만 모아서 최상단에 "지시사항"으로 띄웁니다.
st.header("1. 📢 CEO's Direct Order (긴급 지시사항)")

urgent_missions = []

# 1) KPI 체크
for i, row in data['kpi'].iterrows():
    _, pacing = analyze_pacing(row['Target'], row['Actual'], current_month)
    if pacing < 95: # 지연 발생 시
        urgent_missions.append({
            "Type": "KPI 미달",
            "Item": row['Name'],
            "Owner": row['Owner'],
            "Mission": row['Mission_Critical'],
            "Score": pacing
        })

# 2) 개발리소스 체크
for i, row in data['dev'].iterrows():
    usage_rate = row['Usage'] / row['Limit'] * 100
    if usage_rate > 90: # 초과 위험 시
        urgent_missions.append({
            "Type": "리소스 초과",
            "Item": f"{row['Division']} 개발총량",
            "Owner": row['Owner'],
            "Mission": row['Mission_Critical'],
            "Score": usage_rate
        })

# 미션 카드 출력
if urgent_missions:
    # 필터링 적용
    filtered_missions = [m for m in urgent_missions if selected_dept == "전체 보기" or selected_dept in m['Owner']]
    
    if filtered_missions:
        for mission in filtered_missions:
            with st.container():
                # 스타일링된 박스 생성
                box_color = "#ffdddd" if mission['Type'] == "KPI 미달" else "#fff4cc"
                st.markdown(f"""
                <div style="background-color:{box_color}; padding:15px; border-radius:10px; border-left:5px solid red; margin-bottom:10px;">
                    <h4 style="margin:0; color:#bf0000;">🚨 [지시] {mission['Owner']} 귀하</h4>
                    <p style="margin:5px 0 0 0; font-weight:bold;">대상: {mission['Item']} (현재 지표: {mission['Score']:.1f})</p>
                    <p style="margin:5px 0 0 0; font-size:16px;">👉 <b>미션: {mission['Mission']}</b></p>
                </div>
                """, unsafe_allow_html=True)
    else:
        st.info(f"'{selected_dept}'에 할당된 긴급 지시사항이 없습니다.")
else:
    st.success("현재 전사적으로 긴급 조치가 필요한 항목이 없습니다.")

st.divider()

# 탭 구성
tab1, tab2 = st.tabs(["📊 KPI 상세 분석", "🛡️ 개발자원 및 퍼널"])

# --- Tab 1: KPI 상세 ---
with tab1:
    st.subheader(f"전사 핵심 KPI ({current_month}월 누적)")
    df_kpi = data['kpi']
    
    # 필터링: 선택된 부서가 포함된 KPI만 보여주거나 전체 보여주기
    for i, row in df_kpi.iterrows():
        if selected_dept != "전체 보기" and selected_dept not in row['Owner']:
            continue
            
        achieve_rate, pacing = analyze_pacing(row['Target'], row['Actual'], current_month)
        if pacing >= 95: color = "green"
        elif pacing >= 80: color = "orange"
        else: color = "red"
        
        c1, c2, c3 = st.columns([2, 1, 2])
        with c1:
            st.markdown(f"**{row['Name']}**")
            st.caption(f"담당: {row['Owner']}")
            st.metric("실적/목표", f"{row['Actual']} / {row['Target']} {row['Unit']}", f"{achieve_rate:.1f}% 달성")
        with c2:
            fig = go.Figure(go.Indicator(mode="gauge+number", value=pacing, title={'text': "Pacing"}, gauge={'axis': {'range': [None, 120]}, 'bar': {'color': color}}))
            fig.update_layout(height=100, margin=dict(t=30,b=0,l=20,r=20))
            st.plotly_chart(fig, use_container_width=True)
        with c3:
            if pacing < 95:
                st.error(f"**Action:** {row['Mission_Critical']}")
            else:
                st.success("정상 추진 중")
        st.markdown("---")

# --- Tab 2: Resource & Funnel ---
with tab2:
    c1, c2 = st.columns(2)
    
    with c1:
        st.subheader("본부별 개발자원 현황")
        df_dev = data['dev']
        df_dev['Rate'] = df_dev['Usage'] / df_dev['Limit'] * 100
        fig = px.bar(df_dev, x='Division', y=['Limit', 'Usage'], title='개발 총량제 (M/M)', barmode='group')
        st.plotly_chart(fig, use_container_width=True)
        
    with c2:
        st.subheader("고객 팩토리 단계별 담당자")
        df_fun = data['funnel']
        st.dataframe(df_fun[['Stage', 'Owner', 'Conversion_Rate']].style.format({'Conversion_Rate': '{:.1f}%'}), use_container_width=True)
        
        # 병목 구간 담당자 호출
        worst_stage = df_fun.loc[df_fun['Conversion_Rate'].idxmin()]
        st.error(f"⚠️ **병목 구간 담당자 호출:**\n\n**{worst_stage['Owner']}**은(는) '{worst_stage['Stage']}' 단계의 전환율({worst_stage['Conversion_Rate']}%) 개선 대책을 수립하십시오.")

st.caption("Data Source: KB Insurance 2020 Business Plan [cite: 1, 101, 122]")
