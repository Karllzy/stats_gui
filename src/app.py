"""
Streamlit GUI for pqstats
User-friendly interface for statistical analysis
"""

import io
from pathlib import Path
import tempfile

import streamlit as st
import pandas as pd
import numpy as np

from .stats_core import (
    auto_detect_columns,
    calculate_statistics,
    save_results_to_excel,
    create_volcano_plot,
    load_data
)


# Page configuration
st.set_page_config(
    page_title="pqstats - 统计分析工具",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)


def main():
    """Main Streamlit app."""
    
    # Title and description
    st.title("📊 pqstats: FC / p / q 统计小工具")
    st.markdown("""
    这个工具帮助您快速计算实验数据的统计变量：
    - **均值** (对照组 & 实验组)
    - **Fold Change (FC)** 和 **log₂FC**
    - **p 值** (Welch 双侧 t 检验)
    - **q 值** (Benjamini-Hochberg FDR 校正)
    - **火山图** 可视化
    """)
    
    st.divider()
    
    # Sidebar for file upload and parameters
    with st.sidebar:
        st.header("⚙️ 设置")
        
        # File upload
        st.subheader("1. 上传数据文件")
        uploaded_file = st.file_uploader(
            "选择文件 (.xlsx, .xls, .csv, .tsv)",
            type=['xlsx', 'xls', 'csv', 'tsv'],
            help="支持 Excel 和文本格式"
        )
        
        sheet_name = None
        if uploaded_file and uploaded_file.name.endswith(('.xlsx', '.xls')):
            # For Excel files, allow sheet selection
            try:
                xl_file = pd.ExcelFile(uploaded_file)
                sheet_names = xl_file.sheet_names
                if len(sheet_names) > 1:
                    sheet_name = st.selectbox(
                        "选择工作表",
                        sheet_names,
                        help="Excel 文件包含多个工作表"
                    )
                else:
                    sheet_name = sheet_names[0]
                    st.info(f"工作表: {sheet_name}")
            except Exception as e:
                st.error(f"读取 Excel 文件出错: {str(e)}")
        
        st.divider()
        
        # Statistical parameters
        st.subheader("2. 统计参数")
        alpha = st.slider(
            "显著性阈值 (α)",
            min_value=0.01,
            max_value=0.10,
            value=0.05,
            step=0.01,
            help="q 值低于此阈值被认为显著"
        )
        
        lfc_threshold = st.slider(
            "log₂FC 阈值",
            min_value=0.5,
            max_value=2.0,
            value=1.0,
            step=0.1,
            help="|log₂FC| 大于此阈值被认为有生物学意义"
        )
        
        st.divider()
        
        # About section
        with st.expander("ℹ️ 关于"):
            st.markdown("""
            **版本**: 0.1.0
            
            **统计方法**:
            - Welch's t-test (不等方差)
            - Benjamini-Hochberg FDR 校正
            
            **适用场景**:
            蛋白质组学、转录组学等高通量实验数据分析
            """)
    
    # Main content area
    if uploaded_file is None:
        st.info("👈 请在左侧上传数据文件开始分析")
        
        # Show example
        st.subheader("📝 数据格式要求")
        st.markdown("""
        数据表应包含：
        - **对照组列**: 列名如 "对照组1", "对照组2", ... 或自定义
        - **实验组列**: 列名如 "实验组1", "实验组2", ... 或自定义
        - **描述列** (可选): 如 "Description", "Gene", "Protein" 等
        
        示例数据格式:
        """)
        
        example_data = pd.DataFrame({
            'Description': ['Gene_A', 'Gene_B', 'Gene_C'],
            '对照组1': [100, 200, 150],
            '对照组2': [110, 190, 160],
            '对照组3': [95, 210, 145],
            '实验组1': [200, 180, 140],
            '实验组2': [220, 190, 150],
            '实验组3': [210, 170, 135]
        })
        st.dataframe(example_data, use_container_width=True)
        
        return
    
    # Load data
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=Path(uploaded_file.name).suffix) as tmp_file:
            tmp_file.write(uploaded_file.getvalue())
            tmp_path = Path(tmp_file.name)
        
        df = load_data(tmp_path, sheet_name)
        
        st.success(f"✅ 成功加载数据: {len(df)} 行, {len(df.columns)} 列")
        
        # Show data preview
        with st.expander("📊 数据预览", expanded=False):
            st.dataframe(df.head(10), use_container_width=True)
        
    except Exception as e:
        st.error(f"❌ 加载数据失败: {str(e)}")
        return
    
    st.divider()
    
    # Column selection
    st.subheader("3. 选择分组列")
    
    col1, col2 = st.columns([1, 4])
    
    with col1:
        auto_detect = st.button(
            "🔍 自动识别",
            help="自动识别 '对照组N' 和 '实验组N' 格式的列名",
            use_container_width=True
        )
    
    # Initialize session state for column selections
    if 'control_cols' not in st.session_state:
        st.session_state.control_cols = []
    if 'exp_cols' not in st.session_state:
        st.session_state.exp_cols = []
    if 'desc_col' not in st.session_state:
        st.session_state.desc_col = None
    
    # Auto-detect columns
    if auto_detect:
        detected_ctrl, detected_exp, detected_desc = auto_detect_columns(df)
        st.session_state.control_cols = detected_ctrl
        st.session_state.exp_cols = detected_exp
        st.session_state.desc_col = detected_desc
        
        if detected_ctrl and detected_exp:
            st.success(f"✅ 自动识别成功!")
        else:
            st.warning("⚠️ 未能自动识别列名，请手动选择")
    
    # Manual column selection
    col_a, col_b, col_c = st.columns(3)
    
    with col_a:
        control_cols = st.multiselect(
            "对照组列",
            options=[c for c in df.columns],
            default=st.session_state.control_cols,
            help="选择对照组的所有重复列"
        )
    
    with col_b:
        exp_cols = st.multiselect(
            "实验组列",
            options=[c for c in df.columns],
            default=st.session_state.exp_cols,
            help="选择实验组的所有重复列"
        )
    
    with col_c:
        desc_col = st.selectbox(
            "描述列 (可选)",
            options=['None'] + list(df.columns),
            index=0 if st.session_state.desc_col is None else list(df.columns).index(st.session_state.desc_col) + 1,
            help="选择包含基因/蛋白质名称的列"
        )
        if desc_col == 'None':
            desc_col = None
    
    # Validate selections
    if not control_cols or not exp_cols:
        st.warning("⚠️ 请选择对照组和实验组列")
        return
    
    if len(control_cols) < 2 or len(exp_cols) < 2:
        st.warning("⚠️ 每组至少需要 2 个重复样本")
        return
    
    # Check for column overlap
    overlap = set(control_cols) & set(exp_cols)
    if overlap:
        st.error(f"❌ 对照组和实验组不能有重复列: {overlap}")
        return
    
    st.divider()
    
    # Run analysis button
    st.subheader("4. 运行分析")
    
    col1, col2, col3 = st.columns([1, 1, 2])
    
    with col1:
        run_analysis = st.button(
            "🚀 开始分析",
            type="primary",
            use_container_width=True
        )
    
    with col2:
        generate_volcano = st.checkbox(
            "生成火山图",
            value=True,
            help="可视化差异表达结果"
        )
    
    # Volcano plot labeling options
    if generate_volcano:
        st.subheader("🏷️ 火山图标注选项")
        
        label_col1, label_col2, label_col3 = st.columns(3)
        
        with label_col1:
            top_n_labels = st.number_input(
                "自动标注Top N显著点",
                min_value=0,
                max_value=50,
                value=0,
                step=1,
                help="基于综合得分（-log10(q) × |log2FC|）标注最显著的N个点，0表示不自动标注"
            )
        
        with label_col2:
            label_font_size = st.slider(
                "标注字体大小",
                min_value=6,
                max_value=16,
                value=8,
                step=1,
                help="设置标注文本的字体大小"
            )
        
        with label_col3:
            st.write("")  # Spacer
        
        manual_labels_text = st.text_area(
            "手动标注蛋白名称（每行一个）",
            height=100,
            help="输入要标注的蛋白/基因名称，每行一个。支持部分匹配（不区分大小写）"
        )
        
        # Parse manual labels
        manual_labels = [line.strip() for line in manual_labels_text.split('\n') if line.strip()]
    
    if run_analysis:
        try:
            with st.spinner("🔄 正在计算统计量..."):
                # Calculate statistics
                results_df = calculate_statistics(
                    df,
                    control_cols,
                    exp_cols,
                    desc_col,
                    alpha,
                    lfc_threshold
                )
                
                # Store in session state
                st.session_state.results_df = results_df
                st.session_state.source_df = df
                st.session_state.params = {
                    'control_columns': ', '.join(control_cols),
                    'experimental_columns': ', '.join(exp_cols),
                    'description_column': desc_col or 'None',
                    'alpha': alpha,
                    'lfc_threshold': lfc_threshold,
                    'n_total': len(results_df),
                    'n_significant': results_df['significant'].sum(),
                    'n_up': (results_df['direction'] == 'Up').sum(),
                    'n_down': (results_df['direction'] == 'Down').sum(),
                    'n_ns': (results_df['direction'] == 'NS').sum()
                }
                
            st.success("✅ 分析完成!")
            
        except Exception as e:
            st.error(f"❌ 分析失败: {str(e)}")
            import traceback
            st.code(traceback.format_exc())
            return
    
    # Display results
    if 'results_df' in st.session_state:
        st.divider()
        st.subheader("5. 结果")
        
        # Summary statistics
        params = st.session_state.params
        
        col1, col2, col3, col4, col5 = st.columns(5)
        col1.metric("总数", params['n_total'])
        col2.metric("显著", params['n_significant'])
        col3.metric("上调", params['n_up'], delta="↑")
        col4.metric("下调", params['n_down'], delta="↓")
        col5.metric("不显著", params['n_ns'])
        
        # Results table
        st.subheader("📋 统计结果表")
        
        # Add filtering options
        filter_col1, filter_col2 = st.columns(2)
        
        with filter_col1:
            filter_direction = st.multiselect(
                "筛选方向",
                options=['Up', 'Down', 'NS'],
                default=['Up', 'Down', 'NS'],
                help="选择要显示的变化方向"
            )
        
        with filter_col2:
            filter_sig = st.radio(
                "筛选显著性",
                options=['全部', '仅显著', '仅不显著'],
                horizontal=True
            )
        
        # Apply filters
        filtered_results = st.session_state.results_df.copy()
        filtered_results = filtered_results[filtered_results['direction'].isin(filter_direction)]
        
        if filter_sig == '仅显著':
            filtered_results = filtered_results[filtered_results['significant'] == True]
        elif filter_sig == '仅不显著':
            filtered_results = filtered_results[filtered_results['significant'] == False]
        
        st.dataframe(
            filtered_results.style.format({
                '对照组均值': '{:.4f}',
                '实验组均值': '{:.4f}',
                'fc': '{:.4f}',
                'log2fc': '{:.4f}',
                'p_value': '{:.4e}',
                'q_value': '{:.4e}'
            }),
            use_container_width=True,
            height=400
        )
        
        st.caption(f"显示 {len(filtered_results)} / {len(st.session_state.results_df)} 行")
        
        # Volcano plot
        if generate_volcano:
            st.subheader("🌋 火山图")
            
            try:
                fig = create_volcano_plot(
                    st.session_state.results_df,
                    alpha,
                    lfc_threshold,
                    title="Volcano Plot: Differential Expression Analysis",
                    top_n_labels=top_n_labels,
                    manual_labels=manual_labels if manual_labels else None,
                    label_font_size=label_font_size,
                    desc_col=desc_col
                )
                st.pyplot(fig)
                
                # Store figure for download
                st.session_state.volcano_fig = fig
                
                # Show labeling info
                if top_n_labels > 0 or manual_labels:
                    label_info = []
                    if top_n_labels > 0:
                        label_info.append(f"自动标注了{top_n_labels}个最显著的点")
                    if manual_labels:
                        label_info.append(f"手动标注了{len(manual_labels)}个指定的蛋白")
                    st.info("📌 " + "，".join(label_info))
                
            except Exception as e:
                st.error(f"❌ 生成火山图失败: {str(e)}")
                import traceback
                st.code(traceback.format_exc())
        
        st.divider()
        
        # Download section
        st.subheader("6. 下载结果")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Excel download
            try:
                # Create Excel file in memory
                excel_buffer = io.BytesIO()
                with pd.ExcelWriter(excel_buffer, engine='openpyxl') as writer:
                    st.session_state.source_df.to_excel(writer, sheet_name='Source', index=False)
                    st.session_state.results_df.to_excel(writer, sheet_name='Results', index=False)
                    
                    params_df = pd.DataFrame([
                        {'Parameter': k, 'Value': str(v)} for k, v in st.session_state.params.items()
                    ])
                    params_df.to_excel(writer, sheet_name='Params', index=False)
                
                excel_buffer.seek(0)
                
                st.download_button(
                    label="📥 下载 Excel 结果",
                    data=excel_buffer,
                    file_name="pqstats_results.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    use_container_width=True
                )
            except Exception as e:
                st.error(f"生成 Excel 文件失败: {str(e)}")
        
        with col2:
            # Volcano plot download
            if generate_volcano and 'volcano_fig' in st.session_state:
                try:
                    img_buffer = io.BytesIO()
                    st.session_state.volcano_fig.savefig(img_buffer, format='png', dpi=300, bbox_inches='tight')
                    img_buffer.seek(0)
                    
                    st.download_button(
                        label="📥 下载火山图",
                        data=img_buffer,
                        file_name="volcano_plot.png",
                        mime="image/png",
                        use_container_width=True
                    )
                except Exception as e:
                    st.error(f"生成火山图文件失败: {str(e)}")


if __name__ == '__main__':
    main()

