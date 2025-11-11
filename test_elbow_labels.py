"""
测试肘形折线标注功能
"""
import sys
from pathlib import Path

# Add the src directory to path to ensure we're importing the correct module
sys.path.insert(0, str(Path(__file__).parent / 'src'))

import pandas as pd
import numpy as np
from stats_core import create_volcano_plot

# Create sample data with realistic volcano plot distribution
np.random.seed(42)
n_points = 500

# Generate log2FC
log2fc = np.random.normal(0, 2, n_points)

# Generate p-values (with some highly significant ones)
p_values = np.random.beta(0.5, 5, n_points)
p_values = np.clip(p_values, 1e-10, 1.0)

# Calculate q-values (simplified FDR)
q_values = p_values * 1.2
q_values = np.clip(q_values, 1e-10, 1.0)

# Create protein names
protein_names = [f"Protein_{i:03d}" for i in range(n_points)]

# Determine direction based on log2FC and significance
direction = []
for fc, q in zip(log2fc, q_values):
    if q < 0.05:
        if fc > 1.0:
            direction.append('Up')
        elif fc < -1.0:
            direction.append('Down')
        else:
            direction.append('Not significant')
    else:
        direction.append('Not significant')

# Create DataFrame
df = pd.DataFrame({
    'log2fc': log2fc,
    'p_value': p_values,
    'q_value': q_values,
    'Description': protein_names,
    'direction': direction
})

print("测试1: 数字图例方式 - 标注10个综合得分最高的点")
print("=" * 60)
label_groups = [
    {'criterion': '综合得分', 'order': '最大', 'count': 10}
]
fig1 = create_volcano_plot(
    df,
    alpha=0.05,
    lfc_threshold=1.0,
    output_path=Path('test_elbow_numeric.png'),
    title="数字图例标注测试",
    label_groups=label_groups,
    desc_col='Description',
    label_font_size=9,
    label_style='数字图例'
)
print("✓ 已保存: test_elbow_numeric.png\n")

print("测试2: 肘形折线方式 - 标注10个综合得分最高的点")
print("=" * 60)
fig2 = create_volcano_plot(
    df,
    alpha=0.05,
    lfc_threshold=1.0,
    output_path=Path('test_elbow_callout.png'),
    title="肘形折线标注测试",
    label_groups=label_groups,
    desc_col='Description',
    label_font_size=9,
    label_style='直线引出'
)
print("✓ 已保存: test_elbow_callout.png\n")

print("测试3: 肘形折线方式 - 标注6个点（适中数量）")
print("=" * 60)
label_groups_small = [
    {'criterion': 'q值', 'order': '最小', 'count': 6}
]
fig3 = create_volcano_plot(
    df,
    alpha=0.05,
    lfc_threshold=1.0,
    output_path=Path('test_elbow_6points.png'),
    title="肘形折线标注测试 - 6个点",
    label_groups=label_groups_small,
    desc_col='Description',
    label_font_size=10,
    label_style='直线引出'
)
print("✓ 已保存: test_elbow_6points.png\n")

print("测试4: 肘形折线方式 - 标注15个点（较多数量）")
print("=" * 60)
label_groups_large = [
    {'criterion': '综合得分', 'order': '最大', 'count': 15}
]
fig4 = create_volcano_plot(
    df,
    alpha=0.05,
    lfc_threshold=1.0,
    output_path=Path('test_elbow_15points.png'),
    title="肘形折线标注测试 - 15个点",
    label_groups=label_groups_large,
    desc_col='Description',
    label_font_size=8,
    label_style='直线引出'
)
print("✓ 已保存: test_elbow_15points.png\n")

print("测试5: 肘形折线方式 - 两组标注（q值最小5个 + 综合得分最大5个）")
print("=" * 60)
label_groups_multi = [
    {'criterion': 'q值', 'order': '最小', 'count': 5},
    {'criterion': '综合得分', 'order': '最大', 'count': 5}
]
fig5 = create_volcano_plot(
    df,
    alpha=0.05,
    lfc_threshold=1.0,
    output_path=Path('test_elbow_multigroup.png'),
    title="肘形折线标注测试 - 多组",
    label_groups=label_groups_multi,
    desc_col='Description',
    label_font_size=9,
    label_style='直线引出'
)
print("✓ 已保存: test_elbow_multigroup.png\n")

print("=" * 60)
print("✅ 所有测试完成！")
print("=" * 60)
print("生成的测试图像：")
print("  1. test_elbow_numeric.png - 数字图例方式（对比）")
print("  2. test_elbow_callout.png - 肘形折线10个点")
print("  3. test_elbow_6points.png - 肘形折线6个点")
print("  4. test_elbow_15points.png - 肘形折线15个点")
print("  5. test_elbow_multigroup.png - 肘形折线多组标注")
print("\n请查看图像以验证：")
print("  ✓ 折线是否呈肘形（先斜后横）")
print("  ✓ 标签是否整齐排列在右侧")
print("  ✓ 标签之间是否均匀分布，无重叠")
print("  ✓ 连接线是否清晰可见")

