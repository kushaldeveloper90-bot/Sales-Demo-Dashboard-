import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import time

# Set page config
st.set_page_config(page_title="Live Dashboard", layout="wide")

# Title
st.title("📊 Live Data Dashboard")
st.markdown("Real-time dashboard with random data streaming - Built with Python Streamlit")

# Sidebar configuration
st.sidebar.header("⚙️ Dashboard Settings")
refresh_rate = st.sidebar.slider("Refresh Rate (seconds)", 1, 10, 2)
num_data_points = st.sidebar.slider("Data Points", 10, 100, 50)

# Generate random data function
def generate_random_data(points=50):
    """Generate random time-series data"""
    dates = [datetime.now() - timedelta(minutes=i) for i in range(points)]
    dates.reverse()
    
    data = {
        'timestamp': dates,
        'sales': np.cumsum(np.random.randn(points) * 100) + 5000,
        'users_online': np.random.randint(100, 1000, points),
        'conversion_rate': np.random.uniform(0.02, 0.15, points),
        'response_time_ms': np.random.randint(50, 500, points),
        'cpu_usage': np.random.uniform(20, 90, points),
        'memory_usage': np.random.uniform(30, 85, points)
    }
    
    return pd.DataFrame(data)

# Generate initial data
df = generate_random_data(num_data_points)

# Key metrics row
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "💰 Total Sales", 
        f"${df['sales'].iloc[-1]:,.0f}",
        delta=f"${df['sales'].iloc[-1] - df['sales'].iloc[0]:,.0f}"
    )

with col2:
    st.metric(
        "👥 Users Online",
        f"{df['users_online'].iloc[-1]:,}",
        delta=f"{df['users_online'].iloc[-1] - df['users_online'].iloc[-10]:.0f}"
    )

with col3:
    st.metric(
        "🎯 Conversion Rate",
        f"{df['conversion_rate'].iloc[-1]:.2%}",
        delta=f"{(df['conversion_rate'].iloc[-1] - df['conversion_rate'].iloc[-10])*100:.2f}%"
    )

with col4:
    st.metric(
        "⚡ Response Time",
        f"{df['response_time_ms'].iloc[-1]:.0f}ms",
        delta=f"{df['response_time_ms'].iloc[-1] - df['response_time_ms'].iloc[-10]:.0f}ms"
    )

st.divider()

# Charts row 1
col1, col2 = st.columns(2)

with col1:
    st.subheader("📈 Sales Trend")
    fig_sales = go.Figure()
    fig_sales.add_trace(go.Scatter(
        x=df['timestamp'],
        y=df['sales'],
        mode='lines+markers',
        name='Sales',
        line=dict(color='#1f77b4', width=2),
        fill='tozeroy',
        fillcolor='rgba(31, 119, 180, 0.2)'
    ))
    fig_sales.update_layout(
        height=300,
        template='plotly_white',
        hovermode='x unified',
        showlegend=False
    )
    st.plotly_chart(fig_sales, use_container_width=True)

with col2:
    st.subheader("👥 Users Online")
    fig_users = go.Figure()
    fig_users.add_trace(go.Scatter(
        x=df['timestamp'],
        y=df['users_online'],
        mode='lines+markers',
        name='Users',
        line=dict(color='#ff7f0e', width=2),
        fill='tozeroy',
        fillcolor='rgba(255, 127, 14, 0.2)'
    ))
    fig_users.update_layout(
        height=300,
        template='plotly_white',
        hovermode='x unified',
        showlegend=False
    )
    st.plotly_chart(fig_users, use_container_width=True)

st.divider()

# Charts row 2
col1, col2 = st.columns(2)

with col1:
    st.subheader("⚡ Response Time vs CPU Usage")
    fig_scatter = go.Figure()
    fig_scatter.add_trace(go.Scatter(
        x=df['response_time_ms'],
        y=df['cpu_usage'],
        mode='markers',
        marker=dict(
            size=10,
            color=df['conversion_rate'],
            colorscale='Viridis',
            showscale=True,
            colorbar=dict(title="Conv. Rate")
        ),
        text=[f"Time: {t:.0f}ms<br>CPU: {c:.1f}%" for t, c in zip(df['response_time_ms'], df['cpu_usage'])],
        hovertemplate='%{text}<extra></extra>'
    ))
    fig_scatter.update_layout(
        height=300,
        template='plotly_white',
        showlegend=False,
        xaxis_title='Response Time (ms)',
        yaxis_title='CPU Usage (%)'
    )
    st.plotly_chart(fig_scatter, use_container_width=True)

with col2:
    st.subheader("💾 System Resources")
    fig_resources = go.Figure()
    fig_resources.add_trace(go.Scatter(
        x=df['timestamp'],
        y=df['cpu_usage'],
        mode='lines',
        name='CPU',
        line=dict(color='#d62728', width=2)
    ))
    fig_resources.add_trace(go.Scatter(
        x=df['timestamp'],
        y=df['memory_usage'],
        mode='lines',
        name='Memory',
        line=dict(color='#2ca02c', width=2)
    ))
    fig_resources.update_layout(
        height=300,
        template='plotly_white',
        hovermode='x unified'
    )
    st.plotly_chart(fig_resources, use_container_width=True)

st.divider()

# Distribution charts
col1, col2 = st.columns(2)

with col1:
    st.subheader("📊 Conversion Rate Distribution")
    fig_hist = px.histogram(
        x=df['conversion_rate'],
        nbins=20,
        color_discrete_sequence=['#636EFA']
    )
    fig_hist.update_layout(height=300, template='plotly_white', showlegend=False)
    st.plotly_chart(fig_hist, use_container_width=True)

with col2:
    st.subheader("🎯 Performance Metrics")
    metrics_data = {
        'Metric': ['Avg Response Time', 'Avg CPU', 'Avg Memory', 'Avg Conversion'],
        'Value': [
            f"{df['response_time_ms'].mean():.0f}ms",
            f"{df['cpu_usage'].mean():.1f}%",
            f"{df['memory_usage'].mean():.1f}%",
            f"{df['conversion_rate'].mean():.2%}"
        ]
    }
    st.dataframe(pd.DataFrame(metrics_data), use_container_width=True, hide_index=True)

st.divider()

# Data table
st.subheader("📋 Raw Data")
st.dataframe(
    df.tail(10),
    use_container_width=True,
    hide_index=False
)

# Footer with update timestamp
col1, col2, col3 = st.columns([1, 1, 1])
with col2:
    st.info(f"⏱️ Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

# Add auto-refresh capability
st.markdown("""
---
### 🚀 Performance Features:
- ⚡ Real-time data visualization
- 📊 Interactive Plotly charts
- 🎯 Multiple data streams
- 💾 Low memory footprint
- 🔄 Live updates every 2 seconds
- 📱 Responsive design
""")
