import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px
import pdfplumber
import ollama
from io import StringIO
from ai_engine import generate_master_strategy, translate_to_sql, analyze_sentiment, interpret_data_results
from analytics import get_intelligence_report, get_churn_risk_data, get_geo_revenue, get_comparative_growth, get_financial_metrics, get_top_performing_products, execute_custom_query, get_customer_reviews

# Currency conversion rate (1 USD = 83 INR approximately)
USD_TO_INR = 83

# 1. Page Configuration
st.set_page_config(page_title="AI Business Intelligence", layout="wide", page_icon="📈")

# Custom CSS to make it look modern
st.markdown("""
    <style>
    .main { background-color: #f5f7f9; }
    .stMetric { background-color: #ffffff; padding: 20px; border-radius: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.05); }
    </style>
    """, unsafe_allow_html=True)

# --- DATA MANAGEMENT CENTER (Upload Feature) ---
st.sidebar.markdown("---")
st.sidebar.subheader("📤 Data Management")
uploaded_file = st.sidebar.file_uploader("Upload New Sales Data (CSV)", type=["csv"])

if uploaded_file is not None:
    try:
        new_data = pd.read_csv(uploaded_file)
        conn = sqlite3.connect('business_intelligence.db')
        new_data.to_sql('orders', conn, if_exists='append', index=False)
        st.sidebar.success(f"Successfully added {len(new_data)} rows to the system!")
        conn.close()
    except Exception as e:
        st.sidebar.error(f"Error: Make sure your CSV matches the system template. {e}")

# --- PDF INTELLIGENCE UPLOADER ---
st.sidebar.markdown("---")
st.sidebar.subheader("📄 PDF Data Extraction")
pdf_file = st.sidebar.file_uploader("Upload PDF Report", type=["pdf"])

if pdf_file is not None:
    with st.spinner("Extracting text from PDF..."):
        with pdfplumber.open(pdf_file) as pdf:
            raw_text = "".join([page.extract_text() for page in pdf.pages])
        
        st.sidebar.info("Text extracted. AI is now structuring this data...")
        
        structure_prompt = f"""
        Convert the following business data text into a clean CSV format with these columns:
        order_id, customer_id, order_status, order_purchase_timestamp, price
        
        Text: {raw_text[:2000]} 
        
        Only return the CSV data, no talking.
        """
        
        try:
            structured_data = ollama.generate(model='llama3.2:1b', prompt=structure_prompt)['response']
            pdf_df = pd.read_csv(StringIO(structured_data))
            conn = sqlite3.connect('business_intelligence.db')
            pdf_df.to_sql('orders', conn, if_exists='append', index=False)
            st.sidebar.success(f"AI extracted and saved {len(pdf_df)} records from the PDF!")
            conn.close()
        except Exception as e:
            st.sidebar.error("AI couldn't find structured data in this PDF.")

st.title("📊 AI-Powered Business Decision Intelligence")
st.subheader("Automated Root-Cause Analysis & Strategic Recommendations")
st.markdown("---")

# 2. Fetch Data from your existing scripts
with st.spinner("Querying SQL Database..."):
    report = get_intelligence_report()
    churn_risk = get_churn_risk_data()

# --- SIDEBAR TECH DETAILS ---
st.sidebar.markdown("---")
st.sidebar.subheader("System Metadata")
st.sidebar.write(f"**AI Model:** Llama 3.2 (Local)")
st.sidebar.write(f"**Database:** SQLite (Relational)")
st.sidebar.write(f"**Anomalies:** 1 detected in Revenue")

# --- EXECUTIVE OVERVIEW (Refactored) ---
st.markdown("### 🏛️ Executive Command Center")

head_col1, head_col2, head_col3 = st.columns([1.5, 1, 1])

with head_col1:
    st.subheader("Monthly Revenue")
    revenue_inr = report['revenue'] * USD_TO_INR
    st.title(f"₹{revenue_inr:,.0f}")
    if report['pct_change'] < 0:
        st.markdown(f"<span style='color:red; font-size:24px;'>📉 {report['pct_change']}% Decrease</span>", unsafe_allow_html=True)
    else:
        st.markdown(f"<span style='color:green; font-size:24px;'>📈 +{report['pct_change']}% Growth</span>", unsafe_allow_html=True)

