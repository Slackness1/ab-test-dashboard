# src/visualizations.py
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

def plot_conversion_rates(summary_df: pd.DataFrame):
    """绘制转化率对比图。"""
    fig = px.bar(
        summary_df,
        x='group',
        y='conversion_rate',
        text=summary_df['conversion_rate'].apply(lambda x: f'{x:.2f}%'),
        title='对照组 vs 实验组：转化率对比',
        color='group',
        color_discrete_map={'control': '#4c72b0', 'treatment': '#dd8452'}
    )
    fig.update_layout(
        xaxis_title="组别",
        yaxis_title="转化率 (%)",
        showlegend=False,
        yaxis_ticksuffix="%"
    )
    fig.update_traces(textposition='outside')
    return fig

def plot_confidence_interval(lift, ci):
    """绘制提升率及其置信区间的可视化图。"""
    ci_lower, ci_upper = ci
    
    fig = go.Figure()

    # 添加置信区间范围
    fig.add_trace(go.Bar(
        x=[(ci_lower + ci_upper) / 2],
        y=['Lift'],
        orientation='h',
        width=0.1,
        marker=dict(color='rgba(0,0,0,0)'),
        error_x=dict(
            type='data',
            symmetric=False,
            array=[ci_upper - (ci_lower + ci_upper) / 2],
            arrayminus=[(ci_lower + ci_upper) / 2 - ci_lower]
        ),
        showlegend=False
    ))

    # 添加提升率的点
    fig.add_trace(go.Scatter(
        x=[lift],
        y=['Lift'],
        mode='markers',
        marker=dict(color='red', size=10),
        name=f'观测到的提升率: {lift:.2f}%'
    ))
    
    fig.add_vline(x=0, line_width=2, line_dash="dash", line_color="grey")

    fig.update_layout(
        title='转化率提升及其95%置信区间',
        xaxis_title='提升率 (%)',
        yaxis_title='',
        xaxis_ticksuffix="%",
        height=250
    )
    return fig