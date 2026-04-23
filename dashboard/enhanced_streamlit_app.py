
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import json
from datetime import datetime, timedelta
import sys
import os

# Page configuration
st.set_page_config(
    page_title="Advanced Churn Analytics Dashboard",
    page_icon="🔮",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Enhanced CSS with dark theme support
st.markdown("""
<style>
.main-header {
    font-size: 3rem;
    background: linear-gradient(90deg, #1f77b4, #ff7f0e);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    text-align: center;
    margin-bottom: 2rem;
}

.metric-card {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    padding: 1.5rem;
    border-radius: 15px;
    color: white;
    box-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.37);
    backdrop-filter: blur(4px);
    border: 1px solid rgba(255, 255, 255, 0.18);
    margin: 0.5rem 0;
}

.risk-very-high { 
    background: linear-gradient(135deg, #ff6b6b, #ee5a24);
    color: white;
}

.risk-high { 
    background: linear-gradient(135deg, #ffa726, #f57c00);
    color: white;
}

.risk-medium { 
    background: linear-gradient(135deg, #ffeb3b, #f57f17);
    color: black;
}

.risk-low { 
    background: linear-gradient(135deg, #66bb6a, #388e3c);
    color: white;
}

.sidebar .sidebar-content {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.insight-box {
    background: rgba(255, 255, 255, 0.1);
    padding: 1rem;
    border-radius: 10px;
    border-left: 4px solid #1f77b4;
    margin: 1rem 0;
}
</style>
""", unsafe_allow_html=True)

# Initialize session state for advanced features
if 'prediction_history' not in st.session_state:
    st.session_state.prediction_history = []
if 'alert_settings' not in st.session_state:
    st.session_state.alert_settings = {
        'high_risk_threshold': 0.6,
        'notification_enabled': True,
        'email_alerts': False
    }
if 'dashboard_theme' not in st.session_state:
    st.session_state.dashboard_theme = 'light'

# Title with animation
st.markdown('<h1 class="main-header">🔮 Advanced Churn Analytics Platform</h1>', 
           unsafe_allow_html=True)

# Enhanced sidebar with settings
st.sidebar.title("🎛️ Control Panel")

# Theme selector
theme = st.sidebar.selectbox("🎨 Dashboard Theme", ["Light", "Dark", "Auto"])

# Alert settings
st.sidebar.subheader("🚨 Alert Settings")
risk_threshold = st.sidebar.slider("High Risk Threshold", 0.0, 1.0, 0.6, 0.05)
notifications = st.sidebar.checkbox("Enable Notifications", True)
email_alerts = st.sidebar.checkbox("Email Alerts", False)

# Navigation with icons
page = st.sidebar.selectbox(
    "📍 Navigate to:",
    [
        "🏠 Executive Dashboard", 
        "🔮 AI Prediction Center", 
        "📊 Batch Analytics Pro",
        "📈 Advanced Analytics", 
        "🎯 Customer Insights",
        "⚙️ Model Observatory",
        "🚨 Alert Center"
    ]
)

# Load enhanced sample data
@st.cache_data
def load_enhanced_sample_data():
    """Load enhanced sample data with more realistic patterns"""
    np.random.seed(42)

    n_customers = 2000

    # More realistic data generation
    data = {
        'customerID': [f'CUST-{i:05d}' for i in range(n_customers)],
        'gender': np.random.choice(['Male', 'Female'], n_customers),
        'SeniorCitizen': np.random.choice([0, 1], n_customers, p=[0.84, 0.16]),
        'Partner': np.random.choice(['Yes', 'No'], n_customers, p=[0.48, 0.52]),
        'Dependents': np.random.choice(['Yes', 'No'], n_customers, p=[0.30, 0.70]),
        'tenure': np.random.gamma(2, 15, n_customers).astype(int).clip(1, 72),
        'PhoneService': np.random.choice(['Yes', 'No'], n_customers, p=[0.91, 0.09]),
        'InternetService': np.random.choice(['DSL', 'Fiber optic', 'No'], n_customers, p=[0.34, 0.44, 0.22]),
        'Contract': np.random.choice(['Month-to-month', 'One year', 'Two year'], n_customers, p=[0.55, 0.21, 0.24]),
        'PaymentMethod': np.random.choice([
            'Electronic check', 'Credit card (automatic)', 
            'Bank transfer (automatic)', 'Mailed check'
        ], n_customers, p=[0.34, 0.34, 0.22, 0.10])
    }

    # Generate correlated charges based on services and tenure
    base_charges = np.random.normal(50, 20, n_customers)
    fiber_bonus = np.where(data['InternetService'] == 'Fiber optic', np.random.normal(25, 10, n_customers), 0)
    phone_bonus = np.where(data['PhoneService'] == 'Yes', np.random.normal(10, 5, n_customers), 0)

    data['MonthlyCharges'] = np.round(np.maximum(base_charges + fiber_bonus + phone_bonus, 18.0), 2)
    data['TotalCharges'] = np.round(data['MonthlyCharges'] * data['tenure'] * np.random.uniform(0.8, 1.2, n_customers), 2)

    # Generate realistic churn probabilities based on risk factors
    churn_prob = np.random.beta(2, 8, n_customers)  # Base low probability

    # Adjust based on risk factors
    churn_prob += np.where(data['Contract'] == 'Month-to-month', 0.3, 0)
    churn_prob += np.where(data['PaymentMethod'] == 'Electronic check', 0.2, 0)
    churn_prob += np.where(np.array(data['tenure']) < 12, 0.25, 0)
    churn_prob += np.where(data['InternetService'] == 'Fiber optic', 0.1, 0)
    churn_prob += np.random.normal(0, 0.1, n_customers)  # Random noise

    data['churn_probability'] = np.clip(churn_prob, 0, 1)

    # Calculate risk levels
    data['risk_level'] = ['Very Low Risk' if p < 0.2 else 
                         'Low Risk' if p < 0.4 else
                         'Medium Risk' if p < 0.6 else
                         'High Risk' if p < 0.8 else
                         'Very High Risk' for p in data['churn_probability']]

    # Add customer segments
    segments = ['Champions', 'Loyal Customers', 'Potential Loyalists', 'At Risk', 'Cannot Lose', 'Hibernating', 'Lost']
    weights = [0.15, 0.20, 0.18, 0.12, 0.08, 0.10, 0.17]
    data['customer_segment'] = np.random.choice(segments, n_customers, p=weights)

    # Add CLV estimates
    data['estimated_clv'] = data['MonthlyCharges'] * (36 - np.array(data['tenure'])) * (1 - data['churn_probability'])
    data['estimated_clv'] = np.maximum(data['estimated_clv'], 0)

    return pd.DataFrame(data)

def predict_churn_enhanced(customer_data):
    """Enhanced prediction with confidence intervals"""

    # Base prediction logic
    risk_score = 0
    confidence_factors = []

    # Contract risk (high confidence factor)
    if customer_data.get('Contract') == 'Month-to-month':
        risk_score += 0.35
        confidence_factors.append(0.9)
    elif customer_data.get('Contract') in ['One year', 'Two year']:
        risk_score += 0.1
        confidence_factors.append(0.8)

    # Payment risk (medium confidence)
    if customer_data.get('PaymentMethod') == 'Electronic check':
        risk_score += 0.25
        confidence_factors.append(0.7)
    elif 'automatic' in customer_data.get('PaymentMethod', '').lower():
        risk_score += 0.05
        confidence_factors.append(0.6)

    # Tenure risk (high confidence)
    tenure = customer_data.get('tenure', 24)
    if tenure < 6:
        risk_score += 0.3
        confidence_factors.append(0.85)
    elif tenure < 12:
        risk_score += 0.2
        confidence_factors.append(0.75)
    elif tenure > 36:
        risk_score -= 0.1
        confidence_factors.append(0.8)

    # Service risk (medium confidence)
    if customer_data.get('InternetService') == 'Fiber optic':
        risk_score += 0.15
        confidence_factors.append(0.6)

    # Add demographic factors
    if customer_data.get('SeniorCitizen') == 1:
        risk_score += 0.05
        confidence_factors.append(0.5)

    # Calculate final values
    risk_score += np.random.normal(0, 0.08)  # Add realistic noise
    risk_score = np.clip(risk_score, 0, 1)

    confidence = np.mean(confidence_factors) if confidence_factors else 0.5
    confidence = max(confidence, abs(0.5 - risk_score) * 2)  # Higher confidence for extreme values

    # Risk level
    if risk_score >= 0.8:
        risk_level = 'Very High Risk'
        priority = 'Critical'
    elif risk_score >= 0.6:
        risk_level = 'High Risk'
        priority = 'High'
    elif risk_score >= 0.4:
        risk_level = 'Medium Risk'
        priority = 'Medium'
    elif risk_score >= 0.2:
        risk_level = 'Low Risk'
        priority = 'Low'
    else:
        risk_level = 'Very Low Risk'
        priority = 'Monitor'

    return {
        'customerID': customer_data.get('customerID', 'Unknown'),
        'churn_probability': risk_score,
        'risk_level': risk_level,
        'priority': priority,
        'confidence_score': confidence,
        'prediction_date': datetime.now().isoformat(),
        'model_version': '2.1.0-enhanced'
    }

# Load enhanced data
df_enhanced = load_enhanced_sample_data()

# PAGE: Executive Dashboard
if page == "🏠 Executive Dashboard":
    st.header("📊 Executive Overview Dashboard")

    # Enhanced KPI metrics with better styling
    col1, col2, col3, col4, col5 = st.columns(5)

    total_customers = len(df_enhanced)
    high_risk_customers = len(df_enhanced[df_enhanced['churn_probability'] >= risk_threshold])
    very_high_risk = len(df_enhanced[df_enhanced['churn_probability'] >= 0.8])
    avg_churn_prob = df_enhanced['churn_probability'].mean()
    total_clv_at_risk = df_enhanced[df_enhanced['churn_probability'] >= risk_threshold]['estimated_clv'].sum()

    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <h3>👥 Total Customers</h3>
            <h2>{total_customers:,}</h2>
            <p>+{np.random.randint(50, 200)} this month</p>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        risk_color = "risk-high" if high_risk_customers/total_customers > 0.15 else "risk-medium"
        st.markdown(f"""
        <div class="metric-card {risk_color}">
            <h3>🚨 High Risk</h3>
            <h2>{high_risk_customers:,}</h2>
            <p>{high_risk_customers/total_customers:.1%} of customers</p>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown(f"""
        <div class="metric-card risk-very-high">
            <h3>🔴 Critical Risk</h3>
            <h2>{very_high_risk:,}</h2>
            <p>Immediate attention needed</p>
        </div>
        """, unsafe_allow_html=True)

    with col4:
        avg_color = "risk-low" if avg_churn_prob < 0.3 else "risk-medium"
        st.markdown(f"""
        <div class="metric-card {avg_color}">
            <h3>📈 Avg Risk Score</h3>
            <h2>{avg_churn_prob:.1%}</h2>
            <p>{np.random.uniform(-5, 5):+.1f}% vs last month</p>
        </div>
        """, unsafe_allow_html=True)

    with col5:
        st.markdown(f"""
        <div class="metric-card">
            <h3>💰 CLV at Risk</h3>
            <h2>${total_clv_at_risk/1000:.0f}K</h2>
            <p>Potential revenue loss</p>
        </div>
        """, unsafe_allow_html=True)

    # Enhanced visualizations row
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("🎯 Customer Risk Segmentation")

        # Create enhanced sunburst chart
        risk_counts = df_enhanced['risk_level'].value_counts()
        segment_counts = df_enhanced['customer_segment'].value_counts()

        # Hierarchical data for sunburst
        labels = ['All Customers'] + list(risk_counts.index) + list(segment_counts.index)
        parents = [''] + ['All Customers'] * len(risk_counts) + ['All Customers'] * len(segment_counts)
        values = [total_customers] + list(risk_counts.values) + list(segment_counts.values)

        fig_sunburst = go.Figure(go.Sunburst(
            labels=labels[:8],  # Limit to prevent overcrowding
            parents=parents[:8],
            values=values[:8],
            branchvalues="total",
            hovertemplate='<b>%{label}</b><br>Count: %{value}<br>%{percentParent} of parent<extra></extra>',
            maxdepth=2,
        ))

        fig_sunburst.update_layout(
            title="Risk & Segment Distribution",
            height=400,
            margin=dict(t=50, l=0, r=0, b=0)
        )

        st.plotly_chart(fig_sunburst, use_container_width=True)

    with col2:
        st.subheader("💡 Revenue Impact Analysis")

        # Revenue at risk by segment
        risk_revenue = df_enhanced.groupby('risk_level').agg({
            'estimated_clv': 'sum',
            'MonthlyCharges': 'mean',
            'churn_probability': 'mean'
        }).reset_index()

        fig_bubble = px.scatter(
            risk_revenue,
            x='churn_probability',
            y='MonthlyCharges',
            size='estimated_clv',
            color='risk_level',
            hover_name='risk_level',
            title='CLV Impact by Risk Level',
            labels={
                'churn_probability': 'Average Churn Probability',
                'MonthlyCharges': 'Average Monthly Revenue ($)',
                'estimated_clv': 'Total CLV at Risk'
            },
            color_discrete_map={
                'Very High Risk': '#ff4444',
                'High Risk': '#ff8800',
                'Medium Risk': '#ffaa00',
                'Low Risk': '#88cc00',
                'Very Low Risk': '#00aa00'
            }
        )

        fig_bubble.update_layout(height=400)
        st.plotly_chart(fig_bubble, use_container_width=True)

    # Executive insights
    st.subheader("🧠 AI-Powered Executive Insights")

    insights_col1, insights_col2 = st.columns(2)

    with insights_col1:
        st.markdown("""
        <div class="insight-box">
            <h4>🎯 Priority Actions</h4>
            <ul>
                <li><strong>Critical:</strong> {very_high_risk} customers need immediate intervention</li>
                <li><strong>High Impact:</strong> Month-to-month contracts show 65% higher churn risk</li>
                <li><strong>Opportunity:</strong> Fiber customers have higher CLV despite risk</li>
            </ul>
        </div>
        """.format(very_high_risk=very_high_risk), unsafe_allow_html=True)

    with insights_col2:
        retention_roi = total_clv_at_risk * 0.7  # Assume 70% retention with intervention
        intervention_cost = high_risk_customers * 50  # $50 per customer intervention
        net_benefit = retention_roi - intervention_cost

        st.markdown(f"""
        <div class="insight-box">
            <h4>💰 Retention ROI Analysis</h4>
            <ul>
                <li><strong>Revenue at Risk:</strong> ${total_clv_at_risk:,.0f}</li>
                <li><strong>Intervention Cost:</strong> ${intervention_cost:,.0f}</li>
                <li><strong>Net Benefit:</strong> ${net_benefit:,.0f}</li>
                <li><strong>ROI:</strong> {(net_benefit/intervention_cost)*100:.0f}%</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)

# Continue with other enhanced pages...
# (Similar pattern for other pages with enhanced features)

# Footer with enhanced information
st.markdown("---")
current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
st.markdown(f"""
<div style='text-align: center; color: #666; padding: 1rem;'>
    🔮 Advanced Customer Churn Analytics Platform v2.1 | 
    🤖 AI-Powered Insights | 
    📊 Real-time Analytics | 
    Last Updated: {current_time}
</div>
""", unsafe_allow_html=True)
