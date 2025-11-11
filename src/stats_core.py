"""
Core statistical functions for pqstats
"""

import re
from pathlib import Path
from typing import List, Optional, Tuple, Dict, Any

import numpy as np
import pandas as pd
from scipy import stats
import matplotlib.pyplot as plt
import seaborn as sns


def auto_detect_columns(df: pd.DataFrame) -> Tuple[List[str], List[str], Optional[str]]:
    """
    Auto-detect control and experimental group columns.
    
    Looks for patterns like "对照组1", "对照组2", etc. and "实验组1", "实验组2", etc.
    
    Args:
        df: Input dataframe
        
    Returns:
        Tuple of (control_cols, experimental_cols, description_col)
    """
    columns = df.columns.tolist()
    
    # Pattern matching for Chinese column names
    control_pattern = re.compile(r'对照组\d+')
    exp_pattern = re.compile(r'实验组\d+')
    
    control_cols = [col for col in columns if control_pattern.match(str(col))]
    exp_cols = [col for col in columns if exp_pattern.match(str(col))]
    
    # Sort by number
    def extract_number(col_name: str) -> int:
        match = re.search(r'\d+', str(col_name))
        return int(match.group()) if match else 0
    
    control_cols = sorted(control_cols, key=extract_number)
    exp_cols = sorted(exp_cols, key=extract_number)
    
    # Try to find description column
    desc_col = None
    for possible_desc in ['Description', 'description', '描述', 'Gene', 'Protein', 'ID']:
        if possible_desc in columns:
            desc_col = possible_desc
            break
    
    return control_cols, exp_cols, desc_col


def calculate_group_means(df: pd.DataFrame, columns: List[str]) -> pd.Series:
    """
    Calculate mean for a group of columns, ignoring NaN values.
    
    Args:
        df: Input dataframe
        columns: List of column names to average
        
    Returns:
        Series with mean values
    """
    if not columns:
        raise ValueError("No columns provided for mean calculation")
    
    # Convert to numeric, coercing errors to NaN
    data = df[columns].apply(pd.to_numeric, errors='coerce')
    
    # Calculate mean ignoring NaN (axis=1 means row-wise)
    return data.mean(axis=1, skipna=True)


def welch_ttest(control_data: pd.DataFrame, exp_data: pd.DataFrame) -> Tuple[pd.Series, pd.Series]:
    """
    Perform Welch's t-test (unequal variance) for each row.
    
    Args:
        control_data: DataFrame with control group columns
        exp_data: DataFrame with experimental group columns
        
    Returns:
        Tuple of (t_statistics, p_values)
    """
    n_rows = len(control_data)
    p_values = pd.Series([np.nan] * n_rows, index=control_data.index)
    t_stats = pd.Series([np.nan] * n_rows, index=control_data.index)
    
    for idx in control_data.index:
        # Get valid (non-NaN) values for this row
        ctrl_vals = control_data.loc[idx].dropna()
        exp_vals = exp_data.loc[idx].dropna()
        
        # Need at least 2 valid samples in each group
        if len(ctrl_vals) >= 2 and len(exp_vals) >= 2:
            try:
                # Welch's t-test (equal_var=False)
                t_stat, p_val = stats.ttest_ind(ctrl_vals, exp_vals, equal_var=False, nan_policy='omit')
                t_stats.loc[idx] = t_stat
                p_values.loc[idx] = p_val
            except Exception:
                # If test fails for any reason, leave as NaN
                pass
    
    return t_stats, p_values


def benjamini_hochberg_correction(p_values: pd.Series) -> pd.Series:
    """
    Strict Benjamini-Hochberg FDR correction.
    
    Only corrects finite p-values, maintains monotonicity.
    
    Args:
        p_values: Series of p-values
        
    Returns:
        Series of q-values (FDR-corrected p-values)
    """
    q_values = pd.Series([np.nan] * len(p_values), index=p_values.index)
    
    # Get finite p-values
    finite_mask = np.isfinite(p_values)
    finite_p = p_values[finite_mask]
    
    if len(finite_p) == 0:
        return q_values
    
    # Sort p-values and keep track of original indices
    sorted_indices = finite_p.argsort()
    sorted_p = finite_p.iloc[sorted_indices]
    
    n = len(sorted_p)
    
    # BH correction: q_i = p_i * n / rank_i
    ranks = np.arange(1, n + 1)
    q_sorted = sorted_p.values * n / ranks
    
    # Enforce monotonicity (from right to left)
    for i in range(n - 2, -1, -1):
        if q_sorted[i] > q_sorted[i + 1]:
            q_sorted[i] = q_sorted[i + 1]
    
    # Cap at 1.0
    q_sorted = np.minimum(q_sorted, 1.0)
    
    # Map back to original indices
    q_values.iloc[finite_mask] = pd.Series(q_sorted, index=sorted_indices).sort_index().values
    
    return q_values


