import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import os

# --- 설정 및 데이터 로드 ---
st.set_page_config(layout="wide", page_title="KB Integrated Command Center")

# 스타일 커스텀 (헤더 폰트, 박스 디자인 등)
st.markdown("""
    <style>
    .mission-box {
        background-color: #fff1f0;
        border-left: 5px solid #ff4b4b;
        padding: 15px;
        border-radius: 5px;
        margin-bottom: 10px;
        box-shadow: 1px 1px 3px rgba(0,0,0,0.1);
    }
    .insight-box {
        background-color: #f0f8ff;
        border-left: 5px solid #2196f3;
        padding: 15px;
        border-radius: 5px;
        margin-bottom: 10px;
        box-shadow: 1px 1px 3px rgba(0,0,0,0.1);
    }
    .metric-card {
        background-color: white;
        border: 1px solid #e0e0e0;
        padding: 10px;
        border-radius: 5px;
        text-align: center;
    }
    </style>
""", unsafe_allow_html=True)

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

def generate_insight(current_month, df_str, df_fun, selected_dept):
    # 전략 지연 분석
    lagging = df_str.loc[df_str['Progress'].idxmin()]
    target_line = (current_month / 12) * 100
    
    # 퍼널 병목 분석
    bottleneck = df_fun.loc[df_fun['Conversion_Rate'].idxmin()]
    
    insight_html = f"""
    <div class="insight-box">
        <h4 style="margin-top:0; color:#0d47a1;">🧠 Decision Intelligence (전략 인사이트)</h4>
        <p><b>1. Strategy Gap Analysis:</b><br>
        현재 <b>'{lagging['Strategy']}'</b> 과제가 목표 진척선({target_line:.1f}%) 대비 가장 지연되고 있습니다. 
        단기 성과보다는 인프라/프로세스 이슈가 원인일 가능성이 높습니다.</p>
        
        <p><b>2. Growth Bottleneck:</b><br>
        고객 팩토리 퍼널에서 <b>'{bottleneck['Stage']}'</b> 단계의 전환율({bottleneck['Conversion_Rate']}%)이 급감하는 병목 구간입니다.
        이탈 방지를 위한 타겟 마케팅 및 UI 개선이 시급합니다.</p>
        
        <p><b>💡 CEO Recommendation:</b><br>
        비용 절감 압박보다는 <b>'{bottleneck['Stage']}' 단계의 정상화</b>에 리소스를 집중하십시오.</p>
    </div>
    """
    return insight_html

# --- UI Layout Starts ---

st.title("🎛️ KB Insurance Integrated Command Center")
st.markdown("**Real-time Mission Allocation & Strategic Decision Support System**")

# 사이드바 설정
with st.sidebar:
    st.header("🎮 Control Tower")
    current_month = st.slider("Reporting Month (월)", 1, 12, 9)
    st.caption(f"기준일: 2020년 {current_month}월 말")
    st.divider()
    
    data = load_data()
    if data:
        all_depts = set(data['kpi']['Owner'].unique()) | set(data['dev']['Owner'].unique())
        selected_dept = st.selectbox("부서 필터 (Department View)", ["전체 보기"] + list(all_depts))
    else:
        st.error("데이터 파일 없음")
        st.stop()

# --- Main Dashboard Grid ---

# [Section 1] 통합 상황판 (Mission & Insight)
st.subheader("1. Situation Room (긴급 미션 & 의사결정 지원)")

col_mission, col_insight = st.columns([1, 1])

# Left Column: CEO's Direct Order (Mission)
with col_mission:
    st.markdown("### 📢 CEO's Direct Order")
    
    missions_found = False
    
    # 1) KPI 기반 미션 추출
    for i, row in data['kpi'].iterrows():
        # 필터 적용
        if selected_dept != "전체 보기" and selected_dept not in row['Owner']: continue
        
        _, pacing = analyze_pacing(row['Target'], row['Actual'], current_month)
        if pacing < 95:
            missions_found = True
            st.markdown(f"""
            <div class="mission-box">
                <strong style="color:#d32f2f;">🚨 [지시] 수신: {row['Owner']}</strong><br>
                <span style="font-size:14px; color:#555;">이슈: {row['Name']} (달성도 {pacing:.0f}%)</span><br>
                <div style="margin-top:8px; font-weight:bold;">👉 미션: {row['Mission_Critical']}</div>
            </div>
            """, unsafe_allow_html=True)
            
    # 2) 리소스 기반 미션 추출
    for i, row in data['dev'].iterrows():
        if selected_dept != "전체 보기" and selected_dept not in row['Owner']: continue
        
        usage_rate = row['Usage'] / row['Limit'] * 100
        if usage_rate > 90:
            missions_found = True
            st.markdown(f"""
            <div class="mission-box">
                <strong style="color:#d32f2f;">🚨 [지시] 수신: {row['Owner']}</strong><br>
                <span style="font-size:14px; color:#555;">이슈: 개발리소스 초과 ({usage_rate:.1f}%)</span><br>
                <div style="margin-top:8px; font-weight:bold;">👉 미션: {row['Mission_Critical']}</div>
            </div>
            """, unsafe_allow_html=True)

    if not missions_found:
        st.success(f"✅ '{selected_dept}' 대상 긴급 지시사항이 없습니다. 정상 운영 중입니다.")

