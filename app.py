import streamlit as st
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
import plotly.express as px
import plotly.graph_objects as go

# ==========================================
# 1. PAGE CONFIGURATION & CUSTOM CSS
# ==========================================
st.set_page_config(
    page_title="FraudGuard AI | Payment Security", 
    page_icon="🛡️", 
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for a cleaner, modern look
st.markdown("""
    <style>
    .main { background-color: #f8f9fa; }
    div.stButton > button:first-child {
        background-color: #4F46E5;
        color: white;
        border-radius: 8px;
        font-weight: 600;
        padding: 0.5rem 1rem;
        border: none;
        width: 100%;
    }
    div.stButton > button:first-child:hover {
        background-color: #4338CA;
        color: white;
    }
    .metric-card {
        background-color: white;
        padding: 1rem;
        border-radius: 8px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.12), 0 1px 2px rgba(0,0,0,0.24);
    }
    </style>
""", unsafe_allow_html=True)

# ==========================================
# 2. DATA LOADING & MODEL TRAINING
# ==========================================
@st.cache_data
def load_data():
    # Replace with your actual file path
    df = pd.read_csv('Digital_Payment_Fraud_Detection_Dataset.csv')
    return df

@st.cache_resource
def train_model(data):
    features = [
        'transaction_amount', 'transaction_type', 'payment_mode', 
        'device_type', 'account_age_days', 'transaction_hour', 
        'previous_failed_attempts', 'avg_transaction_amount', 
        'is_international', 'ip_risk_score', 'login_attempts_last_24h'
    ]
    
    X = data[features].copy()
    y = data['fraud_label']
    
    # Store encoders in a dictionary to use during inference
    encoders = {}
    for col in ['transaction_type', 'payment_mode', 'device_type']:
        le = LabelEncoder()
        X[col] = le.fit_transform(X[col])
        encoders[col] = le
        
    model = RandomForestClassifier(n_estimators=100, max_depth=10, random_state=42, class_weight='balanced')
    model.fit(X, y)
    
    return model, encoders, features

try:
    df = load_data()
    model, encoders, feature_cols = train_model(df)
except FileNotFoundError:
    st.error("⚠️ Dataset not found. Please ensure 'Digital_Payment_Fraud_Detection_Dataset.csv' is in the directory.")
    st.stop()

# ==========================================
# 3. SIDEBAR BRANDING
# ==========================================
with st.sidebar:
    st.title("🛡️ FraudGuard AI")
    st.caption("Enterprise-Grade Threat Detection")
    st.divider()
    st.markdown("**System Status:** 🟢 Online")
    st.markdown(f"**Model Version:** RF-v1.2")
    st.markdown(f"**Last Trained:** Today")
    st.divider()
    st.info("FraudGuard analyzes 11 distinct behavioral data points in real-time to flag suspicious activity.")

# ==========================================
# 4. MAIN APPLICATION TABS
# ==========================================
st.title("Transaction Analysis Console")
st.markdown("Monitor system health and analyze individual transactions in real-time.")

tab1, tab2 = st.tabs(["📊 Global Analytics Dashboard", "🔍 Real-time Threat Detection"])

# --- TAB 1: DASHBOARD ---
with tab1:
    # High-level KPIs
    col1, col2, col3, col4 = st.columns(4)
    total_tx = len(df)
    fraud_tx = df['fraud_label'].sum()
    fraud_rate = (fraud_tx / total_tx) * 100
    avg_amt = df['transaction_amount'].mean()
    
    col1.metric("Total Processed", f"{total_tx:,}")
    col2.metric("Flagged as Fraud", f"{fraud_tx:,}", delta_color="inverse")
    col3.metric("System Fraud Rate", f"{fraud_rate:.2f}%")
    col4.metric("Avg Transaction Size", f"${avg_amt:,.2f}")
    
    st.divider()
    
    # Charts
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Transaction Distribution")
        fig1 = px.pie(values=[total_tx - fraud_tx, fraud_tx], names=['Legitimate', 'Fraudulent'], 
                      hole=0.4, color_discrete_sequence=['#10B981', '#EF4444'])
        fig1.update_layout(margin=dict(t=0, b=0, l=0, r=0))
        st.plotly_chart(fig1, use_container_width=True)
        
    with c2:
        st.subheader("Model Feature Importance")
        importance = pd.DataFrame({
            'Feature': feature_cols,
            'Importance': model.feature_importances_
        }).sort_values('Importance', ascending=True)
        fig2 = px.bar(importance, x='Importance', y='Feature', orientation='h', color_discrete_sequence=['#4F46E5'])
        fig2.update_layout(margin=dict(t=0, b=0, l=0, r=0))
        st.plotly_chart(fig2, use_container_width=True)

# --- TAB 2: REAL-TIME DETECTION ---
with tab2:
    st.markdown("### Transaction Simulator")
    st.caption("Input the parameters of a live transaction below to generate a real-time risk assessment.")
    
    with st.form("prediction_form", border=True):
        st.subheader("Financial Details")
        c1, c2, c3 = st.columns(3)
        amount = c1.number_input("Transaction Amount ($)", min_value=0.0, value=1500.0, step=100.0)
        t_type = c2.selectbox("Transaction Type", df['transaction_type'].unique())
        p_mode = c3.selectbox("Payment Mode", df['payment_mode'].unique())
        
        st.subheader("User & Device Context")
        c4, c5, c6 = st.columns(3)
        d_type = c4.selectbox("Device Type", df['device_type'].unique())
        acc_age = c5.number_input("Account Age (Days)", min_value=0, value=30)
        t_hour = c6.slider("Hour of Day (0-23)", 0, 23, 14)
        
        st.subheader("Behavioral Risk Indicators")
        c7, c8, c9 = st.columns(3)
        failed = c7.number_input("Prev. Failed Attempts", 0, 10, 0)
        avg_amt_user = c8.number_input("User's Avg. Transaction Amt", min_value=0.0, value=100.0)
        logins = c9.number_input("Login Attempts (Last 24h)", 1, 20, 1)
        
        c10, c11 = st.columns(2)
        ip_risk = c10.slider("IP Risk Score (0.0 - 1.0)", 0.0, 1.0, 0.1)
        intl = c11.checkbox("International Transaction?", value=False)
        
        st.markdown("<br>", unsafe_allow_html=True)
        submit = st.form_submit_button("🛡️ Run Fraud Analysis")

    if submit:
        # 1. Prepare input dataframe
        input_data = pd.DataFrame([[
            amount, t_type, p_mode, d_type, acc_age, t_hour, 
            failed, avg_amt_user, int(intl), ip_risk, logins
        ]], columns=feature_cols)
        
        # 2. Safely encode using the stored encoders (CRITICAL FIX)
        for col in ['transaction_type', 'payment_mode', 'device_type']:
            input_data[col] = encoders[col].transform(input_data[col])
            
        # 3. Predict
        prob = model.predict_proba(input_data)[0][1]
        
        # 4. Beautiful Output
        st.divider()
        st.subheader("Analysis Results")
        
        res_col1, res_col2 = st.columns([1, 2])
        
        with res_col1:
            if prob > 0.65:
                st.error("🚨 HIGH RISK")
                st.metric(label="Fraud Probability", value=f"{prob:.1%}")
            elif prob > 0.35:
                st.warning("⚠️ MODERATE RISK")
                st.metric(label="Fraud Probability", value=f"{prob:.1%}")
            else:
                st.success("✅ LOW RISK")
                st.metric(label="Fraud Probability", value=f"{prob:.1%}")
                
        with res_col2:
            st.markdown("**Risk Assessment Breakdown**")
            st.progress(prob)
            
            # Simulated reason generation based on logic
            reasons = []
            if amount > avg_amt_user * 3: reasons.append("Transaction amount is significantly higher than user's average.")
            if ip_risk > 0.7: reasons.append("Originating IP address has a high risk score.")
            if failed > 2: reasons.append("Multiple failed transaction attempts noted.")
            if intl: reasons.append("International transaction flag triggered.")
            
            if reasons and prob > 0.35:
                st.markdown("**Red Flags Detected:**")
                for r in reasons:
                    st.markdown(f"- {r}")
            elif prob <= 0.35:
                st.markdown("Transaction aligns with normal behavioral patterns. No immediate red flags detected.")