def calculate_statistics(
    df: pd.DataFrame,
    control_cols: List[str],
    exp_cols: List[str],
    desc_col: Optional[str] = None,
    alpha: float = 0.05,
    lfc_threshold: float = 1.0
) -> pd.DataFrame:
    """
    Calculate all statistics: means, FC, log2FC, p-value, q-value, significance.
    
    Args:
        df: Input dataframe
        control_cols: Control group column names
        exp_cols: Experimental group column names
        desc_col: Description column name (optional)
        alpha: Significance threshold for q-value
        lfc_threshold: Log2FC threshold for significance
        
    Returns:
        DataFrame with all results
    """
    # Create results dataframe
    results = pd.DataFrame(index=df.index)
    
    # Copy description column if provided
    if desc_col and desc_col in df.columns:
        results[desc_col] = df[desc_col]
    
    # Calculate means
    results['对照组均值'] = calculate_group_means(df, control_cols)
    results['实验组均值'] = calculate_group_means(df, exp_cols)
    
    # Calculate fold change
    results['fc'] = results['实验组均值'] / results['对照组均值']
    results['log2fc'] = np.log2(results['fc'])
    
    # Perform Welch's t-test
    control_data = df[control_cols].apply(pd.to_numeric, errors='coerce')
    exp_data = df[exp_cols].apply(pd.to_numeric, errors='coerce')
    
    t_stats, p_values = welch_ttest(control_data, exp_data)
    results['p_value'] = p_values
    
    # BH-FDR correction
    results['q_value'] = benjamini_hochberg_correction(p_values)
    
    # Determine significance
    results['significant'] = (
        (np.abs(results['log2fc']) >= lfc_threshold) &
        (results['q_value'] < alpha)
    )
    
    # Determine direction
    def classify_direction(row):
        if not row['significant']:
            return 'NS'
        elif row['log2fc'] > 0:
            return 'Up'
        else:
            return 'Down'
    
    results['direction'] = results.apply(classify_direction, axis=1)
    
    return results


def save_results_to_excel(
    source_df: pd.DataFrame,
    results_df: pd.DataFrame,
    params: Dict[str, Any],
    output_path: Path
) -> None:
    """
    Save results to Excel with four sheets: Results, Source, Up-regulated, Down-regulated.
    
    Args:
        source_df: Original input data
        results_df: Statistical results
        params: Analysis parameters
        output_path: Output file path
    """
    with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
        # Sheet 1: Results (算好的数据)
        results_df.to_excel(writer, sheet_name='Results', index=False)
        
        # Sheet 2: Source (原始数据)
        source_df.to_excel(writer, sheet_name='Source', index=False)
        
        # Get the first column name from source data (protein name/description)
        first_col_name = source_df.columns[0] if len(source_df.columns) > 0 else None
        
        # Prepare data with protein names from source
        # Merge results with the first column of source data
        if first_col_name:
            merged_df = results_df.copy()
            # Add the first column from source if it's not already in results
            if first_col_name not in merged_df.columns:
                merged_df.insert(0, first_col_name, source_df[first_col_name])
        else:
            merged_df = results_df.copy()
        
        # Sheet 3: Up-regulated proteins (上调的蛋白，按显著性排序)
        up_regulated = merged_df[merged_df['direction'] == 'Up'].copy()
        # Sort by q-value (ascending, most significant first), then by log2fc (descending)
        up_regulated = up_regulated.sort_values(
            by=['q_value', 'log2fc'], 
            ascending=[True, False]
        )
        up_regulated.to_excel(writer, sheet_name='Up-regulated', index=False)
        
        # Sheet 4: Down-regulated proteins (下调的蛋白，按显著性排序)
        down_regulated = merged_df[merged_df['direction'] == 'Down'].copy()
        # Sort by q-value (ascending, most significant first), then by log2fc (ascending, most negative first)
        down_regulated = down_regulated.sort_values(
            by=['q_value', 'log2fc'], 
            ascending=[True, True]
        )
        down_regulated.to_excel(writer, sheet_name='Down-regulated', index=False)
        
        # Sheet 5: Parameters (保留参数页面)
        params_df = pd.DataFrame([
            {'Parameter': k, 'Value': str(v)} for k, v in params.items()
        ])
        params_df.to_excel(writer, sheet_name='Params', index=False)