# Right Column: Consultant's Insight
with col_insight:
    st.markdown("### 🧠 Consultant's Insight")
    insight_html = generate_insight(current_month, data['strategy'], data['funnel'], selected_dept)
    st.markdown(insight_html, unsafe_allow_html=True)
    
    # 추가 미니 차트 (전략 달성도 요약)
    df_str = data['strategy']
    target_line = (current_month / 12) * 100
    avg_prog = df_str['Progress'].mean()
    
    fig_mini = go.Figure(go.Indicator(
        mode = "number+gauge+delta",
        value = avg_prog,
        domain = {'x': [0, 1], 'y': [0, 1]},
        title = {'text': "전사 전략 과제 평균 진척율"},
        delta = {'reference': target_line, 'position': "top"},
        gauge = {
            'axis': {'range': [None, 100]},
            'bar': {'color': "#2196f3"},
            'threshold': {'line': {'color': "red", 'width': 4}, 'thickness': 0.75, 'value': target_line}
        }
    ))
    fig_mini.update_layout(height=120, margin=dict(t=30, b=10, l=20, r=20))
    st.plotly_chart(fig_mini, use_container_width=True)


st.divider()

# [Section 2] Detail Analytics (Tabs)
st.subheader("2. Detail Analytics (세부 지표 분석)")

tab1, tab2, tab3 = st.tabs(["📊 KPI Performance", "🛡️ Resource Governance", "🌪️ Growth Funnel"])

with tab1:
    # KPI Grid Layout
    df_kpi = data['kpi']
    cols = st.columns(4)
    for i, row in df_kpi.iterrows():
        achieve, pacing = analyze_pacing(row['Target'], row['Actual'], current_month)
        color = "green" if pacing >= 95 else ("orange" if pacing >= 80 else "red")
        
        with cols[i]:
            st.markdown(f"""
            <div class="metric-card" style="border-top: 3px solid {color};">
                <div style="font-weight:bold;">{row['Name']}</div>
                <div style="font-size:20px; margin:5px 0;">{row['Actual']:,} <span style="font-size:12px;">/ {row['Target']:,}</span></div>
                <div style="font-size:12px; color:{color};">Pacing: {pacing:.0f}%</div>
                <div style="font-size:10px; color:#666; margin-top:5px;">{row['Owner']}</div>
            </div>
            """, unsafe_allow_html=True)

with tab2:
    c1, c2 = st.columns([2, 1])
    with c1:
        df_dev = data['dev']
        fig = px.bar(df_dev, x='Division', y=['Limit', 'Usage'], barmode='group', title="본부별 개발 리소스 (M/M)", height=300)
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        st.markdown("**🚨 리소스 초과 부서**")
        risk = df_dev[df_dev['Usage'] > df_dev['Limit'] * 0.9]
        if not risk.empty:
            for _, r in risk.iterrows():
                usage_p = r['Usage']/r['Limit']*100
                st.error(f"{r['Division']}: {usage_p:.1f}%")
        else:
            st.success("Resource Stable")

with tab3:
    c1, c2 = st.columns(2)
    with c1:
        df_fun = data['funnel']
        fig = px.funnel(df_fun, x='Conversion_Rate', y='Stage', title="고객 팩토리 전환율 퍼널")
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        st.info("**💡 Funnel Insight**")
        st.write("초기 단계인 '고객니즈탐색'과 '상품추천' 사이의 전환율(12% -> 25%) 개선이 시급합니다. 타겟 마케팅 정확도를 높여야 합니다.")

st.markdown("---")
st.caption("KB Insurance 2020 Digital Command Center | Integrated View Mode")
