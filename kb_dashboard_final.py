import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import os

# --- 설정 및 데이터 로드 ---
st.set_page_config(layout="wide", page_title="KB Digital Command Center Final")

@st.cache_data
def load_data():
    file_name = 'kb_data_v2.xlsx'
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

# --- 핵심 로직 1: 진척율 분석 ---
def analyze_pacing(target, actual, current_month):
    time_progress = current_month / 12.0
    if time_progress == 0: return 0, 0
    achievement_rate = actual / target
    pacing_index = achievement_rate / time_progress
    return achievement_rate * 100, pacing_index * 100

# --- 핵심 로직 2: 컨설턴트 인사이트 자동 생성 (Rule-Based) ---
def generate_consultant_insight(current_month, df_strategy, df_funnel):
    # 1. 전략 진척도 분석
    lagging_strategy = df_strategy.loc[df_strategy['Progress'].idxmin()]
    avg_progress = df_strategy['Progress'].mean()
    target_line = (current_month / 12) * 100
    
    # 2. 퍼널 분석 (병목 구간 찾기)
    # 전환율이 가장 낮은 단계 찾기
    bottleneck_stage = df_funnel.loc[df_funnel['Conversion_Rate'].idxmin()]
    
    # 3. 인사이트 메시지 조합 (컨설팅 톤앤매너)
    insight = f"""
    **1. Strategic Alignment (전략 정합성):**
    현재 전사 전략 과제의 평균 진척율은 **{avg_progress:.1f}%**입니다. 
    특히 **'{lagging_strategy['Strategy']}'** 영역이 목표 진척선({target_line:.1f}%) 대비 지연되고 있습니다. 
    단기적 성과보다는 레거시 시스템과의 통합 이슈가 원인으로 파악되므로, **IT/현업 간의 협의체(CoE) 가동 빈도를 주 1회로 상향**할 것을 권고합니다.

    **2. Growth Engine (성장 동력):**
    '고객 팩토리' 퍼널 분석 결과, **'{bottleneck_stage['Stage']}'** 단계의 전환율({bottleneck_stage['Conversion_Rate']}%)이 병목(Bottleneck)으로 작용하고 있습니다.
    후행 단계의 전환율은 우수하므로, 상품 경쟁력보다는 **초기 타겟팅 및 UI/UX의 접근성 문제**일 가능성이 높습니다.
    
    **💡 CEO Action:**
    이번 달은 비용 효율화보다는 **'{lagging_strategy['Strategy']}'의 정상화**와 **'{bottleneck_stage['Stage']}' 단계의 이탈 방지**에 리소스를 집중하는 **'Targeted Correction'** 전략이 필요합니다.
    """
    return insight

# --- UI 메인 ---
st.title("🚀 KB손해보험 Intelligent Command Center")
st.markdown("**Management Insight & Actionable Dashboard**")

# 사이드바
with st.sidebar:
    st.header("🎮 Simulation Control")
    current_month = st.slider("Reporting Month (월)", 1, 12, 9)
    st.info(f"Report Date: 2020년 {current_month}월 말일 기준")
    st.divider()
    st.caption("Powered by Strategy Consulting Logic")

data = load_data()
if data is None:
    st.error("'kb_data_v2.xlsx' 파일이 없습니다. 데이터 생성 코드를 먼저 실행하세요.")
    st.stop()

# 탭 구성
tab1, tab2, tab3 = st.tabs(["📊 KPI & Actions", "⚙️ Resource Governance", "🧠 Strategy & Growth Insight"])