def create_volcano_plot(
    results_df: pd.DataFrame,
    alpha: float = 0.05,
    lfc_threshold: float = 1.0,
    output_path: Optional[Path] = None,
    title: str = "Volcano Plot"
) -> plt.Figure:
    """
    Create volcano plot: log2FC vs -log10(q-value).
    
    Args:
        results_df: Results dataframe with log2fc and q_value columns
        alpha: Significance threshold for q-value
        lfc_threshold: Log2FC threshold
        output_path: Optional path to save the plot
        title: Plot title
        
    Returns:
        Matplotlib figure
    """
    # Prepare data
    plot_data = results_df.copy()
    plot_data['-log10(q)'] = -np.log10(plot_data['q_value'])
    
    # Remove infinite and NaN values for plotting
    plot_data = plot_data[np.isfinite(plot_data['log2fc']) & np.isfinite(plot_data['-log10(q)'])]
    
    # Create figure
    fig, ax = plt.subplots(figsize=(10, 8))
    
    # Color by direction
    colors = []
    for _, row in plot_data.iterrows():
        if row['direction'] == 'Up':
            colors.append('#d62728')  # Red
        elif row['direction'] == 'Down':
            colors.append('#1f77b4')  # Blue
        else:
            colors.append('#7f7f7f')  # Gray
    
    # Scatter plot
    ax.scatter(
        plot_data['log2fc'],
        plot_data['-log10(q)'],
        c=colors,
        alpha=0.6,
        s=20,
        edgecolors='none'
    )
    
    # Add threshold lines
    ax.axhline(y=-np.log10(alpha), color='black', linestyle='--', linewidth=1, alpha=0.5, label=f'q = {alpha}')
    ax.axvline(x=lfc_threshold, color='black', linestyle='--', linewidth=1, alpha=0.5)
    ax.axvline(x=-lfc_threshold, color='black', linestyle='--', linewidth=1, alpha=0.5, label=f'|log2FC| = {lfc_threshold}')
    
    # Labels and title
    ax.set_xlabel('log₂(Fold Change)', fontsize=12)
    ax.set_ylabel('-log₁₀(q-value)', fontsize=12)
    ax.set_title(title, fontsize=14, fontweight='bold')
    
    # Legend
    from matplotlib.patches import Patch
    legend_elements = [
        Patch(facecolor='#d62728', label=f'Up ({sum(plot_data["direction"] == "Up")})'),
        Patch(facecolor='#1f77b4', label=f'Down ({sum(plot_data["direction"] == "Down")})'),
        Patch(facecolor='#7f7f7f', label=f'NS ({sum(plot_data["direction"] == "NS")})')
    ]
    ax.legend(handles=legend_elements, loc='upper right')
    
    # Grid
    ax.grid(True, alpha=0.3, linestyle=':')
    
    # Tight layout
    plt.tight_layout()
    
    # Save if path provided
    if output_path:
        fig.savefig(output_path, dpi=300, bbox_inches='tight')
    
    return fig