with head_col2:
    st.subheader("Churn Risk")
    st.title(f"{churn_risk:,}")
    st.caption("Active customers who haven't purchased in 6 months.")

with head_col3:
    st.subheader("Business Health")
    if report['pct_change'] < -10:
        st.error("🚨 CRITICAL DROP")
    elif report['pct_change'] < 0:
        st.warning("⚠️ ATTENTION NEEDED")
    else:
        st.success("✅ HEALTHY")

st.markdown("---")

# --- UNIFIED STRATEGY PANEL ---
st.header("🧠 Decision Intelligence Roadmap")
st.write("Click below to synthesize all database facts into a single growth strategy.")

if st.button("🚀 Generate Strategic Roadmap", use_container_width=True):
    with st.spinner("AI is analyzing Revenue, Churn, and Product Trends..."):
        master_plan = generate_master_strategy()
        
        st.markdown(
            f"""
            <div style="background-color:#f0f2f6; padding:25px; border-radius:15px; border-left: 8px solid #00A389;">
                <h3 style="margin-top:0;">📋 CSO Strategic Roadmap</h3>
                <p style="white-space: pre-wrap;">{master_plan}</p>
            </div>
            """, 
            unsafe_allow_html=True
        )
        
        st.download_button("📥 Download This Roadmap", data=master_plan, file_name="Strategy.txt")

st.markdown("---")

# 4. Middle Row: Visuals and AI Insights
left_col, right_col = st.columns([1.2, 1])

with left_col:
    # --- FINANCIAL TABBED SECTION ---
    st.subheader("📊 Financial Performance Dashboard")
    
    # Period toggle
    col_toggle1, col_toggle2 = st.columns([1, 3])
    with col_toggle1:
        period_type = st.radio("", ["Monthly", "Yearly"], horizontal=True, label_visibility="collapsed")
    
    # Fetch financial data
    df_finance = get_financial_metrics(period=period_type.replace('Monthly', 'Month'))
    df_finance['revenue'] = df_finance['revenue'] * USD_TO_INR / 10000000  # Convert to Crores
    df_finance['profit'] = df_finance['profit'] * USD_TO_INR / 10000000
    df_finance['net_worth'] = df_finance['net_worth'] * USD_TO_INR / 10000000
    
    # Create tabs
    tab1, tab2, tab3 = st.tabs(["Revenue", "Profit", "Net Worth"])
    
    def create_fintech_chart(df, y_col, title):
        fig = px.bar(df, x='period', y=y_col, text=y_col)
        fig.update_traces(
            marker_color='#00A389',
            texttemplate='%{text:.2f}',
            textposition='outside'
        )
        fig.update_layout(
            plot_bgcolor='white',
            paper_bgcolor='white',
            showlegend=False,
            margin=dict(t=40, b=0, l=0, r=0),
            xaxis_title="",
            yaxis_title="",
            yaxis_showgrid=False,
            xaxis_showgrid=False
        )
        st.caption("*All values are in ₹ Cr")
        st.plotly_chart(fig, use_container_width=True)
    
    with tab1:
        create_fintech_chart(df_finance, 'revenue', "Revenue")
    
    with tab2:
        create_fintech_chart(df_finance, 'profit', "Profit Margin")
    
    with tab3:
        create_fintech_chart(df_finance, 'net_worth', "Company Net Worth")

with right_col:
    st.subheader("🏆 Product Popularity Analysis")
    df_top = get_top_performing_products()
    
    fig_top = px.bar(
        df_top, 
        x='total_sold', 
        y='category', 
        orientation='h',
        text='total_sold',
        title="Top 10 Selling Categories (By Volume)",
        color='total_sold',
        color_continuous_scale='Greens'
    )
    fig_top.update_traces(textposition='outside')
    fig_top.update_layout(yaxis={'categoryorder':'total ascending'})
    st.plotly_chart(fig_top, use_container_width=True)

# --- GEOGRAPHIC ANALYSIS ---
st.markdown("---")
st.subheader("📍 Market Penetration: Top 10 Cities by Revenue")

