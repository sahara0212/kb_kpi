import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import os

# 페이지 설정
st.set_page_config(layout="wide", page_title="KB Digital Command Center 2020")

# --- 데이터 로드 함수 (엑셀 연동) ---
@st.cache_data
def load_data():
    file_name = 'kb_data.xlsx'
    if not os.path.exists(file_name):
        return None
    
    # 각 시트별로 데이터 읽기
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

# --- UI 구성 ---
st.title("🖥️ KB손해보험 Digital Command Center")
st.markdown("**2020년 경영계획 기반 실시간 성과 모니터링 시스템 (Excel 연동)**")

data = load_data()

if data is None:
    st.error("⚠️ 'kb_data.xlsx' 파일이 없습니다. 먼저 데이터 생성 스크립트를 실행해주세요.")
    st.stop()

# 탭 구성
tab1, tab2, tab3, tab4 = st.tabs(["📊 Executive Summary", "🚀 Future Growth", "⚙️ Op. Excellence", "🛡️ IT Governance"])

# --- Tab 1: Executive Summary ---
with tab1:
    st.header("1. 2020년 핵심 KPI 달성 현황")
    
    # KPI 카드 렌더링
    df_kpi = data['kpi']
    cols = st.columns(4)
    
    for i, row in df_kpi.iterrows():
        with cols[i]:
            delta_val = row['Actual'] - row['Target']
            # 숫자가 클수록 포맷팅 다르게
            val_fmt = f"{row['Actual']:,}"
            delta_fmt = f"{delta_val:,.1f}" if abs(delta_val) < 100 else f"{delta_val:,.0f}"
            
            st.metric(label=row['Name'], value=f"{val_fmt} {row['Unit']}", 
                      delta=f"{delta_fmt} (목표 {row['Target']})")
            st.caption(row['Desc'])
    
    st.divider()
    
    # 전략 달성률 차트
    st.subheader("📈 전략 방향별 진행률 (Overall Progress)")
    df_str = data['strategy']
    fig = go.Figure(data=[go.Bar(x=df_str['Strategy'], y=df_str['Progress'], 
                                 marker_color=['#FFC107', '#4CAF50', '#2196F3', '#9C27B0'])])
    fig.update_layout(yaxis_range=[0, 100], title="4대 전략목표 달성률 (%)")
    st.plotly_chart(fig, use_container_width=True)

# --- Tab 2: Future Growth ---
with tab2:
    st.header("2. 고객 중심 미래 아키텍처 (Customer Factory)")
    col_left, col_right = st.columns([1, 1])
    
    with col_left:
        st.subheader("🧩 고객 여정별 전환율")
        df_fun = data['funnel']
        fig_funnel = px.funnel(df_fun, x='Conversion_Rate', y='Stage', title='Customer Journey Conversion')
        st.plotly_chart(fig_funnel, use_container_width=True)

    with col_right:
        st.subheader("🕸️ 디지털 생태계 파트너십")
        df_part = data['partner']
        fig_bubble = px.scatter(df_part, x="Type", y="Impact", size="Impact", color="Status", 
                                hover_name="Partner", size_max=60, title="Partnership Ecosystem Map")
        st.plotly_chart(fig_bubble, use_container_width=True)

# --- Tab 3: Operational Excellence ---
with tab3:
    st.header("3. 비용절감 및 조직 최적화")
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🤖 Work Diet 달성 현황")
        # KPI 데이터에서 work_diet 값 가져오기
        diet_row = df_kpi[df_kpi['ID'] == 'work_diet'].iloc[0]
        current_val = diet_row['Actual']
        target_val = diet_row['Target']
        
        fig_gauge = go.Figure(go.Indicator(
            mode = "gauge+number+delta",
            value = current_val,
            domain = {'x': [0, 1], 'y': [0, 1]},
            title = {'text': f"달성 시간 (목표 {target_val:,})"},
            delta = {'reference': target_val},
            gauge = {
                'axis': {'range': [None, target_val * 1.2]},
                'bar': {'color': "#2E7D32"},
                'threshold' : {'line': {'color': "red", 'width': 4}, 'thickness': 0.75, 'value': target_val}}))
        st.plotly_chart(fig_gauge, use_container_width=True)
        
    with col2:
        st.subheader("📄 비용 절감 구성 (Paperless 등)")
        df_cost = data['cost']
        fig_pie = px.pie(df_cost, values='Value', names='Label', title='절감액 구성 (단위: 억원)', hole=.3)
        st.plotly_chart(fig_pie, use_container_width=True)

# --- Tab 4: IT Governance ---
with tab4:
    st.header("4. 개발자원 총량 관리제")
    df_dev = data['dev']
    df_dev['사용율'] = df_dev['Usage'] / df_dev['Limit'] * 100
    
    fig_bar = px.bar(df_dev, x='Division', y=['Limit', 'Usage'], 
                     barmode='group', title='본부별 개발 리소스 (Man-Month)')
    st.plotly_chart(fig_bar, use_container_width=True)
    
    st.subheader("🚨 조기경보 시스템 (EWS)")
    cols = st.columns(len(df_dev))
    for i, row in df_dev.iterrows():
        with cols[i]:
            st.write(f"**{row['Division']}**")
            usage = row['사용율']
            if usage > 90:
                st.error(f"{usage:.1f}% (위험)")
            elif usage > 70:
                st.warning(f"{usage:.1f}% (주의)")
            else:
                st.success(f"{usage:.1f}% (안정)")

st.markdown("---")
st.caption("Powered by Miso+ MetaRich Intelligence Engine")