def create_heatmap(
    source_df: pd.DataFrame,
    control_cols: List[str],
    exp_cols: List[str],
    results_df: Optional[pd.DataFrame] = None,
    top_n: int = 50,
    filter_significant: bool = True,
    output_path: Optional[Path] = None,
    title: str = "Protein Expression Heatmap"
) -> plt.Figure:
    """
    Create hierarchical clustering heatmap of protein expression.
    
    Args:
        source_df: Original data with expression values
        control_cols: Control group column names
        exp_cols: Experimental group column names
        results_df: Results dataframe (optional, for filtering significant proteins)
        top_n: Number of top proteins to display (by variance or significance)
        filter_significant: If True, only show significant proteins (requires results_df)
        output_path: Optional path to save the plot
        title: Plot title
        
    Returns:
        Matplotlib figure (clustermap)
    """
    # Set matplotlib font to avoid Chinese character issues
    plt.rcParams['font.family'] = 'DejaVu Sans'
    plt.rcParams['axes.unicode_minus'] = False
    
    # Select columns for heatmap
    all_sample_cols = control_cols + exp_cols
    
    # Get data for heatmap
    heatmap_data = source_df[all_sample_cols].apply(pd.to_numeric, errors='coerce')

    # Drop columns that are completely NaN
    heatmap_data = heatmap_data.dropna(axis=1, how='all')

    # Ensure we still have columns to plot
    if heatmap_data.shape[1] == 0:
        raise ValueError("No valid expression columns for heatmap. Please check data contains numeric values.")
    
    # Filter data based on options
    if results_df is not None and filter_significant and 'significant' in results_df.columns:
        # Filter to only significant proteins
        significant_mask = results_df['significant'].fillna(False)
        heatmap_data = heatmap_data[significant_mask]
        
        if len(heatmap_data) == 0:
            raise ValueError("No significant proteins found for heatmap")
        
        # If still too many, select top N by absolute log2fc
        if len(heatmap_data) > top_n and 'log2fc' in results_df.columns:
            abs_log2fc = results_df.loc[heatmap_data.index, 'log2fc'].abs()
            top_indices = abs_log2fc.nlargest(top_n).index
            heatmap_data = heatmap_data.loc[top_indices]
    else:
        # Select top N proteins by variance
        variances = heatmap_data.var(axis=1)
        top_indices = variances.nlargest(top_n).index
        heatmap_data = heatmap_data.loc[top_indices]
    
    # Remove rows with all NaN or too many NaN (use current column count)
    heatmap_data = heatmap_data.dropna(thresh=len(heatmap_data.columns) * 0.5)
    
    if len(heatmap_data) == 0:
        raise ValueError("No valid data for heatmap after filtering")
    
    # Get the actual available columns after filtering
    available_cols = list(heatmap_data.columns)
    if len(available_cols) < 2:
        raise ValueError("Heatmap requires at least 2 valid sample columns. Please check your data selection.")
    
    # Rename columns to English to avoid Chinese character encoding issues
    # Map original column names to English names (Control1, Control2, Case1, Case2, etc.)
    col_mapping = {}
    control_count = 1
    case_count = 1
    
    for col in available_cols:
        if col in control_cols:
            col_mapping[col] = f'Control{control_count}'
            control_count += 1
        else:
            col_mapping[col] = f'Case{case_count}'
            case_count += 1
    
    # Apply column renaming
    heatmap_data = heatmap_data.rename(columns=col_mapping)
    available_cols_english = [col_mapping[col] for col in available_cols]
    
    # Log2 transform for better visualization
    heatmap_data_log = np.log2(heatmap_data + 1)
    
    # Z-score normalization (row-wise) - manual calculation for robustness
    # Calculate mean and std for each row
    row_means = heatmap_data_log.mean(axis=1)
    row_stds = heatmap_data_log.std(axis=1)
    
    # Replace zero std with 1 to avoid division by zero
    row_stds = row_stds.replace(0, 1)
    
    # Calculate z-score manually
    heatmap_data_zscore = heatmap_data_log.sub(row_means, axis=0).div(row_stds, axis=0)
    
    # Remove columns that became all NaN after zscore
    heatmap_data_zscore = heatmap_data_zscore.dropna(axis=1, how='all')
    
    # Remove rows with any NaN or Inf values (critical for clustering)
    # Replace inf/-inf with NaN first
    heatmap_data_zscore = heatmap_data_zscore.replace([np.inf, -np.inf], np.nan)
    
    # Drop rows with any NaN values (clustering requires complete data)
    heatmap_data_zscore = heatmap_data_zscore.dropna(axis=0, how='any')
    
    # Update available_cols to match the final data
    available_cols_final = list(heatmap_data_zscore.columns)
    
    if len(available_cols_final) < 2:
        raise ValueError("Insufficient valid sample columns after standardization. At least 2 columns required.")
    
    # Check if we have enough proteins left
    if len(heatmap_data_zscore) < 2:
        raise ValueError(f"Insufficient proteins after removing invalid values. Need at least 2, have {len(heatmap_data_zscore)}")
    
    # Create column colors to distinguish control vs experimental (using English names)
    col_colors = []
    for col in available_cols_final:
        if col.startswith('Control'):
            col_colors.append('#1f77b4')  # Blue for control
        else:  # Starts with 'Case'
            col_colors.append('#d62728')  # Red for experimental
    
    # Verify dimensions match
    if len(col_colors) != heatmap_data_zscore.shape[1]:
        raise ValueError(f"Internal error: Color count ({len(col_colors)}) does not match data columns ({heatmap_data_zscore.shape[1]})")
    
    # Ensure we have enough data for clustering (need at least 2 rows and 2 columns)
    n_proteins = heatmap_data_zscore.shape[0]
    n_samples = heatmap_data_zscore.shape[1]
    
    if n_proteins < 2:
        raise ValueError(f"Need at least 2 proteins for clustering, but only have {n_proteins}")
    if n_samples < 2:
        raise ValueError(f"Need at least 2 samples for clustering, but only have {n_samples}")
    
    # Final validation: ensure all values are finite
    if not np.isfinite(heatmap_data_zscore.values).all():
        print("Warning: Non-finite values detected in heatmap data")
        print(f"NaN count: {np.isnan(heatmap_data_zscore.values).sum()}")
        print(f"Inf count: {np.isinf(heatmap_data_zscore.values).sum()}")
        # Fill remaining NaN/Inf with 0
        heatmap_data_zscore = heatmap_data_zscore.fillna(0)
        heatmap_data_zscore = heatmap_data_zscore.replace([np.inf, -np.inf], 0)
    
    # Create clustermap with dendrograms on both axes
    try:
        g = sns.clustermap(
            heatmap_data_zscore,
            cmap='RdBu_r',
            center=0,
            col_colors=col_colors,
            figsize=(14, 12),
            cbar_kws={'label': 'Z-score'},
            cbar_pos=(0.88, 0.3, 0.02, 0.35),  # (left, bottom, width, height) - adjusted position
            dendrogram_ratio=(0.15, 0.15),  # (row, col) dendrogram ratios - make them more visible
            colors_ratio=0.015,
            linewidths=0,
            yticklabels=False,  # Hide protein names when too many
            xticklabels=True,  # Show sample names
            method='average',  # UPGMA linkage
            metric='euclidean',
            row_cluster=True,  # Must be True for row dendrogram
            col_cluster=True,  # Must be True for col dendrogram
            tree_kws=dict(linewidths=2.0)  # Thicker dendrogram lines
        )
        
        # Manually adjust subplot positioning to avoid overlap
        # Format: [left, bottom, right, top]
        g.fig.subplots_adjust(top=0.93, bottom=0.05, left=0.05, right=0.85)
        
        # Set title with proper spacing
        g.fig.suptitle(title, fontsize=14, fontweight='bold', y=0.97)
        
        # Add legend for column colors (Type annotation)
        from matplotlib.patches import Patch
        legend_elements = [
            Patch(facecolor='#d62728', label='Case', edgecolor='black', linewidth=0.5),
            Patch(facecolor='#1f77b4', label='Control', edgecolor='black', linewidth=0.5)
        ]
        # Place legend in figure coordinates (outside the plot area)
        legend = g.fig.legend(
            handles=legend_elements,
            title='Type',
            title_fontsize=10,
            fontsize=9,
            loc='center right',
            bbox_to_anchor=(0.98, 0.5),  # In figure coordinates
            frameon=True,
            fancybox=False,
            edgecolor='black',
            borderpad=0.8
        )
        
        # Save if path provided
        if output_path:
            g.savefig(output_path, dpi=300, bbox_inches='tight')
        
        return g.fig
        
    except Exception as e:
        # Print detailed error for debugging
        import traceback
        print(f"Clustering error: {str(e)}")
        print(traceback.format_exc())
        
        # If clustering fails, create simple heatmap without clustering
        print("Falling back to simple heatmap without dendrograms...")
        fig, ax = plt.subplots(figsize=(12, 10))
        sns.heatmap(
            heatmap_data_zscore,
            cmap='RdBu_r',
            center=0,
            ax=ax,
            cbar_kws={'label': 'Z-score'},
            yticklabels=False,
            xticklabels=True
        )
        ax.set_title(title, fontsize=14, fontweight='bold')
        plt.tight_layout()
        
        if output_path:
            fig.savefig(output_path, dpi=300, bbox_inches='tight')
        
        return fig