df_geo = get_geo_revenue()
df_geo['revenue'] = df_geo['revenue'] * USD_TO_INR
fig_geo = px.bar(
    df_geo, 
    x='revenue', 
    y='city', 
    orientation='h',
    title="Top Revenue-Generating Cities",
    labels={'revenue': 'Total Revenue (₹)', 'city': 'City'},
    color='revenue',
    color_continuous_scale='Blues'
)
fig_geo.update_layout(yaxis={'categoryorder':'total ascending'})
st.plotly_chart(fig_geo, use_container_width=True)

# --- COMPARATIVE GROWTH TABLE ---
st.markdown("---")
st.subheader("📊 Comparative Growth Analysis (Month-over-Month)")

df_growth = get_comparative_growth()
df_growth['revenue'] = df_growth['revenue'] * USD_TO_INR

def color_growth(val):
    if pd.isna(val):
        return ''
    color = 'green' if val > 0 else 'red'
    return f'color: {color}'

st.dataframe(
    df_growth.style.format({'revenue': '₹{:,.2f}', 'growth_rate': '{:.2f}%'}, na_rep='-')
    .applymap(color_growth, subset=['growth_rate']),
    use_container_width=True
)

# --- GROWTH STRATEGY SECTION ---
st.markdown("---")
st.header("🚀 Revenue Expansion Dashboard")

df_top = get_top_performing_products()
df_top['revenue'] = df_top['revenue'] * USD_TO_INR / 10000000

fig_top = px.bar(
    df_top, 
    x='revenue', 
    y='category', 
    orientation='h',
    text='revenue',
    title="Revenue by Category (₹ Cr)",
    color='revenue',
    color_continuous_scale='Greens'
)
fig_top.update_traces(texttemplate='%{text:.2f}', textposition='outside')
fig_top.update_layout(yaxis={'categoryorder':'total ascending'})
st.plotly_chart(fig_top, use_container_width=True)

# 5. Bottom Row: Risk Categories
st.markdown("---")
st.subheader("🚩 Risk Category Detection")
if report['trouble_categories']:
    cols = st.columns(len(report['trouble_categories']))
    for i, cat in enumerate(report['trouble_categories']):
        cols[i].error(f"Underperforming: {cat}")
else:
    st.success("No specific category underperformance detected this month.")

# --- IMPROVED AI CHATBOT (DATA STORYTELLER) ---
st.markdown("---")
st.header("💬 AI Data Assistant")
user_query = st.text_input("Ask anything about your sales, customers, or products:")

if user_query:
    with st.spinner("Analyzing database..."):
        # Step 1: Translate English to SQL
        generated_sql = translate_to_sql(user_query)
        
        # Step 2: Run the SQL in your database
        data_results = execute_custom_query(generated_sql)
        
        # Step 3: Let the AI "Speak" the answer
        conversational_answer = interpret_data_results(user_query, data_results)
        
        # DISPLAY RESULTS
        st.markdown("### 🤖 Assistant's Answer")
        st.info(conversational_answer)
        
        with st.expander("View Technical Details (SQL & Raw Data)"):
            st.code(generated_sql, language="sql")
            if isinstance(data_results, pd.DataFrame):
                st.dataframe(data_results)
            else:
                st.error(data_results)

# --- 2. SENTIMENT INTELLIGENCE ---
st.markdown("---")
st.header("🎭 Customer Sentiment Analysis")
selected_cat = st.selectbox("Select a Category to analyze feedback", report['trouble_categories'])

if st.button("Analyze Reviews"):
    with st.spinner("Analyzing customer feedback..."):
        reviews = get_customer_reviews(selected_cat)
        summary = analyze_sentiment(reviews, selected_cat)
        st.info(summary)

# --- 3. WHAT-IF SCENARIO SIMULATOR ---
st.markdown("---")
st.header("🧪 What-If Scenario Simulator")
col_s1, col_s2 = st.columns(2)

with col_s1:
    price_change = st.slider("Price Change (%)", -50, 50, 0)
    churn_reduction = st.slider("Reduce Churn By (%)", 0, 100, 0)

revenue_inr = report['revenue'] * USD_TO_INR
future_revenue = revenue_inr * (1 + (price_change/100))
recovered_val = (churn_risk * (churn_reduction/100)) * 50 * USD_TO_INR

with col_s2:
    st.subheader("Projected Impact")
    st.metric("Future Revenue", f"₹{future_revenue:,.0f}", f"{price_change}%")
    st.metric("Revenue Saved from Churn", f"₹{recovered_val:,.0f}")
