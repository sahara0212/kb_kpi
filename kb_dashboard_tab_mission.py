import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import os

# --- 설정 및 데이터 로드 ---
st.set_page_config(layout="wide", page_title="KB Command Center : Tabbed Mission")

# 스타일 커스텀 (미션 카드 디자인)
st.markdown("""
    <style>
    .mission-card {
        background-color: #fff5f5;
        border: 1px solid #ffcdd2;
        border-left: 5px solid #d32f2f;
        padding: 15px;
        border-radius: 5px;
        margin-bottom: 10px;
    }
    .insight-section {
        background-color: #e3f2fd;
        padding: 20px;
        border-radius: 10px;
        border-left: 5px solid #1976d2;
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

def generate_consultant_insight(current_month, df_strategy, df_funnel):
    lagging = df_strategy.loc[df_strategy['Progress'].idxmin()]
    target_line = (current_month / 12) * 100
    bottleneck = df_funnel.loc[df_funnel['Conversion_Rate'].idxmin()]
    
    return f"""
    **1. Strategic Gap:** 현재 **'{lagging['Strategy']}'** 과제가 목표선({target_line:.1f}%) 대비 가장 지연되고 있습니다.<br>
    **2. Growth Bottleneck:** 고객 팩토리 퍼널 중 **'{bottleneck['Stage']}'** 단계의 전환율({bottleneck['Conversion_Rate']}%) 개선이 시급합니다.<br>
    **💡 CEO Action:** 이번 달 리소스 배정 1순위는 비용 절감이 아닌 **'{bottleneck['Stage']}' 이탈 방지**여야 합니다.
    """

# --- UI 메인 ---
st.title("🚀 Dream Insre. Intelligent Command Center")
st.markdown("**Performance Monitoring & Mission Allocation System**")

# 사이드바
with st.sidebar:
    st.header("🎮 Control Panel")
    current_month = st.slider("Reporting Month (월)", 1, 12, 9)
    st.divider()
    
    data = load_data()
    if data:
        all_depts = set(data['kpi']['Owner'].unique()) | set(data['dev']['Owner'].unique())
        selected_dept = st.selectbox("부서 필터 (Department Filter)", ["전체 보기"] + list(all_depts))
    else:
        st.error("'kb_data_v3.xlsx' 파일이 없습니다.")
        st.stop()

# 탭 구성 (미션 탭을 맨 앞에 배치)
tab1, tab2, tab3, tab4 = st.tabs(["🎯 CEO's Mission", "📊 KPI & Actions", "⚙️ Resource Governance", "🧠 Strategy & Insight"])

# --- Tab 1: CEO's Mission Board (신설) ---
with tab1:
    st.header(f"📢 CEO's Direct Order (긴급 지시사항)")
    st.info(f"현재 경고등(Red/Yellow)이 켜진 항목에 대해 **{selected_dept}**에 할당된 미션입니다.")
    
    missions_found = False
    
    col_kpi, col_res = st.columns(2)
    
    with col_kpi:
        st.subheader("📉 KPI 미달 과제")
        for i, row in data['kpi'].iterrows():
            if selected_dept != "전체 보기" and selected_dept not in row['Owner']: continue
            
            _, pacing = analyze_pacing(row['Target'], row['Actual'], current_month)
            if pacing < 95:
                missions_found = True
                st.markdown(f"""
                <div class="mission-card">
                    <h4 style="margin:0; color:#b71c1c;">수신: {row['Owner']}</h4>
                    <p style="margin:5px 0;"><b>이슈:</b> {row['Name']} (달성도 {pacing:.0f}%)</p>
                    <p style="background:#fff; padding:5px; border-radius:3px;"><b>👉 미션: {row['Mission_Critical']}</b></p>
                </div>
                """, unsafe_allow_html=True)

    with col_res:
        st.subheader("🔥 리소스 초과 과제")
        for i, row in data['dev'].iterrows():
            if selected_dept != "전체 보기" and selected_dept not in row['Owner']: continue
            
            usage_rate = row['Usage'] / row['Limit'] * 100
            if usage_rate > 90:
                missions_found = True
                st.markdown(f"""
                <div class="mission-card">
                    <h4 style="margin:0; color:#b71c1c;">수신: {row['Owner']}</h4>
                    <p style="margin:5px 0;"><b>이슈:</b> {row['Division']} 개발총량 초과 ({usage_rate:.0f}%)</p>
                    <p style="background:#fff; padding:5px; border-radius:3px;"><b>👉 미션: {row['Mission_Critical']}</b></p>
                </div>
                """, unsafe_allow_html=True)
                
    if not missions_found:
        st.success(f"✅ 현재 '{selected_dept}'에 할당된 긴급 미션이 없습니다. 모든 지표가 정상 범위입니다.")

# --- Tab 2: KPI & Actions (기존) ---
with tab2:
    st.header(f"전사 핵심 KPI 현황 ({current_month}월 누적)")
    df_kpi = data['kpi']
    
    for i, row in df_kpi.iterrows():
        achieve, pacing = analyze_pacing(row['Target'], row['Actual'], current_month)
        if pacing >= 95: color = "green"
        elif pacing >= 80: color = "orange"
        else: color = "red"
        
        c1, c2, c3 = st.columns([1.5, 1, 2])
        with c1:
            st.markdown(f"### {row['Name']}")
            st.metric("실적 / 목표", f"{row['Actual']:,} / {row['Target']:,} {row['Unit']}", f"{achieve:.1f}% (Pacing: {pacing:.0f}%)")
        with c2:
            fig = go.Figure(go.Indicator(mode="gauge+number", value=pacing, title={'text': "Pacing Index"}, gauge={'axis': {'range': [None, 120]}, 'bar': {'color': color}}))
            fig.update_layout(height=120, margin=dict(t=30,b=10,l=20,r=20))
            st.plotly_chart(fig, use_container_width=True)
        with c3:
            st.markdown("**담당 부서 및 상태**")
            st.write(f"**Owner:** {row['Owner']}")
            if pacing < 95:
                st.error(f"**Action:** {row['Mission_Critical']}")
            else:
                st.success("정상 추진 중")
        st.divider()

# --- Tab 3: Resource Governance (기존) ---
with tab3:
    st.header("개발자원 총량 관리제")
    df_dev = data['dev']
    
    c1, c2 = st.columns([2, 1])
    with c1:
        fig = px.bar(df_dev, x='Division', y=['Limit', 'Usage'], barmode='group', title="본부별 M/M 현황", color_discrete_sequence=['#e0e0e0', '#1565c0'])
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        st.subheader("⚠️ 초과 부서 현황")
        risk = df_dev[df_dev['Usage'] > df_dev['Limit'] * 0.9]
        if not risk.empty:
            for _, r in risk.iterrows():
                u_rate = r['Usage']/r['Limit']*100
                st.error(f"**{r['Division']}** ({u_rate:.1f}%)\n\n담당: {r['Owner']}")
        else:
            st.success("전 본부 한도 내 운영 중")

# --- Tab 4: Strategy & Insight (기존) ---
with tab4:
    st.header("전략 인사이트 & 성장 지표")
    
    # 컨설턴트 인사이트 박스
    insight_text = generate_consultant_insight(current_month, data['strategy'], data['funnel'])
    st.markdown(f"""
    <div class="insight-section">
        <h3 style="margin-top:0; color:#0d47a1;">🕵️‍♂️ Consultant's Executive Note</h3>
        <p style="font-size:16px;">{insight_text}</p>
    </div>
    <br>
    """, unsafe_allow_html=True)
    
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("전략 과제 진척도")
        target_line = (current_month / 12) * 100
        df_str = data['strategy']
        fig = go.Figure()
        fig.add_trace(go.Bar(x=df_str['Strategy'], y=df_str['Progress'], name='실적', marker_color='#455a64'))
        fig.add_trace(go.Scatter(x=df_str['Strategy'], y=[target_line]*len(df_str), mode='lines', name='목표선', line=dict(color='red', dash='dot')))
        st.plotly_chart(fig, use_container_width=True)
        
    with c2:
        st.subheader("고객 팩토리 퍼널")
        df_fun = data['funnel']
        fig = px.funnel(df_fun, x='Conversion_Rate', y='Stage', title="단계별 전환율")
        st.plotly_chart(fig, use_container_width=True)

st.markdown("---")
st.caption("KB Insurance Digital Command Center | Tabbed Mission Edition")
