import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import os

# --- 설정 및 데이터 로드 ---
st.set_page_config(layout="wide", page_title="KB Digital Command Center Pro")

@st.cache_data
def load_data():
    file_name = str(__import__('pathlib').Path(__file__).resolve().parent / 'kb_data_v2.xlsx')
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

# --- 핵심 로직: 진척율 기반 상태 진단 ---
def analyze_pacing(target, actual, current_month):
    # 경과 시간 비율 (예: 6월이면 50% 지남)
    time_progress = current_month / 12.0
    # 목표 달성률
    achievement_rate = actual / target if target else 0
    
    # Pacing Index (시간 대비 달성도) - 1.0이 정속 주행
    if time_progress == 0: return 0, 0 # 0월 예외처리
    pacing_index = achievement_rate / time_progress
    
    return achievement_rate * 100, pacing_index * 100

# --- UI 메인 ---
st.title("🚀 KB손해보험 Intelligent Command Center")
st.caption("기존 엑셀 기반 시안 · KPI Board의 추가 작업본. 원자료 값과 시뮬레이션은 실제 운영 실적과 구분합니다.")
st.markdown("**목표 대비 진척율 분석 및 자동 의사결정 지원 시스템**")

# 사이드바: 시뮬레이션 컨트롤
with st.sidebar:
    st.header("🎮 Simulation Control")
    current_month = st.slider("현재 시점 설정 (월)", 1, 12, 9) # 기본값 9월
    st.info(f"현재 **{current_month}월** 기준으로 진척도를 분석합니다.\n(경과율: {current_month/12:.1%})")
    
    st.markdown("---")
    st.markdown("**Legend (Pacing Index)**")
    st.markdown("🟢 **>95%**: 순항 (On-Track)")
    st.markdown("🟡 **80~95%**: 주의 (Warning)")
    st.markdown("🔴 **<80%**: 위험 (Critical)")

data = load_data()
if data is None:
    st.error("데이터 파일(kb_data_v2.xlsx)을 먼저 생성해주세요.")
    st.stop()

# 탭 구성
tab1, tab2, tab3 = st.tabs(["📊 KPI 진척 및 액션 제언", "⚙️ IT 자원 관리 및 통제", "📈 전략 및 성장 지표"])

# --- Tab 1: KPI 진척 및 액션 제언 ---
with tab1:
    st.header(f"1. 전사 핵심 KPI 달성 현황 ({current_month}월 누적)")
    
    df_kpi = data['kpi']
    
    # KPI 카드 반복 생성
    for i, row in df_kpi.iterrows():
        achieve_rate, pacing = analyze_pacing(row['Target'], row['Actual'], current_month)
        
        # 상태 결정
        if pacing >= 95:
            color = "green"
            status_icon = "🟢"
            status_msg = "순항 중"
        elif pacing >= 80:
            color = "orange"
            status_icon = "🟡"
            status_msg = "진척 지연"
        else:
            color = "red"
            status_icon = "🔴"
            status_msg = "달성 위험"

        with st.container():
            col_main, col_chart, col_action = st.columns([1.5, 1, 2.5])
            
            # 1. 수치 보여주기
            with col_main:
                st.subheader(f"{row['Name']}")
                st.metric(
                    label="현재 실적 / 연간 목표",
                    value=f"{row['Actual']:,} / {row['Target']:,} {row['Unit']}",
                    delta=f"{achieve_rate:.1f}% 달성 ({status_msg})"
                )
            
            # 2. 게이지 차트 (Pacing Index)
            with col_chart:
                fig = go.Figure(go.Indicator(
                    mode = "gauge+number",
                    value = pacing,
                    title = {'text': "Pacing Index"},
                    gauge = {
                        'axis': {'range': [None, 120]},
                        'bar': {'color': color},
                        'steps': [
                            {'range': [0, 80], 'color': "mistyrose"},
                            {'range': [80, 95], 'color': "lightyellow"}],
                        'threshold': {
                            'line': {'color': "black", 'width': 4},
                            'thickness': 0.75,
                            'value': 100}
                    }
                ))
                fig.update_layout(height=150, margin=dict(l=10,r=10,t=30,b=10))
                st.plotly_chart(fig, use_container_width=True)
            
            # 3. 인텔리전트 액션 (문제 발생 시에만 노출)
            with col_action:
                st.markdown("#### 💡 Action Required")
                if pacing < 95:
                    st.error(f"**[경영계획 기반 조치사항]**\n\n{row['Action_Warning']}")
                else:
                    st.success("특이사항 없습니다. 현재 전략을 유지하십시오.")
            
            st.divider()

# --- Tab 2: IT 자원 관리 및 통제 ---
with tab2:
    st.header("2. 개발자원 총량제 모니터링 및 통제")
    st.info("각 본부별 개발 자원(M/M) 한도 대비 사용량을 실시간 통제합니다. [cite: 339]")
    
    df_dev = data['dev']
    df_dev['사용율'] = df_dev['Usage'] / df_dev['Limit'] * 100
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        # 막대 그래프
        fig_bar = px.bar(df_dev, x='Division', y=['Limit', 'Usage'], 
                         barmode='group', title='본부별 개발 리소스 현황 (Man-Month)',
                         color_discrete_map={'Limit': 'lightgray', 'Usage': '#1f77b4'})
        st.plotly_chart(fig_bar, use_container_width=True)
        
    with col2:
        # 위험 부서 경고 패널
        st.subheader("🚨 리소스 초과 부서 긴급 조치")
        critical_depts = df_dev[df_dev['사용율'] > 90]
        
        if not critical_depts.empty:
            for i, row in critical_depts.iterrows():
                with st.expander(f"⚠️ {row['Division']} (사용율: {row['사용율']:.1f}%) - 조치 필요", expanded=True):
                    st.write(f"**한도:** {row['Limit']} / **사용:** {row['Usage']}")
                    st.error(f"**[실행 지침]** {row['Action_Critical']}")
        else:
            st.success("모든 본부가 총량 한도 내에서 운영 중입니다.")

# --- Tab 3: 전략 및 성장 지표 ---
with tab3:
    st.header("3. 전략 과제 및 미래 성장")
    
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("전략 과제 진행률")
        df_str = data['strategy']
        # 목표선(Time Pacing) 추가
        target_line = (current_month / 12) * 100
        
        fig_bar = go.Figure()
        fig_bar.add_trace(go.Bar(x=df_str['Strategy'], y=df_str['Progress'], name='실제 진행률'))
        fig_bar.add_trace(go.Scatter(x=df_str['Strategy'], y=[target_line]*4, mode='lines', name='목표 진척선(Time)', line=dict(color='red', dash='dash')))
        
        st.plotly_chart(fig_bar, use_container_width=True)
        st.caption("빨간 점선은 현재 시점(월)에서의 목표 진척 라인입니다. 막대가 점선보다 낮으면 지연입니다.")

    with col2:
        st.subheader("고객 팩토리 퍼널")
        df_fun = data['funnel']
        fig_fun = px.funnel(df_fun, x='Conversion_Rate', y='Stage', title='Scenario Conversion Rate')
        st.plotly_chart(fig_fun, use_container_width=True)

st.markdown("---")
st.caption(f"System Status: Online | Reporting Month: {current_month} | Source: KB Insurance 2020 Plan")
