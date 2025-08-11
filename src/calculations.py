# src/calculations.py
import pandas as pd
import numpy as np
from scipy import stats

def get_summary_stats(df: pd.DataFrame, group_col: str, converted_col: str) -> pd.DataFrame:
    """计算每个组的核心摘要指标。"""
    summary = df.groupby(group_col)[converted_col].agg(['sum', 'count']).reset_index()
    summary.rename(columns={'sum': 'converted_count', 'count': 'total_users'}, inplace=True)
    summary['conversion_rate'] = (summary['converted_count'] / summary['total_users']) * 100
    return summary

def calculate_lift_and_confidence_interval(summary_df: pd.DataFrame):
    """计算提升率和置信区间。"""
    control_rate = summary_df.loc[summary_df['group'] == 'control', 'conversion_rate'].iloc[0] / 100
    treatment_rate = summary_df.loc[summary_df['group'] == 'treatment', 'conversion_rate'].iloc[0] / 100

    control_users = summary_df.loc[summary_df['group'] == 'control', 'total_users'].iloc[0]
    treatment_users = summary_df.loc[summary_df['group'] == 'treatment', 'total_users'].iloc[0]
    
    control_converted = summary_df.loc[summary_df['group'] == 'control', 'converted_count'].iloc[0]
    treatment_converted = summary_df.loc[summary_df['group'] == 'treatment', 'converted_count'].iloc[0]

    # 计算提升率 (Lift)
    lift = (treatment_rate - control_rate) / control_rate * 100

    # 计算合并转化率和标准误差，用于构建置信区间
    p_pool = (control_converted + treatment_converted) / (control_users + treatment_users)
    se_pool = np.sqrt(p_pool * (1 - p_pool) * (1 / control_users + 1 / treatment_users))
    
    # z-score for 95% confidence
    z_score = 1.96
    margin_of_error = z_score * se_pool
    
    # 差值的置信区间
    diff = treatment_rate - control_rate
    ci_lower = diff - margin_of_error
    ci_upper = diff + margin_of_error

    return lift, (ci_lower * 100, ci_upper * 100)

def calculate_p_value(summary_df: pd.DataFrame) -> float:
    """使用卡方检验计算P值。"""
    control_users = summary_df.loc[summary_df['group'] == 'control', 'total_users'].iloc[0]
    treatment_users = summary_df.loc[summary_df['group'] == 'treatment', 'total_users'].iloc[0]
    
    control_converted = summary_df.loc[summary_df['group'] == 'control', 'converted_count'].iloc[0]
    treatment_converted = summary_df.loc[summary_df['group'] == 'treatment', 'converted_count'].iloc[0]

    control_not_converted = control_users - control_converted
    treatment_not_converted = treatment_users - treatment_converted

    contingency_table = np.array([
        [control_converted, control_not_converted],
        [treatment_converted, treatment_not_converted]
    ])

    chi2, p_value, _, _ = stats.chi2_contingency(contingency_table, correction=False)
    
    return p_value