# --- Tab 1: KPI ---
with tab1:
    st.header(f"1. Key Performance Indicators ({current_month}월 누적)")
    df_kpi = data['kpi']
    for i, row in df_kpi.iterrows():
        achieve_rate, pacing = analyze_pacing(row['Target'], row['Actual'], current_month)
        if pacing >= 95: color, icon = "green", "🟢"
        elif pacing >= 80: color, icon = "orange", "🟡"
        else: color, icon = "red", "🔴"
        
        with st.container():
            c1, c2, c3 = st.columns([1.5, 1, 2.5])
            with c1:
                st.subheader(row['Name'])
                st.metric("실적 / 목표", f"{row['Actual']:,} / {row['Target']:,} {row['Unit']}", f"{achieve_rate:.1f}% 달성")
            with c2:
                fig = go.Figure(go.Indicator(mode="gauge+number", value=pacing, title={'text': "Pacing Index"},
                                             gauge={'axis': {'range': [None, 120]}, 'bar': {'color': color}, 'threshold': {'line': {'color': "black", 'width': 4}, 'thickness': 0.75, 'value': 100}}))
                fig.update_layout(height=130, margin=dict(l=20,r=20,t=30,b=20))
                st.plotly_chart(fig, use_container_width=True)
            with c3:
                st.markdown("**💡 Action Required**")
                if pacing < 95: st.error(row['Action_Warning'])
                else: st.success("전략 방향대로 순항 중입니다.")
            st.divider()

# --- Tab 2: Resource ---
with tab2:
    st.header("2. IT Resource Governance")
    df_dev = data['dev']
    df_dev['Rate'] = df_dev['Usage'] / df_dev['Limit'] * 100
    
    c1, c2 = st.columns([2, 1])
    with c1:
        fig = px.bar(df_dev, x='Division', y=['Limit', 'Usage'], barmode='group', title='개발 총량제 운영 현황', color_discrete_sequence=['#e0e0e0', '#1f77b4'])
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        st.subheader("🚨 Risk Alert")
        risk = df_dev[df_dev['Rate'] > 90]
        if not risk.empty:
            for _, r in risk.iterrows():
                st.error(f"**{r['Division']}** ({r['Rate']:.1f}%)\n\n{r['Action_Critical']}")
        else: st.success("Resource 운영 안정적")

# --- Tab 3: Strategy & Growth (Major Update) ---
with tab3:
    st.header("3. Strategic Intelligence & Growth Indicators")
    
    # 1. 컨설턴트 인사이트 섹션 (가장 중요)
    st.markdown("""
        <div style="background-color:#f0f2f6;padding:20px;border-radius:10px;border-left:5px solid #ff4b4b;">
            <h3 style="color:#31333F;margin-top:0;">🕵️‍♂️ Consultant's Executive Note</h3>
            <p style="font-size:16px;">데이터 기반의 경영 관리 관점 해석입니다.</p>
        </div>
        """, unsafe_allow_html=True)
    
    # 인사이트 자동 생성
    insight_text = generate_consultant_insight(current_month, data['strategy'], data['funnel'])
    st.info(insight_text)
    
    st.divider()
    
    # 2. 차트 영역
    c1, c2 = st.columns(2)
    
    with c1:
        st.subheader("📈 전략 과제 진척도 (Strategy Pacing)")
        df_str = data['strategy']
        target_line = (current_month / 12) * 100
        
        fig = go.Figure()
        fig.add_trace(go.Bar(x=df_str['Strategy'], y=df_str['Progress'], name='실적', marker_color='#2c3e50'))
        fig.add_trace(go.Scatter(x=df_str['Strategy'], y=[target_line]*len(df_str), mode='lines', name='Time-Pacing (목표선)', line=dict(color='#e74c3c', width=3, dash='dot')))
        st.plotly_chart(fig, use_container_width=True)
        st.caption("붉은 점선은 '시간 경과에 따른 이론적 목표치'입니다. 막대가 점선 아래면 '지연'입니다.")

    with c2:
        st.subheader("🌪️ 고객 팩토리 퍼널 (Growth Funnel)")
        df_fun = data['funnel']
        fig = px.funnel(df_fun, x='Conversion_Rate', y='Stage', title='Scenario Conversion Efficiency')
        st.plotly_chart(fig, use_container_width=True)
        st.caption("전환율이 급격히 떨어지는 구간(Bottleneck)이 우리가 해결해야 할 '진짜 문제'입니다.")

st.markdown("---")
st.caption(f"KB Insurance Digital Command Center | Ver 3.0 Final | Month: {current_month}")
