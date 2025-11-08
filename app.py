# -*- coding: utf-8 -*-
"""
榴莲零售收益与风险评估模型 - Streamlit 应用（修正版）
运行方式: streamlit run durian_model_app_fixed.py
依赖库: streamlit, matplotlib, pandas, numpy
    pip install streamlit matplotlib pandas numpy
"""

import streamlit as st
import numpy as np
import pandas as pd

# =========================
# 核心计算函数
# =========================
def compute_profit(params):
    x = params['x']            # 进货价 (元/斤)
    p = params['p']            # 售价 (元/斤)
    Q = params['Q']            # 总斤数
    W = params['W']            # 每个榴莲平均斤数
    r_bad = params['r_bad']    # 低质果比例 (0~1)
    r_recover = params['r_recover']  # 低质果可回收比例 (0~1)
    r_price = params['r_price']  # 低质果折价出售价格 (元/斤)
    n_round = params['n_round']      # 抹零笔数
    v_round = params['v_round']      # 每笔抹零金额
    delta_W = params['delta_W']      # 每个榴莲掉秤斤数
    C_labour = params['C_labour']    # 人工成本
    C_rent = params['C_rent']        # 租金
    C_misc = params['C_misc']        # 杂项耗材

    N = Q / W
    A = Q * (1 - r_bad) - delta_W * N       # 可售优质果斤数
    B = Q * r_bad * r_recover               # 低质果可回收斤数

    L_round = n_round * v_round             # 抹零损失
    C_sell = C_labour + C_rent + C_misc    # 售卖成本

    # 总收入 = 优质果 + 低质果折价
    revenue = A * p + B * r_price
    # 总采购成本 = Q * x（包含所有进货果）
    purchase_cost = Q * x
    # 总利润
    profit = revenue - purchase_cost - L_round - C_sell

    # 盈亏平衡进货价
    denom = Q
    if abs(denom) < 1e-9:
        x_break = None
    else:
        x_break = (A * p + B * r_price - L_round - C_sell) / Q

    return {
        'profit': profit,
        'A': A,
        'B': B,
        'revenue': revenue,
        'purchase_cost': purchase_cost,
        'L_round': L_round,
        'C_sell': C_sell,
        'x_break': x_break,
        'N': N
    }

# =========================
# 售价灵敏度分析
# =========================
def sensitivity_price(params, pct_range=0.10, steps=50):
    base_p = params['p']
    p_vals = np.linspace(base_p*(1-pct_range), base_p*(1+pct_range), steps)
    profits = []
    for pv in p_vals:
        tmp = params.copy()
        tmp['p'] = float(pv)
        profits.append(compute_profit(tmp)['profit'])
    return p_vals, np.array(profits)

# =========================
# Streamlit UI
# =========================
st.set_page_config(page_title='榴莲收益与风险评估模型', layout='wide')
st.title('榴莲零售收益与风险评估模型')

with st.sidebar:
    st.header('📊 输入参数')
    x = st.number_input('进货价 x (元/斤)', value=15.36, step=0.1, format="%.2f")
    p = st.number_input('销售价 p (元/斤)', value=18.8, step=0.1, format="%.2f")
    W = st.number_input('每个榴莲平均斤数 W', value=4.0, step=0.1, format="%.2f")
    Q = st.number_input('本批次总斤数 Q', value=1600.0, step=1.0, format="%.0f")
    r_bad = st.number_input('低质果比例 r_bad (0~1)', value=0.2, min_value=0.0, max_value=1.0, step=0.01, format="%.2f")
    r_recover = st.number_input('低质果回收比例 r_recover (0~1)', value=0.4, min_value=0.0, max_value=1.0, step=0.01, format="%.2f")
    r_price = st.number_input('低质果折价出售价格 r_price (元/斤)', value=10.0, step=0.1, format="%.2f")
    n_round = st.number_input('抹零笔数 n_round', value=300, step=1)
    v_round = st.number_input('平均每笔抹零金额 v_round (元)', value=1.0, step=0.1, format="%.2f")
    delta_W = st.number_input('每个榴莲平均掉秤斤数 ΔW', value=0.3, step=0.1, format="%.2f")
    C_labour = st.number_input('人工成本 C_labour (元/批)', value=600.0, step=1.0)
    C_rent = st.number_input('租金成本 C_rent (元/批)', value=600.0, step=1.0)
    C_misc = st.number_input('杂项成本 C_misc (元/批)', value=250.0, step=1.0)
    pct_range = st.slider('售价敏感性分析范围 (%)', min_value=1, max_value=50, value=10)
    steps = st.slider('敏感性分析点数', min_value=10, max_value=200, value=50)

params = {
    'x': float(x),
    'p': float(p),
    'Q': float(Q),
    'W': float(W),
    'r_bad': float(r_bad),
    'r_recover': float(r_recover),
    'r_price': float(r_price),
    'n_round': int(n_round),
    'v_round': float(v_round),
    'delta_W': float(delta_W),
    'C_labour': float(C_labour),
    'C_rent': float(C_rent),
    'C_misc': float(C_misc)
}

# =========================
# 计算结果展示
# =========================
res = compute_profit(params)

st.subheader('📈 核心计算结果')
col1, col2 = st.columns(2)
with col1:
    st.metric('预计总利润 (元)', f"{res['profit']:.2f}")
    if res['x_break'] is None:
        st.write('⚠️ 无法计算盈亏平衡进货价（分母接近0）')
    else:
        st.metric('盈亏平衡进货价 (元/斤)', f"{res['x_break']:.3f}")
    st.write(f"总收入 Revenue = {res['revenue']:.2f} 元")
    st.write(f"总采购成本 Purchase Cost = {res['purchase_cost']:.2f} 元")

with col2:
    st.write(f"榴莲数量 N = {res['N']:.1f} 个")
    st.write(f"可售斤数 A = {res['A']:.2f}")
    st.write(f"低质果可回收斤数 B = {res['B']:.2f}")
    st.write(f"抹零损耗 L_round = {res['L_round']:.2f} 元")
    st.write(f"销售总成本 C_sell = {res['C_sell']:.2f} 元")

# =========================
# 售价灵敏度分析图
# =========================
st.subheader(f'📊 售价灵敏度分析：±{pct_range}%')
p_vals, profits = sensitivity_price(params, pct_range=pct_range/100.0, steps=steps)
df = pd.DataFrame({'售价(元/斤)': p_vals, '利润(元)': profits})
st.line_chart(df.set_index('售价(元/斤)'))

st.subheader('📋 详细数据表（前20行）')
st.dataframe(df.head(20))

st.markdown('---')
st.write('💡 说明：本模型已将不可售果子成本计入总利润，低质果可按折价比例回收出售。可通过左侧参数调整，实时观察利润变化与盈亏平衡点。')
