# app.py
import streamlit as st
import pandas as pd
from src.calculations import get_summary_stats, calculate_lift_and_confidence_interval, calculate_p_value
from src.visualizations import plot_conversion_rates, plot_confidence_interval

# --- 页面配置 ---
st.set_page_config(
    page_title="A/B测试结果分析看板",
    page_icon="📊",
    layout="wide"
)

# --- 侧边栏 ---
with st.sidebar:
    st.title("📊 A/B测试分析看板")
    
    uploaded_file = st.file_uploader(
        "上传您的CSV数据",
        type=['csv']
    )
    
    st.markdown("---")
    st.markdown("""
    **数据格式要求:**
    - 必须包含三列:
      - `user_id`: 用户唯一ID
      - `group`: 'control' 或 'treatment'
      - `converted`: 1 (转化) 或 0 (未转化)
    """)
    st.markdown("---")
    
    # 提供示例数据下载
    @st.cache_data
    def load_sample_data():
        return pd.read_csv("data/sample_data.csv")

    if st.download_button(
        label="下载示例数据",
        data=load_sample_data().to_csv(index=False),
        file_name="sample_ab_data.csv",
        mime="text/csv"
    ):
        st.success("示例数据已下载！")

# --- 主页面 ---
st.title("A/B测试结果分析")
st.markdown("上传您的数据或使用示例数据来分析A/B测试的结果。")

if uploaded_file is not None:
    df = pd.read_csv(uploaded_file)
    st.success("✅ 数据上传成功！")
else:
    st.info("请在左侧上传您的CSV文件，或先使用下面的示例数据进行体验。")
    df = load_sample_data()

# --- 数据预览 ---
with st.expander("点击查看数据预览"):
    st.dataframe(df.head())

# --- 数据验证 ---
required_cols = {'user_id', 'group', 'converted'}
if not required_cols.issubset(df.columns):
    st.error("错误：上传的数据缺少必要的列。请检查数据格式。")
else:
    # --- 开始分析 ---
    st.header("📈 核心指标分析")
    
    # 1. 计算摘要指标
    summary_df = get_summary_stats(df, 'group', 'converted')
    
    col1, col2 = st.columns(2)
    with col1:
        st.dataframe(summary_df.style.format({
            "conversion_rate": "{:.2f}%",
            "total_users": "{:,}",
            "converted_count": "{:,}"
        }))
    
    with col2:
        fig_conv_rate = plot_conversion_rates(summary_df)
        st.plotly_chart(fig_conv_rate, use_container_width=True)

    st.header("🔬 统计显著性分析")

    # 2. 计算统计显著性
    try:
        lift, ci = calculate_lift_and_confidence_interval(summary_df)
        p_value = calculate_p_value(summary_df)

        col1, col2, col3 = st.columns(3)
        col1.metric(label="转化率提升 (Lift)", value=f"{lift:.2f}%",
                    help="实验组相对于对照组的转化率提升百分比。")
        col2.metric(label="P值 (P-value)", value=f"{p_value:.4f}",
                    help="P值越小，结果越显著。通常以P值<0.05为标准，判断结果在统计上是显著的。")
        col3.metric(label="95%置信区间", value=f"[{ci[0]:.2f}%, {ci[1]:.2f}%]",
                    help="我们有95%的信心，真实的提升率会落在这个区间内。")
        
        # 3. 绘制置信区间图
        fig_ci = plot_confidence_interval(lift, ci)
        st.plotly_chart(fig_ci, use_container_width=True)

        # 4. 结论解读
        st.header("结论解读")
        if p_value < 0.05:
            st.success("""
            **结果在统计上是显著的 (P-value < 0.05)。**
            - 这意味着实验组和对照组之间的转化率差异不太可能是由随机因素造成的。
            - 实验组的改动带来了真实的效果。
            - **决策建议:** 如果置信区间完全在0以上，且提升效果达到了业务预期，可以考虑将实验组的方案推广到所有用户。
            """)
        else:
            st.warning("""
            **结果在统计上不显著 (P-value >= 0.05)。**
            - 这意味着我们观察到的转化率差异很可能只是随机波动。
            - 我们没有足够的证据表明实验组的改动带来了真实的效果。
            - **决策建议:** 不建议推广实验组方案。可以考虑延长实验时间以收集更多数据，或者重新设计实验方案。
            """)

    except Exception as e:
        st.error(f"分析出错: {e}")
        st.error("请确保您的'group'列只包含'control'和'treatment'两个值。")