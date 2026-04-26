import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import find_peaks
import io
import pandas as pd

# 页面设置
st.set_page_config(page_title="夫兰克-赫兹实验数据处理", layout="wide")

st.title("⚛️ 夫兰克-赫兹实验数据处理")
st.markdown("输入你的实验数据，自动生成曲线并计算第一激发电位")

# 数据输入
st.subheader("📊 输入电流数据")
st.markdown("按照测量顺序输入电流值（单位：nA），用**逗号**或**空格**分隔")

data_input = st.text_area(
    "电流数据",
    placeholder="例如：0.2, 0.5, 1.2, 2.5, 3.8, 4.5, 4.2, 3.5, 4.0, 5.2, 6.5",
    height=150
)

st.info("💡 提示：电压自动生成，步长0.5V，从0V开始")

if st.button("🚀 开始处理", type="primary"):
    if not data_input.strip():
        st.error("请输入数据！")
        st.stop()
    
    # 解析数据
    current = []
    for part in data_input.replace(",", " ").split():
        try:
            current.append(float(part))
        except:
            pass
    
    if len(current) < 10:
        st.error(f"数据点太少（{len(current)}个），至少需要10个")
        st.stop()
    
    # 生成电压
    step = 0.5
    voltage = np.arange(0, 0 + len(current) * step, step)[:len(current)]
    
    st.success(f"✅ 成功读取 {len(current)} 个数据点")
    
    # 绘图
    fig, ax = plt.subplots(figsize=(12, 6))
    ax.plot(voltage, current, 'b-', linewidth=1.5)
    ax.set_xlabel('栅极电压 (V)', fontsize=12)
    ax.set_ylabel('阳极电流 (nA)', fontsize=12)
    ax.set_title('夫兰克-赫兹实验曲线', fontsize=14)
    ax.grid(True, alpha=0.3)
    
    # 找峰值
    peaks, _ = find_peaks(current, prominence=max(current)*0.05, distance=7)
    filtered_peaks = [p for p in peaks if p > 5 and p < len(current)-5 and current[p] > 0.08*max(current)]
    peak_voltages = voltage[filtered_peaks]
    peak_currents = [current[p] for p in filtered_peaks]
    
    ax.plot(peak_voltages, peak_currents, 'ro', markersize=8)
    
    # 计算结果
    if len(peak_voltages) >= 2:
        diffs = np.diff(peak_voltages)
        first_excitation = np.mean(diffs)
        
        st.subheader("📈 计算结果")
        
        col1, col2 = st.columns(2)
        col1.metric("第一激发电位", f"{first_excitation:.3f} V")
        col2.metric("氩原子理论值", "11.7 V")
        
        # 在图上标间距
        for i in range(min(3, len(diffs))):
            x1, x2 = peak_voltages[i], peak_voltages[i+1]
            y_mid = (peak_currents[i] + peak_currents[i+1])/2 + max(current)*0.03
            ax.plot([x1, x2], [y_mid, y_mid], 'g--')
            ax.text((x1+x2)/2, y_mid + max(current)*0.02, f'{diffs[i]:.2f}V', ha='center')
        
        props = dict(boxstyle='round', facecolor='wheat')
        ax.text(0.05, 0.95, f'第一激发电位 = {first_excitation:.3f} V', 
               transform=ax.transAxes, bbox=props)
    else:
        st.warning("峰值不足，请检查数据")
    
    ax.legend(['I_P曲线', '峰值点'])
    st.pyplot(fig)
    
    # 下载按钮
    buf = io.BytesIO()
    fig.savefig(buf, format='png')
    buf.seek(0)
    st.download_button("📥 下载图像", buf, file_name="FH_curve.png")

st.caption("🔬 弗兰克-赫兹实验 | 电压步长0.5V")