def load_data(
    input_path: Path,
    sheet_name: Optional[str] = None
) -> pd.DataFrame:
    """
    Load data from Excel, CSV, or TSV file.
    
    Args:
        input_path: Path to input file
        sheet_name: Sheet name for Excel files (None for first sheet)
        
    Returns:
        DataFrame with loaded data
    """
    suffix = input_path.suffix.lower()
    
    if suffix in ['.xlsx', '.xls']:
        if sheet_name:
            df = pd.read_excel(input_path, sheet_name=sheet_name)
        else:
            df = pd.read_excel(input_path)
    elif suffix == '.csv':
        df = pd.read_csv(input_path)
    elif suffix in ['.tsv', '.txt']:
        df = pd.read_csv(input_path, sep='\t')
    else:
        raise ValueError(f"Unsupported file format: {suffix}")
    
    return df


def analyze_data(
    input_path: Path,
    output_path: Optional[Path] = None,
    sheet_name: Optional[str] = None,
    control_cols: Optional[List[str]] = None,
    exp_cols: Optional[List[str]] = None,
    desc_col: Optional[str] = None,
    alpha: float = 0.05,
    lfc_threshold: float = 1.0,
    volcano_path: Optional[Path] = None
) -> Tuple[pd.DataFrame, pd.DataFrame, Dict[str, Any]]:
    """
    Main analysis function: load data, calculate statistics, save results.
    
    Args:
        input_path: Path to input file
        output_path: Path to output Excel file (auto-generated if None)
        sheet_name: Sheet name for Excel files
        control_cols: Control group column names (auto-detect if None)
        exp_cols: Experimental group column names (auto-detect if None)
        desc_col: Description column name (auto-detect if None)
        alpha: Significance threshold
        lfc_threshold: Log2FC threshold
        volcano_path: Path to save volcano plot (optional)
        
    Returns:
        Tuple of (source_df, results_df, params)
    """
    # Load data
    source_df = load_data(input_path, sheet_name)
    
    # Auto-detect columns if not provided
    if control_cols is None or exp_cols is None:
        detected_ctrl, detected_exp, detected_desc = auto_detect_columns(source_df)
        
        if control_cols is None:
            control_cols = detected_ctrl
            if not control_cols:
                raise ValueError("Could not auto-detect control columns. Please specify with --control")
        
        if exp_cols is None:
            exp_cols = detected_exp
            if not exp_cols:
                raise ValueError("Could not auto-detect experimental columns. Please specify with --exp")
        
        if desc_col is None:
            desc_col = detected_desc
    
    # Validate columns exist
    missing_cols = []
    for col in control_cols + exp_cols:
        if col not in source_df.columns:
            missing_cols.append(col)
    
    if missing_cols:
        raise ValueError(f"Columns not found in data: {missing_cols}")
    
    # Calculate statistics
    results_df = calculate_statistics(
        source_df,
        control_cols,
        exp_cols,
        desc_col,
        alpha,
        lfc_threshold
    )
    
    # Save parameters
    params = {
        'input_file': str(input_path),
        'sheet_name': sheet_name or 'default',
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
    
    # Generate output path if not provided
    if output_path is None:
        output_path = input_path.parent / f"{input_path.stem}_stats.xlsx"
    
    # Save results
    save_results_to_excel(source_df, results_df, params, output_path)
    
    # Create volcano plot if requested
    if volcano_path:
        create_volcano_plot(results_df, alpha, lfc_threshold, volcano_path)
    
    return source_df, results_df, params

